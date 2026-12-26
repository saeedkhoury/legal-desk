// Simulated Studio interactions for checking S6 in isolation. No network, API or model.
"use strict";
const paths = {
  logo: "M2 7 12 2 22 7 12 12Z M2 12 12 17 22 12 M2 17 12 22 22 17",
  folder:
    "M2 7V5a2 2 0 0 1 2-2h5l3 3h8a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V7Zm0 2h20",
  chat: "M5 18 3 22l6-1.7a10 9 0 1 0-4-2.3Z",
  doc: "M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z M14 2v6h6 M8 12h8 M8 16h6",
  globe:
    "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M2 12h20M12 2c-6 4-6 16 0 20 6-4 6-16 0-20Z",
  calendar:
    "M5 5h14a2 2 0 0 1 2 2v13a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2M3 10h18M8 2v5M16 2v5",
  panel:
    "M4 3h16a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2M14 3v18",
  left: "m15 5-7 7 7 7",
  right: "m9 5 7 7-7 7",
  chev: "m12 6-6 6 6 6m6-12-6 6 6 6",
  up: "M12 21V3m-7 7 7-7 7 7",
  close: "M6 6l12 12M6 18 18 6",
  tick: "m4 12 5 5L20 6",
  history: "M4 10a8 8 0 1 1 2 8M4 4v6h6",
  search: "M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0M16 16l6 6",
  reset: "M4 10a8 8 0 1 1 2 8M4 4v6h6",
};
const icon = (k) =>
  '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="' +
  paths[k] +
  '"/></svg>';
const el = (s) => document.querySelector(s);
const esc = (s) =>
  s.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
const btn = (cmd, html, cls = "", label = "") =>
  '<button type="button" data-do="' +
  cmd +
  '" class="' +
  cls +
  '" ' +
  (label ? 'aria-label="' + label + '"' : "") +
  ">" +
  html +
  "</button>";
const questions = [
  "מהי תקופת ההודעה המוקדמת?",
  "מתי הפגישה הבאה?",
  "מהי תקופת ההודעה המוקדמת ומתי הפגישה הבאה?",
  "מהם תנאי התשלום בהסכם?",
];
const documents = [
  [
    "נספח חתום",
    "נספח לחוזה",
    1,
    2,
    45,
    "בתוקף",
    "tick",
    "תיקון לסעיף 4 בחוזה: תקופת ההודעה המוקדמת תהיה 45 ימים. במקרה של סתירה, הוראה זו גוברת.",
  ],
  [
    "חוזה מקורי",
    "חוזה חתום",
    2,
    4,
    30,
    "הוחלף",
    "history",
    "תקופת ההודעה המוקדמת היא 30 ימים.",
  ],
  [
    "טיוטה ישנה",
    "טיוטה לא חתומה",
    2,
    4,
    60,
    "לא חתומה",
    "doc",
    "תקופת ההודעה המוקדמת היא 60 ימים.",
  ],
  [
    "חוזה חתום",
    "חוזה חתום",
    1,
    4,
    90,
    "בתוקף",
    "tick",
    "תקופת ההודעה המוקדמת היא 90 ימים.",
  ],
];
const main = el("main"),
  side = el("aside"),
  modal = el("dialog"),
  narrow = matchMedia("(max-width:1023px)");
let scope = "A-101",
  page = "home",
  query = "",
  selected = 0,
  opener = "",
  timer,
  changed = false,
  offline = false,
  keyless = false,
  collapsed = narrow.matches,
  draft = "";
const pub = () => scope === "public",
  a = () => scope === "A-101",
  ids = () => (pub() ? [] : a() ? [0, 1, 2] : [3]);
const context = () => (pub() ? "מידע ציבורי" : "תיק <bdi>" + scope + "</bdi>");
function status() {
  return btn(
    "menu",
    '<i class="dot ' +
      (offline || keyless ? "off" : "") +
      '"></i>' +
      (keyless ? "ראיות בלבד · הדגמה" : "מצב הדגמה"),
    "status",
    "מצב הדגמה ותרחישים",
  );
}
function shell() {
  document.body.classList.toggle("closed", collapsed);
  side.inert = collapsed;
  main.inert = narrow.matches && !collapsed;
  side.innerHTML =
    (narrow.matches
      ? btn("toggle", icon("close"), "icon", "סגירת הניווט").replace(
          "<button",
          '<button style="position:absolute;left:12px;top:12px"',
        )
      : "") +
    btn("portal", icon("logo") + "Legal Desk", "brand") +
    '<div class="switch">' +
    icon(pub() ? "globe" : "folder") +
    '<select aria-label="בחירת תיק">' +
    ["A-101", "B-202", "public"]
      .map(
        (k) =>
          '<option value="' +
          k +
          '" ' +
          (k === scope ? "selected" : "") +
          ">" +
          (k === "public" ? "מידע ציבורי" : k) +
          "</option>",
      )
      .join("") +
    "</select>" +
    icon("chev") +
    "</div><nav>" +
    [
      ["home", "chat", "שאלות בתיק"],
      ["docs", "doc", "מסמכי התיק"],
      ["public", "globe", "מידע ציבורי"],
    ]
      .map(([cmd, i, l]) =>
        btn(cmd, icon(i) + l).replace(
          "<button",
          "<button " +
            (cmd === (pub() ? "public" : page === "docs" ? "docs" : "home")
              ? 'aria-current="page"'
              : ""),
        ),
      )
      .join("") +
    "</nav>" +
    status();
  side.querySelector("select").onchange = (e) => go(e.target.value);
}
function form() {
  return (
    '<form><input aria-label="שאלה" required maxlength="500" autocomplete="off" placeholder="' +
    (page === "answer"
      ? "שאלה חדשה"
      : pub()
        ? "מה תרצו לדעת?"
        : "מה תרצו לדעת על התיק?") +
    '"><button class="send" aria-label="שליחת שאלה">' +
    icon("up") +
    "</button></form>"
  );
}
function home() {
  return (
    '<section class="view home"><h1>' +
    (pub() ? "מידע ציבורי" : "שאלה חדשה") +
    '</h1><p class="muted">' +
    (pub()
      ? "מקורות לדוגמה · ללא חיבור למאגר"
      : (a() ? "3 מסמכים" : "מסמך אחד") + " ב" + context()) +
    "</p>" +
    form() +
    (pub()
      ? ["האם צריך למסור הודעת התפטרות בכתב?", "מהו סכום ההחזר עבור חניה?"]
      : questions.slice(0, 2)
    )
      .map((q, i) =>
        btn(
          "ask" + i,
          icon(pub() ? "globe" : i ? "calendar" : "doc") + q + icon("left"),
          "row",
        ),
      )
      .join("") +
    "</section>"
  );
}
let lastCase = scope;
const publicExample = () => pub() && /התפטרות/.test(query);
const notice = () => !pub() && /הודע|מוקדמ|notice|התראה/i.test(query);
const meeting = () => !pub() && /פגיש|meeting|appointment/i.test(query);
const ref = (d) => "עמוד " + d[2] + " · סעיף " + d[3];
function answer() {
  const i = ids()[0],
    d = documents[i];
  let html =
    '<section class="view answer"><h1 style="overflow-wrap:anywhere">' +
    esc(query) +
    '</h1><div class="label">' +
    (keyless
      ? "ראיות בלבד"
      : notice() || publicExample()
        ? "תשובה מבוססת מקורות"
        : meeting()
          ? "נתוני יומן לדוגמה"
          : "אין מספיק מידע") +
    btn("inspect", icon("search") + "בדיקת מקורות", "link") +
    "</div>";
  if (notice()) {
    html += keyless
      ? '<p class="reason">לא נוצרה תשובת מודל. ניתן לעיין בקטעים שאותרו.</p>'
      : '<p class="lead">תקופת ההודעה המוקדמת היא <strong>' +
        d[4] +
        " ימים</strong>.</p>" +
        (a()
          ? '<p class="reason">הנספח החתום גובר על סעיף 4 בחוזה המקורי (' +
            btn("cite1", "30 ימים", "inline") +
            "). הטיוטה (" +
            btn("cite2", "60 ימים", "inline") +
            ") לא נחתמה ולכן אינה מחייבת.</p>"
          : "");
    html +=
      '<div class="links">' +
      btn("cite" + i, icon("doc") + d[0] + " · " + ref(d), "link") +
      (a() ? btn("compare", "השוואת גרסאות" + icon("left"), "link") : "") +
      "</div>";
  }
  if (meeting() && /תשלום|payment/i.test(query) && !notice())
    html += '<p class="reason">לא נמצא מידע על תנאי התשלום במסמכי התיק.</p>';
  if (meeting())
    html +=
      '<div class="meeting"><h2>' +
      icon("calendar") +
      "הפגישה הבאה</h2>" +
      (offline
        ? '<p class="note">שירות היומן אינו זמין כרגע.</p>' +
          btn("retry", "ניסיון נוסף", "quiet")
        : !a()
          ? '<p class="note">לא נמצאה פגישה עתידית בתיק זה.</p>'
          : '<div class="time">' +
            (changed
              ? "<bdi>14.05.2030</bdi><bdi>11:30</bdi>"
              : "<bdi>12.05.2030</bdi><bdi>10:00</bdi>") +
            '</div><p class="muted">שעון ישראל · MCP בהדגמה</p>') +
      "</div>";
  if (publicExample())
    html +=
      '<p class="lead">כן, בכתב ומראש.</p><p class="reason">הדמיה בלבד · כל־זכות · הודעה מוקדמת להתפטרות</p>';
  else if (!notice() && !meeting())
    html +=
      '<p class="lead">' +
      (pub()
        ? "אין די מידע במקורות ההדגמה."
        : "לא נמצא מקור מתאים במסמכי ההדגמה של התיק.") +
      '</p><div class="next">' +
      btn("home", "חזרה לשאלות לדוגמה", "quiet") +
      "</div>";
  return html + '<div class="composer">' + form() + "</div></section>";
}
function details() {
  const inspect = page === "inspect",
    docs = page === "docs",
    items = inspect && !notice() ? [] : ids();
  const d = documents[selected],
    title = docs ? "מסמכי התיק" : inspect ? "בדיקת מקורות" : "השוואת גרסאות";
  const tiles = items
    .map((i, n) => {
      const r = documents[i];
      return btn(
        "pick" + i,
        "<div><b>" +
          (inspect ? n + 1 + ". " : "") +
          r[0] +
          "</b><small>" +
          (docs ? ref(r) : r[4] + " ימים") +
          '</small></div><span class="role">' +
          icon(r[6]) +
          r[5] +
          "</span>",
        "tile",
      ).replace("<button", '<button aria-pressed="' + (selected === i) + '"');
    })
    .join("");
  const info =
    inspect && publicExample()
      ? '<div class="info evidence">הדמיה בלבד · כל־זכות · הודעה מוקדמת להתפטרות<br>אותר קטע אחד · ' +
        (keyless ? "לא נשלח למודל" : "נכלל בהקשר המדומה") +
        "</div>"
      : inspect
        ? '<div class="info evidence"><p>הדמיה בלבד · ללא שליחה למודל</p>' +
          "<dl><dt>אותרו</dt><dd>" +
          items.length +
          " קטעים</dd>" +
          "<dt>נשלחו בהדמיה</dt><dd>" +
          (keyless ? "0 · ראיות בלבד" : items.length + " קטעים") +
          "</dd>" +
          "<dt>הוחרגו מההכרעה</dt><dd>" +
          (items.includes(2)
            ? "חוזה מקורי · הוחלף<br>טיוטה ישנה · לא חתומה"
            : "אין") +
          "</dd></dl>" +
          (meeting() ? "<p>היומן נבדק בנפרד בהדמיית MCP.</p>" : "") +
          "</div>"
        : "";
  const source = d
    ? '<section class="source"><div class="sourcehead"><div><b>' +
      d[0] +
      "</b><small>" +
      ref(d) +
      "</small></div>" +
      btn("close", icon("close"), "icon", "סגירת המקור") +
      '</div><article tabindex="-1" class="paper"><h2>' +
      d[1] +
      "</h2><h3>" +
      (selected === 0 ? "תיקון לסעיף 4" : "סעיף 4") +
      '</h3><p class="quote"><mark>' +
      d[7].replace("תיקון לסעיף 4 בחוזה: ", "") +
      "</mark></p></article>" +
      (inspect
        ? '<p class="info">' +
          context() +
          " · " +
          (keyless ? "אותר בלבד" : "נכלל בהקשר המדומה") +
          " · " +
          d[5] +
          "</p>"
        : "") +
      "</section>"
    : "";
  return (
    btn(
      "back",
      icon("right") + (docs ? "חזרה לשאלות" : "חזרה לתשובה"),
      "back link",
    ) +
    '<div class="split ' +
    (d ? "show" : "") +
    '"><div class="choices"><h1>' +
    title +
    '</h1><p class="muted">' +
    (docs || inspect ? context() : "תקופת ההודעה המוקדמת") +
    "</p>" +
    info +
    '<div class="list">' +
    tiles +
    "</div></div>" +
    source +
    "</div>"
  );
}
function render(focus) {
  shell();
  main.innerHTML =
    "<header>" +
    btn("toggle", icon("panel"), "icon", "פתיחה וסגירה של הניווט") +
    "<span>" +
    context() +
    "</span>" +
    btn(
      "portal",
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 10 12 2 21 10V22H15V14H9V22H3Z"/></svg>דף הבית',
      "deskhome",
      "דף הבית",
    ) +
    (collapsed ? status() : "") +
    "</header>" +
    (page === "home"
      ? home()
      : page === "answer"
        ? answer()
        : page === "loading"
          ? '<section class="view answer" aria-busy="true"><h1>בודק מקורות…</h1><div class="loading"></div><div class="composer">' +
            form() +
            "</div></section>"
          : details());
  window.refreshDeskGlass();
  if (main.querySelector("input")) main.querySelector("input").value = draft;
  main.querySelector("h1").tabIndex = -1;
  const target =
    narrow.matches && !collapsed
      ? "select"
      : narrow.matches && el(".paper")
        ? ".paper"
        : focus || "h1";
  (
    main.querySelector(target) ||
    side.querySelector(target) ||
    main.querySelector("h1")
  ).focus({ preventScroll: true });
  if (!focus || focus === "input") window.scrollTo(0, 0);
}
function go(k, view = "home") {
  clearTimeout(timer);
  announce("");
  scope = k;
  if (!pub()) lastCase = k;
  query = draft = opener = "";
  page = view;
  selected = narrow.matches ? -1 : ids()[0];
  if (narrow.matches) collapsed = true;
  render(view === "home" && !narrow.matches ? "input" : null);
}
const announce = (message) => {
  el("#announcement").textContent = message;
};
function ask(q) {
  if (!q.trim()) {
    main.querySelector("input")?.focus();
    return;
  }
  clearTimeout(timer);
  draft = "";
  query = q.trim();
  page = "loading";
  if (narrow.matches) collapsed = true;
  announce("בודק מקורות…");
  render("input");
  timer = setTimeout(() => {
    // Keep the focused composer and any newly typed text intact during the swap.
    page = "answer";
    const result = document.createElement("template");
    result.innerHTML = answer();
    const view = main.querySelector(".answer");
    result.content.querySelector(".composer").remove();
    view.querySelector("h1").remove();
    view.querySelector(".loading").remove();
    view.prepend(...result.content.firstElementChild.children);
    view.querySelector("h1").tabIndex = -1;
    view.removeAttribute("aria-busy");
    window.refreshDeskGlass();
    announce(
      [...main.querySelectorAll(".lead,.reason,.meeting")]
        .map((node) => node.innerText)
        .join(" "),
    );
  }, 360);
}
function menu() {
  modal.innerHTML =
    '<h2 id="demo-title">מצב הדגמה' +
    btn("dismiss", icon("close"), "icon", "סגירה") +
    '</h2><p class="muted">נתוני דוגמה בלבד. אין חיבור למודל או ליומן אמיתי.</p>' +
    [
      ["combined", "chat", "שאלה משולבת · A-101"],
      ["other", "folder", "הודעה מוקדמת · B-202"],
      ["missing", "search", "שאלה ללא מקור"],
      ["date", "calendar", changed ? "שחזור מועד הפגישה" : "שינוי מועד הפגישה"],
      ["error", "history", offline ? "חיבור מחדש ליומן" : "הדמיית תקלה ביומן"],
      [
        "evidence",
        "doc",
        keyless ? "חזרה לתשובה מדומה" : "ראיות בלבד ללא מודל",
      ],
    ]
      .map(([c, i, t]) => btn(c, icon(i) + t + icon("left"), "row"))
      .join("") +
    btn("reset", icon("reset") + "איפוס ההדגמה", "quiet");
  modal.showModal();
}
const command = (c) =>
  (c === "toggle" ? "main " : "") + '[data-do="' + c + '"]';
function back() {
  if (page === "docs") return go(scope);
  page = "answer";
  render(command(opener));
}
document.addEventListener("input", (e) => {
  if (main.contains(e.target) && e.target.matches("input"))
    draft = e.target.value;
});
document.addEventListener("submit", (e) => {
  e.preventDefault();
  ask(main.querySelector("input").value);
});
document.addEventListener("click", (e) => {
  const b = e.target.closest("button[data-do]");
  if (page === "portal") return;
  if (!b) {
    if (
      narrow.matches &&
      !collapsed &&
      !side.contains(e.target) &&
      !modal.open
    ) {
      collapsed = true;
      render(command("toggle"));
    }
    return;
  }
  const c = b.dataset.do;
  if (c === "portal") return landing();
  if (modal.open) modal.close();
  if (c === "dismiss") return;
  if (c === "menu") return menu();
  if (c === "toggle") {
    collapsed = !collapsed;
    return render(command(c));
  }
  if (c === "home" || c === "docs") return go(lastCase, c);
  if (c === "public") return go(c);
  if (c.startsWith("ask")) return ask(b.textContent);
  if (c === "retry") {
    offline = false;
    return ask(query);
  }
  if (c === "back") return back();
  if (c === "close" || c.startsWith("pick")) {
    const old = selected;
    selected = c === "close" ? -1 : Number(c.slice(4));
    return render(command("pick" + (selected < 0 ? old : selected)));
  }
  if (c === "inspect" || c === "compare" || c.startsWith("cite")) {
    opener = c;
    page = c === "inspect" ? c : "compare";
    selected = c.startsWith("cite")
      ? Number(c.slice(4))
      : narrow.matches || !notice()
        ? -1
        : ids()[0];
    return render();
  }
  if (c === "reset") {
    offline = changed = keyless = false;
    collapsed = narrow.matches;
    return go("A-101");
  }
  if (c === "date") {
    changed = !changed;
    offline = false;
  }
  if (c === "error") offline = !offline;
  if (c === "evidence") keyless = !keyless;
  if (c === "combined" || c === "other") offline = keyless = changed = false;
  scope = lastCase = c === "other" ? "B-202" : "A-101";
  ask(questions[c === "other" ? 0 : c === "missing" ? 3 : 2]);
});
document.addEventListener("keydown", (e) => {
  if (modal.open || page === "portal") return;
  if (e.key === "Escape") {
    if (narrow.matches && !collapsed) {
      collapsed = true;
      render(command("toggle"));
    } else if (el(".source")) el(command("close")).click();
    else if (el(command("back"))) back();
    else if (page !== "home") go(scope);
  }
  if (e.target.matches(".tile") && ["ArrowDown", "ArrowUp"].includes(e.key)) {
    e.preventDefault();
    const tiles = [...document.querySelectorAll(".tile")],
      n = tiles.indexOf(e.target);
    tiles[
      (n + (e.key === "ArrowDown" ? 1 : -1) + tiles.length) % tiles.length
    ].click();
  }
});
narrow.onchange = () => {
  collapsed = narrow.matches;
  if (page !== "portal") render();
};
const portal = el("#portal"),
  field = el("#question input"),
  picker = el("#question select"),
  find = el(".find input");
portal
  .querySelectorAll("[data-symbol]")
  .forEach((t) => t.insertAdjacentHTML("afterbegin", icon(t.dataset.symbol)));
const caseKeys = ["A-101", "B-202"];
el(".casegrid").innerHTML = caseKeys
  .map(
    (k, i) =>
      "<button>" +
      icon("folder") +
      "<span><bdi>" +
      k +
      "</bdi><small>" +
      (i ? "מסמך אחד" : "3 מסמכים") +
      "</small></span>" +
      icon("left") +
      "</button>",
  )
  .join("");
function landing() {
  clearTimeout(timer);
  announce("");
  document.body.classList.add("landing");
  main.replaceChildren();
  side.replaceChildren();
  page = "portal";
  draft = query = "";
  field.value = find.value = "";
  picker.value = scope;
  updateChoice();
  filterCases();
  el("#portal h1").focus();
  scrollTo(0, 0);
}
function enterCase(k, q) {
  document.body.classList.remove("landing");
  go(k);
  if (q) ask(q);
}
function filterCases() {
  const term = find.value.trim().replace(/[- ]/g, "").toLowerCase();
  portal
    .querySelectorAll(".casegrid button")
    .forEach(
      (b, i) =>
        (b.hidden = !caseKeys[i].replace("-", "").toLowerCase().includes(term)),
    );
  el("#portal p").hidden = !!el(".casegrid button:not([hidden])");
}
function updateChoice() {
  const general = picker.value === "public";
  field.placeholder = general
    ? "שאלו על מידע ציבורי…"
    : "שאלו את העוזר על התיק…";
  el(".examples").hidden = general;
  el("#portal p").textContent = "לא נמצא תיק מתאים. נסו לחפש לפי מספר התיק.";
}
picker.onchange = () => {
  field.value = "";
  updateChoice();
};
find.oninput = filterCases;
find.onkeydown = (e) => {
  if (
    e.key === "Enter" &&
    portal.querySelectorAll(".casegrid button:not([hidden])").length === 1
  )
    el(".casegrid button:not([hidden])").click();
};
portal
  .querySelectorAll(".casegrid button")
  .forEach((b, i) => (b.onclick = () => enterCase(caseKeys[i])));
portal
  .querySelectorAll(".examples button")
  .forEach((b, i) => (b.onclick = () => enterCase(picker.value, questions[i])));
el("#question").onsubmit = (e) => {
  e.stopPropagation();
  e.preventDefault();
  if (field.value.trim()) enterCase(picker.value, field.value);
};

go("A-101");
