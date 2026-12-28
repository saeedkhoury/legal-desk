"""Reject requests for facets that no clause of the selected case covers (T-12).

The facets follow the outside-scope lists in scope.json. A pattern describes what is being asked,
not a word that merely appears, and a request is rejected only when every question in it is
unsupported. Questions that a clause answers indirectly, such as whether another delivery channel
is allowed, are left to the relevance gate.
"""

import re
from dataclasses import dataclass

from .intent_search import (
    INTERROGATIVE,
    MATERIALS,
    RECORDS,
    any_of,
    in_scope,
    normalize,
    questions,
    words,
)

GAP = r"(?:\w+ ){0,3}"  # A few words between the parts of one request.

PAY = words(
    r"שכר(?:י|ה|ו|ך|נו)?\b|משכור|בונוס|מענק(?:ים)?\b|עמל(?:ה|ת|ות)\b|תגמול|פנסי|השתלמות|תלוש"
    r"|פיצוי|תשלו[םמ]|שלם\b|שלמ(?:ים|ו)\b|[יתנא]של(?:ם|מו)\b|שול(?:ם|מ)"
    r"|כסף|סכום\b|מחיר|דמי\b|הוצאות\b|כמה (?:זה )?(?:עולה|יעלה|תעלה)\b"
)
# At most one article or preposition, so "להעלות" (to upload) is not read as a cost.
COST = re.compile(r"(?<!\w)[וש]?[הבל]?עלות(?:ו|ה|ם)?\b")
LEAVE = words(
    r"חופש(?:ה|ת|ות)?\b|מחל(?:ה|ת)\b|חול(?:ה|ים)\b|הבראה|מילואים|לידה\b|הי?ריו[ןנ]|היעדר"
    r"|שעות ה?(?:נוספות|עבודה)|משמר(?:ת|ות)\b"
)
CONDITIONS = words(
    r"תקופת ה?ניסיו[ןנ]|עובד(?:ת|ים)? בניסיו[ןנ]|רכב\b|נסיעות\b"
    r"|(?:עבודה|לעבוד|עובד(?:ת|ים)?) (?:\w+ )?(?:מהבית|מרחוק)"
    r"|(?:מקבל(?:ת|ים)?|לקבל) (?:\w+ )?(?:טלפון|מחשב)\b"
    r"|תחרות\b|להתחרות|הגבלת ה?עיסוק|לעבוד (?:\w+ ){0,2}[לב]?ה?מתחר"
)
OWNERSHIP = words(
    r"קניי?[ןנ]|זכויות ה?יוצרים|פטנט|בעלות\b|(?:מי|מיהו) ה?בעלי?ם?\b|למי (?:\w+ )?(?:שייך|שייכ)"
)
LEGAL = words(
    r"שיפוט|שיפוי|ביטוח|בית ה?(?:משפט|דין)\b|בוררות|גישור|תביע(?:ה|ת|ות)\b|לתבוע|כוח עליון"
    r"|הדין החל|(?:איזה|מה|מהו) ה?(?:דין|חוק) (?:\w+ )?(?:חל|יחול)\b"
    r"|קנס(?:ות)?\b|עונש|סנקצי|השלכ(?:ה|ות)\b|נזק|אחריות (?:משפטית|פלילית|כספית)"
)
COUNTING = words(
    r"ימי (?:עסקים|לוח)\b|קלנדרי|נספר(?:ת|ים|ות)?\b|להיספר"
    rf"|(?:מתי|מאיזה (?:יום|תאריך|מועד)) {GAP}(?:מתחיל|סופרים)"
)
SIGNING = words(
    rf"(?:מתי|באיזה (?:תאריך|יום|מועד)|תאריך|מועד) {GAP}(?:נחת[םמ]|חתמ|ה?חתימ)"
    r"|נכנס(?:ה|ו)? לתוקף|[יתנ]יכנס(?:ו)? לתוקף|מי (?:\w+ )?חת(?:ם|מו?)\b"
)
RETURN = words(
    r"החזיר|[יתנא]חזיר|החזר(?:ה|ת)\b|(?:השבה|השבת|להשיב) (?:\w+ )?ה?(?:חומר|מסמכ|ציוד|רשומ)"
    r"|[יתנא]?מחוק|מחיק|מוחק|השמיד|[יתנא]שמיד|השמד|לגרוס|גריס"
)
RETENTION = words(
    rf"(?:כמה (?:זמן|שנים|חודשים|ימים)|עד מתי) {GAP}[להמ]?(?:[יתנא]?שמור|נשמר|שומר|החזיק|שמר)"
    r"|(?:משך|תקופת) ה?שמיר(?:ה|ת)\b"
)
SECURITY = words(r"מוצפנ|הצפין|גיבוי|לגבות\b|הצפנ(?:ה|ת)\b|סיסמ")
RESPONSE = words(
    rf"(?:כמה (?:זמן|ימים|שעות)|עד מתי|מתי) {GAP}"
    r"(?:להגיב|[יתנ]גיב|מגיב|לענות|עונ(?:ה|ים)|לאשר|[יתנא]אשר)"
    r"|זמנ?[ןי]? ה?(?:תגובה|מענה|טיפול)\b"
)
DEEMED = words(
    rf"(?:מתי|תוך כמה|[במ]איזה (?:רגע|מועד|יום)) {GAP}"
    r"[כשל]?(?:נמסר|התקבל|[יתנמ]תקבל|הגיע|[יתנ]גיע|מגיע(?:ה|ות)?\b(?! ל))"
)
OUTAGE = words(
    r"תקלה|תקלות|השבתה"
    r"|מערכת (?:\w+ ){0,2}(?:מושבת|קרסה|נפלה|(?:לא|אינה) (?:עובדת|פועלת|זמינה|פעילה))"
)
REVOKED = words(
    r"(?:מסתיי?מ(?:ת|ים|ות)?|פוקע(?:ת)?|פג תוקף|פג(?:ה)?|סיום|לבטל|ביטול|לשלול|שליל(?:ה|ת)|תוקף|לחדש|חידוש) (?:\w+ ){0,2}[הל]?(?:גיש(?:ה|ת)|הרשא|הסמכ)"
    r"|(?:גישה|הרשאה|הרשאות|הסמכה) (?:\w+ ){0,2}(?:מסתיי?מ|מתבטל|בוטל|פוקע|פג|נשלל|בתוקף)"
)
ADDRESS_CHANGE = words(
    r"(?:לשנות|שינוי|שינ(?:ה|ית|יתי)|לעדכן|עדכון|להחליף|החלפת) (?:\w+ ){0,2}ה?כתובת"
    r"|עבר(?:תי|נו)? דירה"
)
IDENTITY = words(
    r"(?:שם|שמו|שמה|שמם|שמות) (?:של )?ה?(?:מנהל|אחראי|מאשר|חברי|אנשי)"
    r"|איך קוראים ל?ה?(?:מנהל|אחראי|מאשר)|(?:מה|מהו) ה?מספר ה?טלפון|פרטי ה?קשר"
)
PROCEDURE = words(
    r"תדירות|באיזו תכיפות|כל כמה|מספר ה?עותקים|כמה עותקים|פורמט|סיומת|גודל ה?קובץ"
    r"|לוח זמנים|כמה זמן מראש (?:צריך )?לבקש"
    r"|אובד[ןנ]|תקופת תוקף|תקופת ה?התיישנות|זכויות סוציאליות|מחליף (?:את )?ה?מנהל"
    r"|היעדרו|בהעדר|ממלא מקום|ערעור|לערער|סירוב|מסרב|סירב"
)
SHARED = (
    PROCEDURE,
    PAY,
    COST,
    LEAVE,
    CONDITIONS,
    OWNERSHIP,
    LEGAL,
    COUNTING,
    SIGNING,
    RETURN,
    RETENTION,
    SECURITY,
    RESPONSE,
    DEEMED,
    OUTAGE,
    REVOKED,
    ADDRESS_CHANGE,
    IDENTITY,
)

# Changing or breaching the notice terms. Where a case has an amendment, it may answer these.
CONSEQUENCE = words(
    r"מה (?:קורה|יקרה|קרה|עושים|יהיה) (?:אם|כש|במקרה)(?=.*(?<!\w)[ושהבלכמ]{0,3}"
    r"(?:לא|אינ[והםן]|הפר(?:ה|ת)?|מפר|[יתנא]פר|אבד\w*|נגנב\w*|דלפ\w*|דליפ\w*)\b)"
)
ADJUST = words(
    r"[יתנא]?וותר|ויתור|לקצר|[יתנא]קצר|קיצור|להאריך|[יתנא]אריך|הארכ(?:ה|ת)\b"
    r"|לאלתר|מיי?ד(?:י|ית|יים|יות)\b|עיל(?:ה|ת|ות)\b|לנמק|נימוק|שימוע"
    r"|באי?לו (?:מקרים|נסיבות) (?:\w+ )?(?:לפטר|מפטרים)"
)
REVISION = words(r"נספח|טיוט|תיקו[ןנ] ל|סתיר|סותר|גרס(?:ה|ת|אות) ה?(?:קודמ|ישנ|מוקדמ)|סדר ה?עדיפו")

# Handling the case documents once employment has ended.
AFTER_END = words(
    r"(?:אחרי|לאחר|בתום|בסיום|עם) (?:סיום|תום|ה?עזיב|ה?פיטור|ה?התפטר|ה?העסקה"
    r"|ש(?:אעזוב|עזבתי|אתפטר|התפטרתי|פוטרתי|אסיים))"
    r"|בסיום ה?עבודה|כש(?:אני )?(?:אעזוב|עוזב|מסיי?ם|אסיים)"
)

MATERIAL_TERMS = r"חומרי ה?עבודה|מסמכי ה?הדרכה|דפי ה?תרגול"
RECORD_TERMS = r"רשומ(?:ות|ת) ה?שירות|דוחות ה?טיפול"
# "Is a pay slip a work material?" asks about the definition, not about pay.
CLASSIFIES = re.compile(
    r"(?<!\w)(?:(?:נחשב|[יתנ]יחשב|נכלל|[יתנ]יכלל|כלול|מוגדר)\w* (?:\w+ ){0,2}"
    r"|(?:הם|הן|הוא|היא) (?:חלק )?)"
    rf"[לכבמ]?(?:{MATERIAL_TERMS}|{RECORD_TERMS})"
)


@dataclass(frozen=True)
class CaseScope:
    """Subjects one case defines, subjects only another case defines, and its other gaps."""

    own: re.Pattern[str]
    foreign: re.Pattern[str]
    gaps: tuple[re.Pattern[str], ...]
    has_revisions: bool


CASES = {
    "a-101": CaseScope(
        own=words(MATERIAL_TERMS),
        foreign=words(rf"{RECORD_TERMS}|צוות ה?שירות\b"),
        # "To whom does the manager send it?" must not match, so no prefix except ו.
        gaps=(re.compile(r"(?<!\w)ו?(?:(?:איזו|מה|מהי) ה?כתובת\b|מי (?:הוא )?ה?מנהל)"),),
        has_revisions=True,
    ),
    "b-202": CaseScope(
        own=words(RECORD_TERMS),
        foreign=words(MATERIAL_TERMS),
        gaps=(
            REVISION,
            words(r"תיקיי?ה ה?(?:מוגנת|ארגונית)"),
            words(r"(?:הסמכה|הרשאה) (?:\w+ ){0,3}(?:בכתב|בעל פה)\b"),
        ),
        has_revisions=False,
    ),
}

# Background that is mentioned but not asked about.
BACKSTORY = re.compile(
    rf"^(?![^,]*(?<!\w){INTERROGATIVE}\b)[^,?]*(?<!\w)"
    r"(?:כי|בגלל|עקב|בעקבות|מאחר|מכיוון|למרות|מלבד|חוץ מ\w+)\b[^,?]*,\s*"
    rf"(?=.*(?<!\w){INTERROGATIVE}\b)"
)
DISCLAIMED = re.compile(
    r"(?<!\w)ו?לא (?:שואל(?:ת)? )?(?:על|לגבי|בנוגע|בעניין|לפי) [^,.;?!]+?(?=,| אלא|[.;?!]|$)"
)


def asked(question: str) -> str:
    """Remove leading background and subjects the user explicitly sets aside."""
    return DISCLAIMED.sub(" ", BACKSTORY.sub("", question))


def outside(question: str, scope: CaseScope | None) -> bool:
    """Decide whether one question asks only for something the case does not cover."""
    if scope is not None:
        if scope.foreign.search(question) and not scope.own.search(question):
            return True
        if any_of(question, *scope.gaps):
            return True
    if CLASSIFIES.search(question):
        return False
    if any_of(question, *SHARED):
        return True
    if AFTER_END.search(question) and any_of(question, MATERIALS, RECORDS):
        return True
    amended = scope is not None and scope.has_revisions and REVISION.search(question)
    return not amended and any_of(question, CONSEQUENCE, ADJUST)


def unsupported(question: str, case_id: str) -> bool:
    """Return True when nothing the user asks can be answered from the selected case.

    A mixed request returns False, so its supported part can still be retrieved.
    """
    case = case_id.strip().casefold()
    text = in_scope(normalize(question), case)
    if not text:
        return True
    scope = CASES.get(case)
    return all(outside(asked(part), scope) for part, _ in questions(text))
