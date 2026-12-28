import { Supported } from "./excerpts";
import { useRef, useLayoutEffect } from "react";
import { Icon } from "./icons";

const reasons = {
  UNSIGNED_EXCLUDED: "טיוטה לא חתומה",
  UNSIGNED_ONLY: "אין גרסה חתומה",
  SUPERSEDED: "הוחלף בנספח חתום",
  BELOW_RELEVANCE: "מתחת לסף הרלוונטיות",
  LLM_ERROR: "שירות המודל אינו זמין",
  VALIDATION_FAILED: "אימות התשובה נכשל",
  BUDGET_EXHAUSTED: "התקציב נוצל",
};
function Inspector({ answer }) {
  const e = answer.evidence;
  return (
    <>
      <p>
        מזהה בקשה <bdi>{answer.request_id}</bdi>
      </p>
      {answer.meeting?.read_id && (
        <p>
          קריאת MCP · <bdi>{answer.meeting.read_id}</bdi>
        </p>
      )}
      <p>
        אופן המענה · <bdi>{answer.generation.llm_outcome}</bdi>
      </p>
      {e.payload_match !== null && (
        <p>
          {e.payload_match
            ? "התאמה בין הקטעים לבקשה"
            : "אזהרה · אי־התאמה בין הקטעים לבקשה"}
        </p>
      )}
      {e.payload_hash && <code>{e.payload_hash}</code>}
      {["chunks_retrieved", "chunks_sent", "chunks_excluded"].map((key, i) => (
        <section key={key}>
          <h3>
            {["אוחזרו לפני סינון", "נשלחו למודל", "הוחרגו"][i]} ·{" "}
            {e[key].length}
          </h3>
          {e[key].map((p) => (
            <details key={p.chunk_id}>
              <summary>
                {p.doc_name || p.publisher} · <bdi>{p.chunk_id}</bdi>
              </summary>
              {p.case_id ? (
                <p>
                  תיק <bdi>{p.case_id}</bdi> · גרסה {p.version} ·{" "}
                  {p.signed ? "חתום" : "לא חתום"} · עמוד {p.page} · סעיף{" "}
                  {p.clause}
                </p>
              ) : (
                <p>
                  {p.page_title} · {p.section} · {p.access_date}
                </p>
              )}
              {p.score === null && <p>ללא ציון חיפוש</p>}
              {p.reason && <p>{reasons[p.reason]}</p>}
              {p.origin === "related_version" && <p>גרסה קשורה</p>}
              {p.passed_relevance === false && <p>לא עבר את הסינון הראשוני</p>}
              {typeof p.score === "number" && (
                <p>ציון · {p.score.toFixed(4)}</p>
              )}
              <p>{p.text}</p>
            </details>
          ))}
        </section>
      ))}
    </>
  );
}
export function Panel({ panel, close }) {
  const dialog = useRef(null);
  useLayoutEffect(() => {
    dialog.current?.querySelector("mark")?.scrollIntoView({ block: "nearest" });
  }, [panel.doc]);
  useLayoutEffect(() => {
    const node = dialog.current,
      previous = document.activeElement;
    node.showModal();
    return () => {
      node.close();
      previous?.focus({ preventScroll: true });
    };
  }, []);
  return (
    <dialog
      ref={dialog}
      onCancel={(e) => {
        e.preventDefault();
        close();
      }}
      aria-labelledby="panel-title"
    >
      <button className="icon" aria-label="סגירה" onClick={close}>
        <Icon name="close" />
      </button>
      <h2 id="panel-title">{panel.title}</h2>
      {panel.loading && <p role="status">טוען…</p>}
      {panel.retry && <button onClick={panel.retry}>נסו שוב</button>}
      {panel.answer && <Inspector answer={panel.answer} />}
      {panel.doc?.passages.map((p) => (
        <article key={p.chunk_id}>
          <h3>
            עמוד {p.page} · סעיף {p.clause}
          </h3>
          <p>
            {panel.highlight === p.chunk_id ? <mark>{p.text}</mark> : p.text}
          </p>
        </article>
      ))}
    </dialog>
  );
}
export function Answer({ answer, inspect, cite, retry }) {
  const { generation: g, meeting: m, documents: d } = answer;
  const label = answer.is_stub
    ? "הדגמה בלבד"
    : g.generated_by === "claude"
      ? "תשובה מבוססת מקורות"
      : g.generated_by === "rules"
        ? "ראיות בלבד"
        : d
          ? "אין מספיק מידע"
          : "נתוני יומן";
  return (
    <>
      <div className="label">
        {label}
        <button className="link" onClick={inspect}>
          <Icon name="search" />
          בדיקת מקורות
        </button>
      </div>
      {g.fallback_reason && (
        <p className="notice">
          התשובה הופקה באמצעות כללים, ללא שימוש בפלט המודל.{" "}
          {reasons[g.fallback_reason]}
        </p>
      )}
      {d && (
        <>
          <Supported key={answer.request_id} answer={answer} />
          <div className="refs">
            {d.citations.map((c) =>
              c.doc_id ? (
                <button
                  key={c.chunk_id}
                  className="link"
                  onClick={() => cite(c)}
                >
                  <Icon name="doc" />
                  {c.doc_name} · עמוד {c.page} · סעיף {c.clause}
                </button>
              ) : (
                <a
                  className="link"
                  key={c.chunk_id}
                  href={c.url}
                  target="_blank"
                  rel="noreferrer"
                >
                  {c.publisher} · {c.page_title} · {c.section} ↗
                </a>
              ),
            )}
          </div>
        </>
      )}
      {m && (
        <div className="meeting">
          <h2>
            <Icon name="calendar" />
            הפגישה הבאה
          </h2>
          {m.status === "NO_MEETING" ? (
            <p>לא נמצאה פגישה עתידית בתיק זה.</p>
          ) : m.status === "SCHEDULED" ? (
            <>
              <div className="time">
                <bdi>{m.display}</bdi>
              </div>
              <p className="muted">שעון ישראל · MCP</p>
            </>
          ) : (
            <>
              <p>שירות הפגישות אינו זמין</p>
              <button onClick={retry} className="quiet">
                נסו שוב
              </button>
            </>
          )}
        </div>
      )}
    </>
  );
}
