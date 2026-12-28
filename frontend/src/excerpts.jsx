import { useEffect, useState } from "react";
import { request } from "./api";

// Resolve citations from the response when possible. A version restored by the
// resolver may exist only in the case-scoped document endpoint.
function usePassages(answer) {
  const [extra, update] = useState({});
  const citations = answer.documents.citations;
  const {
    chunks_sent: sent,
    chunks_retrieved: found,
    chunks_excluded: excluded,
  } = answer.evidence;
  const local = new Map(
    [...found, ...excluded, ...sent].map((p) => [p.chunk_id, p]),
  );
  useEffect(() => {
    const controller = new AbortController();
    for (const c of citations) {
      if (!c.doc_id || local.has(c.chunk_id)) continue;
      request(
        "documents/" +
          encodeURIComponent(c.doc_id) +
          "?collection=" +
          encodeURIComponent(answer.collection),
        controller.signal,
      )
        .then((doc) => {
          if (doc.collection !== answer.collection || doc.doc_id !== c.doc_id)
            throw Error();
          const p = doc.passages.find((x) => x.chunk_id === c.chunk_id);
          if (!p) throw Error();
          if (!controller.signal.aborted)
            update((old) => ({ ...old, [c.chunk_id]: { ...doc, ...p } }));
        })
        .catch(() => {
          if (!controller.signal.aborted)
            update((old) => ({ ...old, [c.chunk_id]: null }));
        });
    }
    return () => controller.abort();
  }, [answer]);
  return citations.map((c) => local.get(c.chunk_id) ?? extra[c.chunk_id]);
}

function days(p) {
  return p?.text.match(/(\d+)\s+ימים/u)?.[1];
}

export function Supported({ answer }) {
  const d = answer.documents;
  const passages = usePassages(answer);
  const [current, ...others] = passages;
  const old = others.find((p) => p?.reason === "SUPERSEDED");
  const draft = others.find((p) => p?.reason === "UNSIGNED_EXCLUDED");
  const governing =
    current && d.resolution?.governing === current.chunk_id && current.signed;
  const notice =
    governing && current.text.includes("הודעה המוקדמת") && days(current);
  const conflict =
    notice && days(old) && days(draft) && current.doc_type === "addendum";
  const concise = notice && (conflict || d.citations.length === 1);
  return (
    <>
      {concise ? (
        <>
          <p className="lead">
            תקופת ההודעה המוקדמת היא <strong>{notice} ימים</strong>.
          </p>
          {conflict && (
            <p className="reason short">
              הנספח החתום מתקן את סעיף {old.clause} בחוזה וגובר על ההוראה
              המקורית ({days(old)} ימים). הטיוטה ({days(draft)} ימים) לא נחתמה
              ולכן אינה מחייבת.
            </p>
          )}
        </>
      ) : (
        <p className="reason digest">{d.text}</p>
      )}
      {d.citations.length > 0 && (
        <details className="support">
          <summary>{conflict ? "מקורות והשוואת גרסאות" : "קטעי המקור"}</summary>
          <div className="passages">
            {d.citations.map((c, i) => {
              const p = passages[i];
              return (
                <article key={c.chunk_id}>
                  <h3>{c.doc_name || c.publisher}</h3>
                  {p ? (
                    <>
                      {p.doc_id ? (
                        <small>
                          גרסה {p.version} · {p.signed ? "חתום" : "לא חתום"} ·
                          עמוד {c.page} · סעיף {c.clause}
                        </small>
                      ) : (
                        <small>
                          {p.page_title} · {p.section}
                        </small>
                      )}
                      <p>{p.text}</p>
                    </>
                  ) : (
                    <p>{p === null ? "לא ניתן לטעון את המקור" : "טוען…"}</p>
                  )}
                </article>
              );
            })}
          </div>
          {concise && <p className="digest">{d.text}</p>}
        </details>
      )}
    </>
  );
}
