import type { Doc, Citation, PanelInfo, Glass, Health, Sources } from "./types";
import {
  StrictMode,
  useState,
  useEffect,
  useLayoutEffect,
  useRef,
} from "react";
import { createRoot } from "react-dom/client";
import { Icon } from "./icons";
import { request, latest } from "./api";
import { Answer, Panel } from "./results";
import "./glass";
import "./app.css";

const scopes = ["A-101", "B-202", "public"];
const questions = ["מהי תקופת ההודעה המוקדמת?", "מתי הפגישה הבאה?"];
const narrow = matchMedia("(max-width:1023px)");
const scopeName = (s: string) => (s === "public" ? "מידע ציבורי" : "תיק " + s);
const documentCount = (n: number) => (n === 1 ? "מסמך אחד" : n + " מסמכים");

function Workspace() {
  const [scope, setScope] = useState(scopes[0]),
    [page, setPage] = useState("home");
  const [draft, write] = useState(""),
    [query, setQuery] = useState(""),
    [filter, find] = useState("");
  const [answer, setAnswer] = useState(null),
    [error, setError] = useState(""),
    [pending, busy] = useState(false);
  const [panel, open] = useState<PanelInfo | null>(null),
    [health, setHealth] = useState<Health | null>(null),
    [sources, setSources] = useState<Sources | null>(null);
  const [compact, resize] = useState(narrow.matches),
    [closed, collapse] = useState(narrow.matches);
  const [lists, setLists] = useState<Record<string, Doc[] | null>>({}),
    [revision, reload] = useState(0);
  const [asks] = useState(latest),
    [details] = useState(latest);
  const glass = useRef<Glass>(null),
    menu = useRef<HTMLElement>(null),
    toggle = useRef<HTMLButtonElement>(null);
  const pub = scope === "public",
    landing = page === "portal",
    collection = pub ? scope : "case:" + scope;
  const rows = lists[scope],
    failed = rows === null;
  const samples = pub
    ? [
        "האם יש למסור הודעת התפטרות בכתב ומראש?",
        "מהו סכום ההחזר החודשי עבור חניה במקום העבודה?",
      ]
    : questions;
  const status = health?.is_stub
    ? "הדגמה בלבד"
    : health?.mode === "LIVE"
      ? "מצב חי"
      : health?.mode === "EVIDENCE_ONLY"
        ? "ראיות בלבד"
        : health?.mode === "OFFLINE"
          ? "אין חיבור"
          : "מתחבר…";
  useLayoutEffect(() => {
    glass.current = window.mountDeskGlass();
    const change = () => {
      resize(narrow.matches);
      collapse(narrow.matches);
    };
    narrow.addEventListener("change", change);
    return () => {
      narrow.removeEventListener("change", change);
      glass.current?.dispose();
      asks.cancel();
      details.cancel();
    };
  }, [asks, details]);
  useLayoutEffect(() => {
    document.body.classList.toggle("landing", landing);
    document.body.classList.toggle("closed", closed);
    glass.current?.refresh();
  }, [landing, closed, page, scope, pending, answer, error]);
  useEffect(() => {
    const c = new AbortController();
    const load = (url: string, store: (data: any) => void, empty: unknown) =>
      request(url, c.signal)
        .then((x) => {
          if (!c.signal.aborted) store(x);
        })
        .catch(() => {
          if (!c.signal.aborted) store(empty);
        });
    load("health", setHealth, { mode: "OFFLINE", is_stub: false });
    load("collections", (x) => setSources(x?.public), null);
    for (const key of scopes.slice(0, 2))
      load(
        "documents?collection=case:" + key,
        (x) =>
          setLists((old) => ({
            ...old,
            [key]:
              x?.collection === "case:" + key && Array.isArray(x.documents)
                ? x.documents
                : null,
          })),
        null,
      );
    return () => c.abort();
  }, [revision]);
  function dismiss() {
    details.cancel();
    open(null);
  }
  function go(key: string, view = "home") {
    asks.cancel();
    dismiss();
    busy(false);
    setAnswer(null);
    setError("");
    setQuery("");
    if (scope !== key) write("");
    setScope(key);
    setPage(view);
    collapse(compact);
  }
  function ask(text: string) {
    const q = text.trim();
    if (!q) return;
    if (!/[א-ת]/.test(q)) {
      setError("נא להזין שאלה בעברית");
      return;
    }
    dismiss();
    setPage("home");
    collapse(compact);
    setQuery(q);
    setError("");
    busy(true);
    write("");
    setAnswer(null);
    asks.run(
      (signal) => request("ask", signal, { question: q, collection }),
      (r) => {
        busy(false);
        if (r.collection !== collection) {
          setError("התשובה אינה שייכת למקור שנבחר");
          return;
        }
        setAnswer(r);
      },
      () => {
        busy(false);
        setError("לא ניתן לקבל תשובה כעת");
      },
    );
  }
  function documentPanel(item: Citation) {
    open({ title: item.doc_name, loading: true });
    details.run(
      (signal) =>
        request(
          "documents/" +
            encodeURIComponent(item.doc_id) +
            "?collection=" +
            collection,
          signal,
        ),
      (r) =>
        open(
          r.collection === collection && r.doc_id === item.doc_id
            ? { title: item.doc_name, doc: r, highlight: item.chunk_id }
            : { title: "מקור לא מתאים" },
        ),
      () =>
        open({
          title: "לא ניתן לפתוח את המסמך",
          retry: () => documentPanel(item),
        }),
    );
  }
  function select(home = false) {
    return (
      <select
        aria-label={home ? "מקור לתשובה" : "בחירת תיק"}
        value={scope}
        onChange={(e) => go(e.target.value, page === "portal" ? page : "home")}
      >
        {scopes.map((k) => (
          <option key={k} value={k}>
            {home || k === "public" ? scopeName(k) : k}
          </option>
        ))}
      </select>
    );
  }
  const send = (
    <button className="send" aria-label="שליחת שאלה">
      <Icon name="up" />
    </button>
  );
  function composer(home = false) {
    return (
      <form
        id={home ? "question" : undefined}
        onSubmit={(e) => {
          e.preventDefault();
          ask(draft);
        }}
      >
        <input
          required
          maxLength={500}
          autoComplete="off"
          aria-label={home ? "שאלה לעוזר" : "שאלה"}
          placeholder={
            home
              ? pub
                ? "שאלו על מידע ציבורי…"
                : "שאלו את העוזר על התיק…"
              : query
                ? "שאלה חדשה"
                : pub
                  ? "מה תרצו לדעת?"
                  : "מה תרצו לדעת על התיק?"
          }
          value={draft}
          onChange={(e) => {
            write(e.target.value);
            if (error) setError("");
          }}
        />
        {home ? (
          <div className="flexline">
            {select(true)}
            {send}
          </div>
        ) : (
          send
        )}
      </form>
    );
  }
  const visible = scopes
    .slice(0, 2)
    .filter((k) =>
      k.replace("-", "").includes(filter.replace(/[- ]/g, "").toUpperCase()),
    );
  const msg =
    error || (pending ? "בודק מקורות…" : answer ? "התשובה מוכנה" : "");
  useEffect(() => {
    document.getElementById("announcement")!.textContent = msg;
  }, [msg]);
  const badge = (
    <span className="status">
      <i className={"dot " + (health?.mode === "LIVE" ? "" : "off")} />
      {status}
    </span>
  );
  const retry = (
    <button
      className="quiet"
      onClick={() => {
        setLists({});
        reload((x) => x + 1);
      }}
    >
      נסו שוב
    </button>
  );
  return (
    <div
      onKeyDown={(e) => {
        if (e.key === "Escape" && !panel && !closed && compact) {
          collapse(true);
          toggle.current?.focus();
        }
      }}
    >
      <section id="portal" aria-label="דף הבית">
        <div className="sky" />
        <div className="glass">
          <div className="flexline">
            <div className="word">
              <Icon name="logo" />
              Legal Desk
            </div>
            <span className="badge">{status}</span>
          </div>
          <h1>
            איך אפשר לעזור?
            <svg className="star" viewBox="0 0 32 32" aria-hidden="true">
              <path
                d="M13 5Q14 16 25 17Q14 18 13 29Q12 18 1 17Q12 16 13 5ZM25 1Q25 7 31 7Q25 7 25 13Q25 7 19 7Q25 7 25 1Z"
                fill="currentColor"
              />
            </svg>
          </h1>
          {composer(true)}
          {error && <p>{error}</p>}
          <div className="examples" hidden={pub}>
            {questions.map((q, i) => (
              <button key={q} onClick={() => ask(q)}>
                <Icon name={i ? "calendar" : "doc"} />
                {i ? "הפגישה הבאה" : "תקופת ההודעה המוקדמת"}
              </button>
            ))}
          </div>
          <div className="flexline cases">
            <h2>התיקים שלי</h2>
            <label className="find">
              <Icon name="search" />
              <input
                type="search"
                placeholder="חיפוש תיק…"
                aria-label="חיפוש לפי מספר תיק"
                value={filter}
                onChange={(e) => find(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && visible.length === 1) go(visible[0]);
                }}
              />
            </label>
          </div>
          <div className="casegrid">
            {visible.map((k) => (
              <button key={k} onClick={() => go(k)}>
                <Icon name="folder" />
                <span>
                  <bdi>{k}</bdi>
                  <small>
                    {lists[k]
                      ? documentCount(lists[k].length)
                      : lists[k] === null
                        ? "לא זמין"
                        : "טוען…"}
                  </small>
                </span>
                <Icon name="left" />
              </button>
            ))}
          </div>
          {!visible.length && (
            <p role="status">לא נמצא תיק מתאים. נסו לחפש לפי מספר התיק.</p>
          )}
        </div>
      </section>
      <aside aria-label="ניווט ראשי" ref={menu} inert={closed}>
        {compact && (
          <button
            className="icon exit"
            aria-label="סגירת הניווט"
            onClick={() => {
              collapse(true);
              requestAnimationFrame(() => toggle.current?.focus());
            }}
          >
            <Icon name="close" />
          </button>
        )}
        <button className="brand" onClick={() => go(scope, "portal")}>
          <Icon name="logo" />
          Legal Desk
        </button>
        <div className="switch">
          <Icon name={pub ? "globe" : "folder"} />
          {select()}
          <Icon name="chev" />
        </div>
        <nav>
          {[
            ["home", "chat", "שאלות בתיק"],
            ["docs", "doc", "מסמכי התיק"],
            ["public", "globe", "מידע ציבורי"],
          ].map(([key, icon, label]) => (
            <button
              key={key}
              aria-current={
                key === (pub ? "public" : page) ? "page" : undefined
              }
              onClick={() =>
                go(
                  key === "public" ? key : pub ? "A-101" : scope,
                  key === "docs" ? key : "home",
                )
              }
            >
              <Icon name={icon} />
              {label}
            </button>
          ))}
        </nav>
        {badge}
      </aside>
      <main inert={compact && !closed}>
        <header>
          <button
            className="icon"
            ref={toggle}
            aria-expanded={!closed}
            aria-label="פתיחה וסגירה של הניווט"
            onClick={() => {
              collapse(!closed);
              if (closed && compact)
                requestAnimationFrame(() =>
                  menu.current?.querySelector("select")?.focus(),
                );
            }}
          >
            <Icon name="panel" />
          </button>
          <span>{scopeName(scope)}</span>
          <button
            className="deskhome"
            aria-label="דף הבית"
            onClick={() => go(scope, "portal")}
          >
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M3 10 12 2 21 10V22H15V14H9V22H3Z" />
            </svg>
            דף הבית
          </button>
          {closed && badge}
        </header>
        {pub && sources?.notice && (
          <div className="notice">{sources.notice}</div>
        )}
        {pub && sources?.status === "UNAVAILABLE" && (
          <div role="alert">
            {sources.recovery_steps.map((s) => (
              <p key={s}>{s}</p>
            ))}
            {retry}
          </div>
        )}
        {page === "docs" ? (
          <section className="view home">
            <h1>מסמכי התיק</h1>
            {failed ? (
              <>טעינת המסמכים נכשלה{retry}</>
            ) : !rows ? (
              "טוען…"
            ) : !rows.length ? (
              "אין מסמכים"
            ) : (
              rows.map((d) => (
                <button
                  className="row"
                  key={d.doc_id}
                  onClick={() => documentPanel(d)}
                >
                  <Icon name="doc" />
                  {d.doc_name} · גרסה {d.version} ·{" "}
                  {d.signed ? "חתום" : "לא חתום"}
                  <Icon name="left" />
                </button>
              ))
            )}
          </section>
        ) : (
          <section className={"view " + (query ? "answer" : "home")}>
            <h1>{query || (pub ? "מידע ציבורי" : "שאלה חדשה")}</h1>
            {!query && (
              <p className="muted">
                {pub ? (
                  "מקורות ציבוריים"
                ) : failed ? (
                  <>טעינת המסמכים נכשלה {retry}</>
                ) : rows ? (
                  documentCount(rows.length) + " ב" + scopeName(scope)
                ) : (
                  "טוען…"
                )}
              </p>
            )}
            {pending && (
              <div aria-busy="true">
                בודק מקורות…
                <div className="loading" />
              </div>
            )}
            {answer && (
              <Answer
                answer={answer}
                inspect={() => open({ title: "בדיקת מקורות", answer })}
                cite={documentPanel}
                retry={() => ask(query)}
              />
            )}
            {error && (
              <div className="notice">
                {error}{" "}
                {query && <button onClick={() => ask(query)}>נסו שוב</button>}
              </div>
            )}
            <div className={query ? "composer" : "entry"}>{composer()}</div>
            {!query &&
              samples.map((q, i) => (
                <button className="row" key={q} onClick={() => ask(q)}>
                  <Icon name={pub ? "globe" : i ? "calendar" : "doc"} />
                  {q}
                  <Icon name="left" />
                </button>
              ))}
          </section>
        )}
      </main>
      {panel && <Panel panel={panel} close={dismiss} />}
    </div>
  );
}
createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <Workspace />
  </StrictMode>,
);
