"""Intent-aware retrieval for the Hebrew case collections.

Hybrid search ranks one case. A passage is accepted only when the question asks about a topic
that the passage itself covers, so similar wording alone is never enough. Topics are recognized
from domain vocabulary in both the question and the passage text, never from document IDs.
Anything unrecognized is rejected. Hits keep the raw scores produced by the search.
"""

import re
from collections.abc import Callable
from dataclasses import dataclass

from .index import CaseIndex
from .ingestion import HIDDEN, Chunk
from .search import Hit, Selection, apply_gate, search

TOP_K = 3
PREFIX = r"(?<!\w)[ושהבלכמ]{0,4}"


def words(stems: str) -> re.Pattern[str]:
    """Match Hebrew stems at a word start, allowing attached prefixes such as ו, ה and ל."""
    return re.compile(rf"{PREFIX}(?:{stems})")


def normalize(text: str) -> str:
    text = re.sub(r"[־–—]|(?<=[א-ת])-(?=[א-ת])", " ", HIDDEN.sub("", text).casefold())
    return re.sub(r"\s+", " ", re.sub(r"[\"'״׳“”„‘’]", "", text)).strip()


# Subjects. A generic document word is weaker evidence than a term defined by the case.
MATERIALS = words(
    r"חומרי? ה?עבודה|חומרים|חומר(?! (?:גלם|רקע))\b|קו?בצי|קבצים|קובץ|קוד(?: ה?מקור)?\b"
    r"|תרשימי?ם?\b|שרטוט|דיאגרמ|סקיצ|תוכניות עבודה"
)
RECORDS = words(
    r"רשומ(?:ה|ות|ת)\b|דו?ח(?:ות)? ה?(?:טיפול|שירות)|דוחות\b|קריאו?ת ה?שירות"
    r"|פני(?:יה|ות|ית|יית)\b|(?:תיעוד|היסטוריית|נתוני|מידע על) ה?(?:טיפול|שירות|לקוח|פניות)"
)
TRAINING = words(
    r"(?:מסמכי|חומרי|דפי|חוברות|חוברת|מסמך) ה?(?:הדרכה|תרגול|לימוד)|מדריכי? ה?(?:שימוש|למשתמש)"
    r"|מדריכים\b"
)
DOCUMENTS = words(r"מסמכי?ם?\b|מידע\b|ניירת|מצגו?ת|תיעוד\b|תיקיי?ה|תיקיי?ת")

# Definition questions.
DEFINE = words(
    r"נחשב|י?יחשב|תיחשב|הגדר|מגדיר|מוגדר|להגדיר|כלול|כולל|נכלל|נכנס(?:ים|ות|ת)? (?:ל|ב|תחת)"
    r"|פירוש|משמעות|הכוונה|מתכוונ|מונח|שייכ|שייך|משתייכ|מכנה|מכונ|נקרא|בגדר|דוגמ"
    r"|(?:מה|מהם|מהן|מהי|מהו)\s+(?:זה|זאת|אלה|אלו|הם|הן|בדיוק|בעצם)\b|(?:מהם|מהן|מהי|מהו)\b"
    r"|אי?לו סוגי|מה זה אומר|נופל|נופלים|מהווה|מהווים|מוגדרים|קטגורי|בתור\b"
)
EMPLOYER_GIVES = words(r"(?:מעסיק|מנהל|חברה|מעביד)\s+(?:\w+\s+){0,2}(?:מוסר|מסר|נתן|נותן|העביר לי)")
FOR_THE_JOB = words(r"תפקיד|מילוי|צורך ה?עבודה|לביצוע ה?עבודה|כדי לעבוד")
RECORDED = words(r"נרשמ|רושמ|לרשום|מתועד|מתעד|לתעד")

# Handling and access.
STORE = words(
    r"[יתנאמ]?שמור|שמיר|שומר|נשמר|[יתנא]?אחס[ןנ]|אחסון|מאחסנ|מאוחסנ|איפה|היכן|היכ[ןנ]|לשים"
    r"|להניח|להחזיק|מחזיק|תיקיי?|ענן|כונן|דיסק|דרייב|drive|dropbox|usb|מחשב ה?(?:פרטי|אישי|ביתי|נייד)"
    r"|הביתה|בבית\b|להעתיק|להעלות|להוריד"
)
SHARE = words(
    r"[יתנא]?העביר|מעביר|העברת|העברה|[יתנא]?שתפ|[יתנא]?שתף|משתפ|שיתוף|[יתנא]?שלוח|שולח|נשלח"
    r"|לשלוח|למסור|[יתנא]?חשוף|לחשוף|חשיפ|לגלות|להראות|להציג|לפרסם|לתת|להפיץ|להוציא|הוצאת"
    r"|[יתנא]?פנות את"
)
OUTSIDER = words(
    r"חיצוני|מבחוץ|מחוץ|חוץ|צד(?:ד)? (?:ג|שלישי)|צדדים שלישיים|קבל[ןנ]|ספק(?:ים)?\b|יוע[ץצ]"
    r"|מתחר|פרילנס|חבר(?:ים|ה)? ש?לי|זרים?\b|גורם|גורמים|לקוח"
)
ACCESS = words(
    r"גיש(?:ה|ת|ות)\b|[יתנא]?גשת|לגשת|ניגש|נגיש|[יתנא]?צפו?ת|צופ(?:ה|ים)\b|[יתנא]?ראות|רואה|רואים"
    r"|[יתנא]?עיי?[ןנ]|לעיין|עיון|מעיינ|לפתוח|[יתנא]?כנס|להיכנס|לקרוא|חשופ|חשוף|מורש|מוסמכ|מוסמך"
    r"|הוסמ|[יתנא]?הסמיך|מסמיך|הרשא"
)
ACCESS_NOUN = words(r"גיש(?:ה|ת)\b|הרשא|מורש|מוסמכ|מוסמך|הוסמ|מסמיך|להסמיך")
TEAM = words(r"צוות")
OTHER_ACCESS = re.compile(r"(?:גישה|לגשת|הרשאה|כניסה|להיכנס) (?:אל )?ל(?!חבר|צוות|עובד|מי\b)\w+")
PERSONAL = words(r"תלוש|רפואי|תעוד(?:ה|ת|ות)\b|זהות\b|תיק ה?אישי|קורות חיים|המלצה|ביטוח")

# Messages between the parties.
MESSAGE = words(
    r"הודע(?:ה|ת|ות)\b|מתקשר|הודעתי|[יתנא]?הודיע|מודיע|הודיע|הודיעו|מכתבי?ם?\b|התרא(?:ה|ות|ת)\b|עדכו[ןנ]"
    r"|לעדכן|להתריע|תקשורת|להתכתב|התכתבות|לתקשר|לפנות ל|[יתנא]?פנות אל"
)
CHANNEL = words(
    r"איך|כיצד|באיזו? (?:אופן|דרך|צורה|אמצעי|ערוץ|מערכת|כתובת)|לאיזו כתובת|לאן|אמצעי|ערוצ|ערוץ"
    r"|בכתב\b|כתוב|בעל פה|עלפה|טלפון|טלפוני|ו?ווא?טסאפ|ו?ווטסאפ|ואטסאפ|וואצאפ|whatsapp|sms|סמס"
    r"|מסרון|מייל|אימייל|דואל|אלקטרוני|email|mail|פקס|דואר|שליח|מערכת ה?הודעות|פורטל|slack|סלאק"
    r"|teams|טימס|בפנים|פנים אל פנים"
)
MEDIUM = words(
    r"בכתב\b|בעל פה|טלפון|ו?ווא?טסאפ|ו?ווטסאפ|ואטסאפ|וואצאפ|whatsapp|sms|סמס|מסרון|מייל|אימייל"
    r"|דואל|email|פקס|דואר|מערכת ה?הודעות"
)
REGISTERED = words(r"דואר (?:ה)?רשום|מכתב רשום|מערכת ה?הודעות")
SEND = words(
    r"[יתנא]?שלח|[יתנא]?שלוח|שולח|נשלח|משלוח|[יתנא]?מסור|נמסר|מוסר|מסיר(?:ה|ת)|מסר(?:תי|נו)?\b"
    r"|[יתנא]?מסר|הגיע|התקבל|קיבל|נמע[ןנ]|צדדים|להעביר|מעביר"
)
PROOF = words(
    r"הוכח|להוכיח|מוכיח|אישור|ראי(?:ה|ות)\b|אסמכת|קבלה\b|קבלות|ספח|תיעוד|עדות|לתעד"
    r"|[יתנאמ]?שמור|שומר|לדעת ש|לוודא|מוודא"
)
SENDER = words(r"שולח\b|נמע[ןנ]")

# Notice period.
EARLY_NOTICE = words(
    r"הודע(?:ה|ת) ה?מוקדמת|מוקדמת|הודעה מראש|התראה מראש|תקופת ה?הודעה|ימי ה?הודעה"
    r"|תקופת ה?התראה"
)
ENDING = words(
    r"[יתנא]?סיי?ם|סיום|מסיי?מ|מסתיי?מ|[יתנא]?סתיי?ם|[יתנא]?עזוב|עוזב|עזיב|עזב|[יתנא]?תפטר|מתפטר"
    r"|התפטר|[יתנא]?פטר|מפטר|פוטר|מפוטר|פיטור|[יתנא]?פרוש|פורש|פריש|להיפרד|פרידה"
    r"|[יתנא]?פסיק(?:ו)? (?:\w+ )?(?:לעבוד|עבודה|העסק)|מפסיק|הפסק|סוף ה?(?:עבודה|העסקה)"
    r"|להביא (?:\w+ )?לסיום|לקום וללכת|ללכת|התפטרות|ניתוק|לבטל את ה?(?:חוזה|הסכם)"
)
DURATION = words(
    r"כמה (?:זמן|ימים|ימי|יום|שבוע|שבועות|חודש|חודשים|מראש)|תקופ|משך|אורך|מספר ה?ימים|תוך כמה"
    r"|מתי|מועד|ימים|חודשיים|שבועיים"
)
ADVANCE = words(
    r"מראש|לפני|מוקדם|[יתנאמ]?הודיע|מודיע|הודעה|הודעת|התראה|להתריע|לעדכן"
    r"|(?:להמשיך|ימשיך|ממשיך|להישאר|יישאר|נשאר|אישאר)|יום (?:ה)?(?:אחרון|עבודה אחרון)"
)
DAY_COUNT = re.compile(r"(?<!\d)(\d{1,3}) (?:ה)?(?:ימים|יום|ימי)\b")
VALIDITY = words(r"תקפ|תקף|מחייב|נכו[ןנ]|קובע|קובעת|גובר|גוברת|רלוונטי|חל\b|חלה\b|בתוקף|להסתמך")
AMENDMENT = words(r"נספח|תיקו[ןנ]|תוספת לחוזה|סתיר|סותר|גובר|עדיפ|תוקנ|תוקן|שונתה|השתנ|שינ(?:ה|וי)")
HERE = words(r"כאן|פה\b|אצלנו|אצלי|נוכחי|תיק ה?זה|חוזה ה?זה|הסכם ה?זה|שלנו|שלי\b")
CONTRACT_WORD = words(r"חוז(?:ה|י)|הסכמ|הסכם|נספח|סעיפ|סעיף|הורא|טיוט|מסמכ")

# Facets that no case passage answers. Each one blocks the topics it would otherwise resemble.
MONEY = words(
    r"[יתנא]?שלמ|[יתנא]?שלם|משלמ|משלם|תשלו[םמ]|שכר|משכור|כסף|שקל|תמור(?:ה|ת)\b|פיצוי|פדיו[ןנ]|עלות"
    r"|עולה\b|מחיר|מימו[ןנ]|מממ[ןנ]|בונוס|פנסי|הפרש|חשבונ|הוצאות|ריבית|דמי\b|החזר(?:י)? ה?הוצאות"
    r"|זכאי|זכאות|תגמול|עמל(?:ה|ות)|₪"
)
LEAVE = words(
    r"חופש|מחל(?:ה|ת)\b|חול(?:ה|ים)\b|הבראה|מילואים|לידה|הורות|היעדר|נעדר|אבל\b|איחור|לאחר לעבודה"
    r"|משמר(?:ת|ות)|שעות|הפסקת|פגיש|ישיב(?:ה|ות|ת)\b|מהבית|חג(?:ים)?\b"
)
CONDITION = words(
    r"תקופת ה?ניסיו[ןנ]|ניסיון|הריו[ןנ]|ותק\b|שימוע|שנה ראשונה|בשנה הראשונה|כוח עליון|חל[\"']?ת"
)
SANCTION = words(
    r"סנקצי|עונש|קנס|מה (?:קורה|יקרה|קרה) (?:אם|כש|ל)|מה ה?(?:תוצאה|השלכות|השלכה)|השלכ|הפר(?:ה|ת)\b"
    r"|מפר\b|הפר\b|יפר\b|אחראי|אחריות|תביע|לתבוע|נזק|משמעת|משמעתי|אבד|נגנב|דליפ|דלפ|פריצ"
)
EXEMPTION = words(
    r"(?:בלי|ללא) (?:\w+ )?(?:הודע|להודיע|התרא|שום הודע)|[יתנא]?וותר|ויתור|לקצר|קיצור|להאריך|הארכת"
    r"|פטור|מיי?די|לאלתר|במקום|באי?לו (?:מקרים|נסיבות)|סיב(?:ה|ות|ת)\b|נימוק|לנמק|עיל(?:ה|ות|ת)\b"
    r"|מדוע|למה\b|חריג|לא (?:נתן|נתנ|הודיע|מסר)|להתנגד|להתחרט|לחזור בו|לחזור בי"
)
COUNTING = words(
    r"ימי (?:עסקים|עבודה|לוח)|קלנדרי|(?:ממתי|מאיזה תאריך|מתי) (?:\w+ )?(?:מתחיל|נספר|סופר|להתחיל לספור)"
    r"|מתחילה להיספר|נספר"
)
TIMING = words(
    r"כמה (?:זמן|ימים|שעות|שנים|חודשים|שבועות)|תוך|עד מתי|משך|מתי|באי?לו שעות|מועד|תקופ|לכמה זמן"
)
LIFECYCLE = words(
    r"[יתנא]?החזיר|מחזיר|החזרת|להשיב|השבת|השבה|[יתנא]?מחוק|מחיק|מוחק|[יתנא]?השמיד|השמד|לגרוס|גריס"
    r"|בעלות|בעלים|בעל ה?זכויות|קניי?[ןנ]|זכויות|פטנט|הצפנ|מוצפ|סיסמ|גיבוי|לגבות|אבטח|וירוס"
    r"|(?:אחרי|לאחר|עם|בתום|בסיום|כש) ?(?:ש)?ה?(?:סיום|עזיב|עזב|עוזב|פיטור|התפטר|העסק)|בסיום|בתום"
    r"|למי (?:שייכ|שייך)|של מי|לתק[ןנ]|לעדכן|להדפיס"
)
SURVEILLANCE = words(
    r"מעקב|לעקוב|ניטור|מנטר|לנטר|מצלמ|פרטיות|לצותת|האזנ|שפה\b|שפת\b|בעברית|באנגלית"
)
QUANTITY = words(
    r"כמה (?:אנשים|עובדים|חברים|אנשי|פעמים|מורשים|רשומות|פניות)|שמו?\b|שמות|איך קוראים"
)
DEEMED = words(
    r"(?:מתי|ממתי|תוך כמה|כעבור|כמה זמן|כמה ימים)(?=.*(?:נמסר|מסיר|התקבל|הגיע|נחשב|מגיע|להגיב|לענות"
    r"|לקרוא))|להגיב|לענות|תגובה|מענה|סירב|מסרב"
)


@dataclass(frozen=True)
class Topic:
    """Pair the wording that identifies a passage with the questions it can answer."""

    name: str
    covers: re.Pattern[str]
    asks: Callable[[str], bool]
    blocked: tuple[re.Pattern[str], ...]


def has(text: str, *patterns: re.Pattern[str]) -> bool:
    return all(pattern.search(text) for pattern in patterns)


def any_of(text: str, *patterns: re.Pattern[str]) -> bool:
    return any(pattern.search(text) for pattern in patterns)


def defines_materials(q: str) -> bool:
    given = has(q, EMPLOYER_GIVES, FOR_THE_JOB) and any_of(q, MATERIALS, DOCUMENTS)
    return given or has(TRAINING.sub(" ", q), MATERIALS, DEFINE)


def defines_records(q: str) -> bool:
    return has(q, RECORDS) and any_of(q, DEFINE, RECORDED)


def defines_training(q: str) -> bool:
    return has(q, TRAINING, DEFINE)


def handles_materials(q: str) -> bool:
    subject = TRAINING.sub(" ", q)
    if RECORDS.search(subject) and not MATERIALS.search(subject):
        return False
    return any_of(subject, MATERIALS, DOCUMENTS) and any_of(q, STORE, SHARE, OUTSIDER)


def accesses_records(q: str) -> bool:
    if RECORDS.search(q):
        return any_of(q, ACCESS, SHARE, TEAM)
    if any_of(q, MATERIALS, TRAINING):
        return False
    if has(q, ACCESS, DOCUMENTS):
        return True
    # Access to an unrelated place or system is a different question.
    return has(q, ACCESS_NOUN, TEAM) and not OTHER_ACCESS.search(q)


def sends_messages(q: str) -> bool:
    if asks_period(q) and not MEDIUM.search(q):
        return False
    if any_of(q, MATERIALS) and not any_of(q, REGISTERED):
        return False
    channel = has(q, MESSAGE, CHANNEL) or has(q, REGISTERED, SEND)
    proof = has(q, PROOF, SEND) and any_of(q, MESSAGE, MEDIUM, SENDER)
    return channel or proof


def asks_period(q: str) -> bool:
    if other_notice_subject(q):
        return False
    if EARLY_NOTICE.search(q):
        return True
    return has(q, DURATION, ADVANCE, ENDING) or (has(q, DAY_COUNT) and any_of(q, VALIDITY, HERE))


def other_notice_subject(q: str) -> bool:
    """Detect advance notice of something other than the end of employment."""
    subject = re.search(
        r"(?:הודיע\w*|מודיע\w*|הודעה|הודעת|מוקדמת|מראש|התראה)\s+(?:\w+\s+){0,2}?על\s+(.+)", q
    )
    return bool(subject) and not ENDING.search(subject[1])


def asks_amendment(q: str) -> bool:
    return has(q, AMENDMENT, CONTRACT_WORD)


COMMON = (MONEY, SANCTION, SURVEILLANCE)
TOPICS = (
    Topic(
        "materials definition",
        re.compile(r"חומרי עבודה (?:הם|כולל)"),
        defines_materials,
        (*COMMON, LIFECYCLE, TIMING),
    ),
    Topic(
        "records definition",
        re.compile(r"רשומות שירות (?:הן|כולל)"),
        defines_records,
        (*COMMON, LIFECYCLE, TIMING, QUANTITY),
    ),
    Topic(
        "training definition",
        re.compile(r"מסמכי הדרכה (?:הם|כולל)"),
        defines_training,
        (*COMMON, LIFECYCLE, TIMING),
    ),
    Topic(
        "materials handling",
        re.compile(r"ישמור את חומרי העבודה"),
        handles_materials,
        (*COMMON, LIFECYCLE, TIMING, MESSAGE, PERSONAL),
    ),
    Topic(
        "records access",
        re.compile(r"גישה לרשומות"),
        accesses_records,
        (*COMMON, LIFECYCLE, TIMING, QUANTITY, PERSONAL),
    ),
    Topic(
        "message delivery",
        re.compile(r"הודעות בין הצדדים"),
        sends_messages,
        (*COMMON, LEAVE, DEEMED, TIMING),
    ),
    Topic(
        "notice period",
        re.compile(r"תקופת ההודעה המוקדמת"),
        asks_period,
        (*COMMON, LEAVE, EXEMPTION, COUNTING),
    ),
    Topic(
        "amendment",
        re.compile(r"תיקון לסעיף"),
        asks_amendment,
        (*COMMON, LEAVE, TIMING),
    ),
)

INTERROGATIVE = r"(?:מהי|מהו|מהם|מהן|מה|מתי|איך|כיצד|כמה|האם|מי|איפה|היכן|למי|לאן|אילו|איזה|איזו)"
CASE_ID = re.compile(r"(?<![a-z0-9])[a-z]-\d{3}(?!\d)")


def questions(text: str) -> list[tuple[str, str]]:
    """Return each question with the statements before it, which may name its subject."""
    parts = re.split(rf"(?<=[.!?;])\s+|,?\s+ו(?={INTERROGATIVE}\b)", text)
    parts = [part.strip() for part in parts if part.strip()]
    if not parts:
        return []
    asked = [n for n, part in enumerate(parts) if re.search(rf"\?|(?<!\w){INTERROGATIVE}\b", part)]
    return [(parts[n], " ".join(parts[: n + 1])) for n in asked or [len(parts) - 1]]


def in_scope(text: str, case_id: str) -> str:
    """Drop remarks about another case. Return nothing if only another case is asked about."""

    def foreign(part: str) -> bool:
        cases = set(CASE_ID.findall(part))
        return bool(cases) and case_id not in cases

    parts = [p for p in re.split(r"(?<=[.,;!?])\s+", text) if p.strip()]
    kept = " ".join(p for p in parts if not foreign(p))
    if len(kept) < len(text) and re.search(rf"(?<!\w)ו?{INTERROGATIVE}\b|\?", kept):
        # A short follow-up such as "and here?" needs the subject named in the remark.
        return kept if not HERE.search(kept) or matching(kept) else CASE_ID.sub(" ", text)
    if not foreign(text):
        return text
    return CASE_ID.sub(" ", text) if HERE.search(text) else ""


def matching(text: str) -> list[Topic]:
    """Return the topics asked about, in the order the questions name them."""
    found = []
    for question, context in questions(text):
        if CONDITION.search(context):
            continue
        for topic in TOPICS:
            if topic not in found and not any_of(question, *topic.blocked) and topic.asks(question):
                found.append(topic)
        if not found:
            found = [
                topic
                for topic in TOPICS
                if topic.asks(context) and not any_of(question, *topic.blocked)
            ]
    return found


def supported(chunks: list[Chunk], question: str) -> list[list[Chunk]]:
    """Group the passages that cover each requested topic."""
    if not chunks:
        return []
    scoped = in_scope(normalize(question), chunks[0].case_id.casefold())
    if not scoped:
        return []
    groups = [[c for c in chunks if t.covers.search(normalize(c.text))] for t in matching(scoped)]
    return [group for group in groups if group]


def retrieve_case(
    index: CaseIndex, collection: str, question: str
) -> tuple[list[Hit], list[Selection], list[tuple[Hit, str]]]:
    """Search one case, keep three passages, apply the topic gate, then add related versions."""
    hits = search(index, collection, question, k=TOP_K)
    groups = supported([hit.chunk for hit in hits], question)
    accepted = {chunk for group in groups for chunk in group}
    selected, excluded = apply_gate(index, collection, hits, lambda hit: hit.chunk in accepted)
    return hits, selected, excluded
