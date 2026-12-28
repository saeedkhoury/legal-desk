"""Map questions to the fields available in each synthetic case, before selection."""

from . import facets
from . import intent_search as i
from .anchored import ADMIN, CONTENT, TIME
from .bge import BGEReranker
from .contextual import retrieve_contextual
from .index import CaseIndex
from .search import Hit, Selection, apply_gate
from .semantic import CATALOG, excluded

# No clause sets a processing deadline, effective-delivery time or retention period.
TIMING = i.words(
    r"שעה|שעות|שנים|שנה\b|חודשים|משך|זמן|מתי|ממתי|עד מתי|יום\b|ימי\b|ימים|מועד"
    r"|תאריך|רגע|כמה פעמים|כל כמה|תקופ|כמה זמן|כמה שבועות|תוך|כעבור|לאחר כמה|תדיר"
)
# A mandate to retain proof is not an acknowledgement, sanction or procedure.
INDIRECT = i.words(
    r"כאילו|רואים (?:את|אות)|נחשב(?:ת)? (?:שה|כ[מנ])|נקרא[הת]|לקרוא|אישר קבלה"
    r"|לתת מענה|להשיב|תשובה|להגיב|איסוף|דואר חוזר|חוזר לשולח|לנסות|נסיון נוסף"
    r"|אפס\b|לאפס|לבקש מחדש|לדווח|הפר[הת]|דין משמעתי|חשוף ל|קיצור|קצרה יותר"
    r"|לדלג|לפטור|לוותר|פטור|ללא הודעה מוקדמת|בלי הודעה מוקדמת|להאריך"
    r"|לחשב|פדיון|לנצל|החלפ[הת] כתוב|שינוי מען|שיניתי כתובת|לגבות|גיבויים|למחוק"
    r"|עובר (?:הסמכה|הכשרה)|רישיון|מדריך הסמכ|להסיר|שלילת|במקומו|לפקח|בקרה"
    r"|שפה|לתרגם|תוקף ה?הסמכ|פרוטוקול|נהלי|בקשת|טופס בקש|עותקים|בדיעבד"
    r"|לערער|תלונה|הפצה פנימית|לפנות במקרה|כיצד מקבלים|איך מקבלים|בעלים"
    r"|להעניש|סודיות|לשנות|לערוך|לייצא|מעקב|רשאי לתקן|תיקונים|נערכת|הכשרה"
)
# Require a concrete subject independently of a channel, verb, or question word.
NOTICE = i.words(r"התרעה|הודע(?:ות|ה|ת)\b|התרא[הת]|הודיע|להודיע|מודיע|מודיעה|מתריע")
MAIL = i.words(r"דואר|משלוח|נמען|מכתב|מסירה|אישור שליחה|כתב רשום|ערוץ תקשורת|התכתבו|הודעתי|כתובת")
ITEMS = i.words(r"מסמ[ךכ]|שרטוט|קוב[ץצ]|קבצ|קבצי|תרשים|תרשימ|חומר")
SERVICE = i.words(r"רשומ|פניי?ה|פניות|דוח|דו ח|מערכת ה?שירות|צוות ה?שירות|נתוני השירות")
ACCESS = i.words(r"הסמכ|הסמיך|הרשאה|רשאי|להציץ|לראות|להסתכל|לפתוח|מורש|נחשף|מאשר")
DEFINE = i.words(
    r"נכלל|מתכוונים|נכנס|סוג|הכוונה|משמע|מכנים|כינוי|מסווג|נקרא|נופל|קטגורי|כותרת|המשמעות|פירוש|מה נכנס|איך קוראים"
)
TRANSFER = i.words(r"לשלח|לשלוח|שולחת|תשלח|החוצה|לשתף|להוציא|רשות|אישור|מחוץ|היתר")


def fields(text: str, case_id: str) -> set[str]:
    if not text or excluded(text, case_id) or i.any_of(text, ADMIN, INDIRECT, CONTENT):
        return set()
    period = i.any_of(text, i.EARLY_NOTICE, i.ENDING) or (
        NOTICE.search(text) and i.words(r"מראש|לפני עזיב|סיום העסק").search(text)
    )
    if period and i.any_of(
        text, TIME, i.DURATION, i.DAY_COUNT, i.AMENDMENT, i.VALIDITY, facets.TERM
    ):
        return {"PERIOD"}
    if TIMING.search(text) or (period and not i.MEDIUM.search(text)):
        return set()
    if i.TRAINING.search(text):
        return {"DRAFT"}
    if case_id == "A-101" and i.any_of(text, ITEMS, i.MATERIALS, i.OUTSIDER):
        topics = set()
        if i.any_of(text, i.DEFINE, DEFINE, facets.CLASSIFY, i.EMPLOYER_GIVES, i.FOR_THE_JOB):
            topics.add("DEFINITION")
        if i.any_of(text, i.STORE, i.SHARE, i.OUTSIDER, TRANSFER, facets.HANDLING):
            topics.add("HANDLING")
        return topics
    if case_id == "B-202" and i.any_of(text, SERVICE, i.RECORDS, i.TEAM):
        topics = set()
        if i.any_of(
            text,
            i.DEFINE,
            DEFINE,
            facets.CLASSIFY,
            i.RECORDED,
            i.words(r"פניי?ה|דוח|דוחות|מערכת השירות|נרש"),
        ):
            topics.add("DEFINITION")
        if i.any_of(
            text,
            i.ACCESS,
            ACCESS,
            i.TEAM,
            facets.PERMISSION,
            i.SHARE,
            i.words(r"רואה|לחשוף|חשוף|לגלות|פתיח|לקרוא"),
        ):
            topics.add("ACCESS")
        return topics
    if i.any_of(text, MAIL, i.REGISTERED) or (i.MESSAGE.search(text) and not period):
        return {"DELIVERY"}
    return set()


def retrieve_fields(
    index: CaseIndex, collection: str, question: str, model: BGEReranker
) -> tuple[list[Hit], list[Selection], list[tuple[Hit, str]]]:
    case = collection.removeprefix("case:")
    requested = fields(i.in_scope(i.normalize(question), case.casefold()), case)
    hits, _, _ = retrieve_contextual(index, collection, question, model)
    allowed = {
        chunk for k, v in CATALOG[collection].items() if k in requested for chunk in v.chunks
    }
    seed = next((hit for hit in hits if hit.chunk.chunk_id in allowed), None)
    return hits, *apply_gate(index, collection, hits, lambda hit: hit == seed)
