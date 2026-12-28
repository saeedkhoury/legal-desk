"""Hebrew query expansion for contract search. Never use the expansion as evidence."""

import re
import unicodedata

from .index import CaseIndex
from .relevance import CASE_SETTINGS, retrieve
from .search import apply_gate


# Vocabulary describes concepts, never clause IDs, answers, calendar data or case IDs.
# Lookup is still limited to the active index and uses the frozen relevance threshold.
def normalize(question: str) -> str:
    normalized = "".join(
        c for c in unicodedata.normalize("NFKD", question) if not unicodedata.combining(c)
    )
    return " ".join(re.findall(r"[א-ת]+", normalized))


def expand_query(question: str) -> str:
    text = normalize(question)

    def has(pattern: str) -> bool:
        return re.search(pattern, text) is not None

    # A question about an exception, fee, penalty or retention period needs its own
    # supporting evidence. Adding generic topic words would obscure that distinction.
    if has(
        r"חריג|פטור|ללא הודעה|בלי הודעה|ויתור|לוותר|פיצוי|קנס|עלות|מחיר|"
        r"תשלו|שכר|משכורת|חופש|ניסיון|נזק|הפרה|סנקצי|תוקף|מחיק|למחוק|לכמה זמן|"
        r"באיזו תדירות|איחור|אובדן|אבד|גניב|אבטח|הצפנ|ביטול|חידוש|מועד אחרון|"
        r"שעות|החזר|חלף|תקלה|מחלוקת|ערעור"
    ):
        return question
    notice = has(r"הודע\w* (?:ה)?מוקדמ|התרעה מראש|התראה מראש|ימי הודעה")
    advance = has(r"מראש") and has(r"להודיע|הודע|התפטר|פיטור|לפטר|עזיב|עוזב|לעזוב|סיום")
    termination = has(r"התפטר|פיטור|לפטר|עזיב|עוזב|לעזוב|סיום") and has(r"הודע|להודיע|מתריע")
    if (notice or advance or termination) and has(
        r"תקופ|משך|כמה|זמן|ימים|מתי|אורך|מועד|נוסח|גובר|מחייב|סתירה"
    ):
        topic = "תקופת ההודעה המוקדמת"
    elif has(r"כמה|מתי|עד איזה|איזה מועד"):
        return question
    elif has(r"גיש[הת]|לצפות|לראות|לקרוא|לעיין|מורש|הרשא|הסמכ|מסמיך") and has(
        r"שירות|שרות|רשומ|דוחות|פניות"
    ):
        topic = "גישה לרשומות השירות"
    elif has(r"חומרי|קבצים|קובצי|מסמכי|מסמכים|תרשימים") and has(
        r"שמור|שמירה|שמירת|אחס|מאחס|תיקי[יה]|להעביר|העבר|למסור|חיצוני|לשתף|"
        r"שיתוף|להפיץ|להוציא|לשלוח|להציג"
    ):
        topic = "ישמור את חומרי העבודה בתיקייה"
    elif has(r"הודעות|הודעה|דואר|מכתב|משלוח|מסירה|התכתב") and has(
        r"צדדים|בכתב|שלח|שולח|לשלוח|משלוח|למסור|מוסר|מסיר|נמסר|יימסר|העבר|"
        r"מייל|דואר|אישור|כתובת|הוכח|אסמכת|אופן|דרך|ערוץ|אמצעי|איך|כיצד"
    ):
        topic = "הודעות בין הצדדים"
    elif has(
        r"נחשב|נכלל|כולל|מוגדר|מגדיר|הגדר|מונח|משמעות|הכוונה|מתכוון|מכנה|"
        r"מהם|מהן|אילו סוגי|אילו|איזה|מה מכיל|מה כולל|משתייך|שייך"
    ):
        if has(r"חומרי (?:ה)?עבודה|תרשימים|קובצי מקור"):
            topic = "חומרי עבודה מסמכים תרשימים"
        elif has(r"רשומ\w* (?:ה)?שירות|דוחות טיפול|פניות"):
            topic = "רשומות שירות דוחות טיפול"
        else:
            return question
    else:
        return question
    return question if topic in text else f"{question} {topic}"


FACETS = (
    r"פיצוי|קנס|סנקצי",
    r"משכורת|שכר|תשלו|עלות|מחיר|תקציב",
    r"חריג|פטור|ללא הודעה|בלי הודעה|לוותר|ויתור",
    r"תוקף|יפוג|פקיע",
    r"מחיק|למחוק|להשמיד|השמד",
    r"שעות|שעה",
    r"באיזו תדירות|כל כמה",
    r"אובדן|אבד|גניב",
    r"ביטול|לבטל",
    r"איחור|מאחר",
    r"תקלה|כשל",
    r"ערעור|לערער",
    r"החזר|להחזיר",
    r"תקופת שמיר|לכמה זמן|כמה זמן (?:יש |צריך |חייבים )?לשמור",
    r"חופשה|חופשת",
    r"תקופת (?:ה)?ניסיון",
    r"שנים|חודשים|שבועות",
    r"סכום|גובה ה|ריבית",
    r"גיבוי|גבות|גיבויים",
    r"פורמט|סיומת|סוג קובץ",
    r"להאריך|הארכ|לקצר|קיצור|לשנות|שינוי",
    r"סודיות|תחרות|בלעדיות",
    r"הצפנ|אבטח|סיסמ",
    r"תדירות|מספר פעמים|מקסימ|מינימ",
    r"מועד אחרון|תוך כמה|בתוך כמה|ימי עסקים",
    r"סיום העבודה לאחר|לאחר סיום|אחרי סיום",
)


def retrieve_case(index: CaseIndex, collection: str, question: str):
    hits, selected, excluded = retrieve(index, collection, expand_query(question), CASE_SETTINGS)
    # A high topic match alone cannot support a request for a specific constraint.
    # Require explicit wording for these facets in the same candidate passage.
    text = normalize(question)
    required = [facet for facet in FACETS if re.search(facet, text)]
    if required:

        def supported(hit):
            return CASE_SETTINGS.passes(hit) and all(
                re.search(facet, normalize(hit.chunk.text)) for facet in required
            )

        selected, excluded = apply_gate(index, collection, hits, supported)
    return hits, selected, excluded
