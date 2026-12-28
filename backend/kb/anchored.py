"""Require an independent query anchor for the kind of fact being returned."""

from . import facets
from . import intent_search as i
from .search import apply_gate
from .semantic import CATALOG, retrieve_semantic

# A channel alone does not establish that the parties are sending a notice.
COMMUNICATION = i.words(
    r"דואר|מסירה|משלוח|לשלוח|נשלח|שולח|נמען|שיגור|מוסר|למסור|נמסר|מען\b|כתוב[תו]"
)
TIME = i.words(
    r"פרק זמן|פרק הזמן|שבוע|חודש|ימי\b|יום\b|זמן מראש|מינימום|כמה מראש|כמה זמן|מרווח|מראש"
)
# Distinguish the contents of a notice from its channel or advance period.
CONTENT = i.words(
    r"נימוק|מניע|סיב[הת]|לנמק|להסביר|נוסח ה?מכתב|לפרט|תוכ[נן] ה?הודע|פרטים (?:יש|צריך|חייב)|שדות|לציין את ה?סיב"
    r"|לצרף|נספחים|חתימה|לחתום|פורמט|תבנית|פרטי ה?הודע|תאריך ה?תחל|ממתי|מתחיל|נכנס לתוקף"
)
ADMIN = i.words(
    r"חידוש|לחדש|מתחדש|סיום תוקף|תוקף ה?אישור|פקיע|פג תוק|הרשאה זמנית|זמני[תים]"
    r"|צורת ה?הסמכ|אופן ה?הסמכ|ביטול|לבטל|לעדכן (?:את )?ה?כתוב|עדכון כתוב|החלפת|שינ(?:וי|יתי) כתוב"
    r"|להחזיר|לגנוז|לגרוס|גיבוי|עותק|להעתיק|להדפיס|הדפס|סריק|אבטח|סיסמ"
    r"|חויב|חיוב|תעריף|באיזו תדירות|לשלם|משלם|תשלום|תוספת שכר|הטב[הת]|מגיע לי"
)


def matches(text: str, case: str, topic: str) -> bool:
    if ADMIN.search(text):
        return False
    if topic in {"PERIOD", "DELIVERY"} and CONTENT.search(text):
        return False
    if topic == "PERIOD":
        return i.any_of(text, TIME, i.DURATION, i.DAY_COUNT, i.AMENDMENT, i.VALIDITY) or bool(
            i.EARLY_NOTICE.search(text) and i.any_of(text, facets.TERM, i.DEFINE)
        )
    if topic == "DELIVERY":
        return i.any_of(text, COMMUNICATION, i.SEND, i.PROOF, i.REGISTERED) or bool(
            i.MESSAGE.search(text) and not i.EARLY_NOTICE.search(text)
        )
    if topic == "DRAFT":
        return bool(i.TRAINING.search(text))
    if case == "case:A-101":
        return i.any_of(text, i.MATERIALS, i.DOCUMENTS, i.OUTSIDER, i.STORE, i.SHARE, i.FOR_THE_JOB)
    return i.any_of(text, i.RECORDS, i.TEAM, i.ACCESS, i.RECORDED, i.words(r"שירות|דוח"))


def check(index, collection, question, result):
    hits, selected, _ = result
    if not selected:
        return result
    text = i.in_scope(i.normalize(question), hits[0].chunk.case_id.casefold())
    seeds = {s.chunk.chunk_id for s in selected if s.origin == "search"}
    topic = next(k for k, v in CATALOG[collection].items() if seeds.intersection(v.chunks))
    if matches(text, collection, topic):
        return result
    return hits, *apply_gate(index, collection, hits, lambda _: False)


def retrieve_anchored(index, collection, question, model):
    return check(index, collection, question, retrieve_semantic(index, collection, question, model))
