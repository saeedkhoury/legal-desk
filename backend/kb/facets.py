"""Match the requested fact to the specific obligations in a synthetic clause."""

from . import intent_search as intent
from .intent_search import any_of, words

# Timing of notice is covered, but the contracts do not prescribe procedures
# for operational failures or the contents of messages and service records.
PROCESS = intent.words(
    r"נסיונו?ת|ניסיונו?ת|תזכורת|לצרף|צירוף|נספחים|פורמט|תבנית|שדות|שדה|הזנ[הת]|תוכן|הקלד|רישום חובה"
    r"|פרטים (?:חייב|צריך|יש |נדרש|מופיע|אמור)|נוסח (?:מדויק|מחייב) של ה?הודעה"
    r"|חסימ|לחסום|לתקן|לעדכן את ה?כתובת|עדכון (?:פרטי|כתוב)|הכשר[הת]|תעודת|מבחן"
    r"|הדפס|להדפיס|העתקה|לייצא|להוריד|לערוך|לשנות את (?:פרטי|ה?רשומ)"
    r"|פוקע|פקיע|לתקופה של|הארכת תוקף|תוקפו של|תוקף ה?אישור|תוקף ה?הרשא"
    r"|ממלא|מוסמך לחתום|בעל תפקיד|ייפוי כוח|לחתום|חתימת|חתימה דיגיטלית"
)
FAILURE = intent.words(
    r"אבד|נאבד"
    r"|לא (?:קיבל\w*|התקבל\w*) (?:את )?ה?(?:אישור (?:מסירה|משלוח)|מכתב|דואר|הודעה)|אובדן"
    r"|נמחק|שחזור|לשחזר|לשמור גיבוי|נפרצ|נגנב|נחשפ"
    r"|חזר ל|חוזר ל|לא (?:הגיע|נמסר|אסף|ענה|הגיב|נקרא)"
    r"|אי (?:מסירה|קבלה|איסוף)|תקל|תקינ|מושבת|נפל[הו]? ה?מערכת|כשל|איחור"
)
DURING = intent.words(
    r"(?:במהלך|במשך|לאורך|בתוך|בתקופת) (?:תקופת )?ה?(?:הודעה|התראה) ה?מוקדמת"
    r"|בתקופה (?:זו|הזו|הזאת)|בזמן ה?הודעה|חפיפה|בפועל|לעבוד (?:אצל|במקום)"
)

PERMISSION = words(r"אישור|הסכמ|רשות|הרשאה|היתר|להרשות|הסמכ|תנאי|רשאי|מוסמך|הגבל|גישה|מורש")
CLASSIFY = words(
    r"סוגי|פריטים|מסוג|איזה סוג|אילו|איל[וה] חומרים|מה נכלל|מתייחס|כוללת|נמנים|נמנות|נמנה|נמנית|מוכר|עונה להגדר|סיווג|מסווג|לסווג|קטגור|מגדיר|למה הכוונה|משתיי|מכסה|חלק מ|לעבודתו|מושג|היקף המונח"
)
DIRECTION = words(r"למי|ממי|מי |אילו|מי\b|היכן|איזה|לאיזו|מותר|אפשר|מספיק|רק |רשא|להסתפק")
HANDLING = words(
    r"העביר|העברה|להעביר|מיקום|אחס|אכס|שמיר|שמירת|אכסון|הפצ|מסיר[הת]|להוציא|להעמיד|הוצא|לשתף|שיתו|מסירה ל|שיגור|לשגר"
)
DELIVERY = words(
    r"ערוץ|אמצעי מסירה|התכתב|אסמכת|ראיה|אישור מסירה|אישור משלוח|לשגר|שיגור|פנייה רשמית|פניה רשמית|מכתב|מען|כתובת|יעד|משלוח|שולח|נמע[ןנ]|מסירת הודע"
)
TERM = words(
    r"פרק זמן|פרק הזמן|פער|מרווח|מספיק|שבוע|חודש|מינימום|זמן (?:צריך|על)|מה (?:חל|קובע)|תקופה|זמן מראש|הוראה|כמה|התראה|תקף|עדכני|איזה נוסח|מה נקבע|קודם|בתוקף|הכלל|מה אומר|לפי מה|כמה זמן"
)
EXTRA = words(
    r"תגמול|איסור תחרות|נוהל (?:אישור|בקשה)|סודיות|להכשיר|הדרכה (?:צריך|נדרש)|משמעתי"
    r"|ניכוי|ינוכ|הליכי|אי עמידה|מימון|תגובה|מענה|תקן|הצפ|זכות|זכוי|מקצר|הגעה|קיצור"
    r"|להקדים|פיטורים ללא|בלי הודעה|ללא הודעה|הארכה|חובה לדווח|תקפה|תקפות|עונש|סנקציה"
    r"|גודל|לגבות|משקל|מגבלת|נפח|חלופ[הת]|מה עושים אם|תוקף של ה?אישור|השלכות"
    r"|שינוי כתובת|חתימה|הוראות אבטח|אמצעי אבטחה|הפרת|פיצוי|לחדש|להגיש בקש|הגשת בקש"
    r"|מה קורה אם|עיכוב|מתחיל[הי]? להיספר|שבתות|סופי שבוע|חגים|יומן|שעות|מחיקה"
)
PROOF_DUTY = words(r"אחראי(?:ת|ות)? (?:על )?(?:לשמור|לשמירת|שמירת|לשמר|להחזיק|לשלוח)")
ADVANCE_PERIOD = words(r"מראש|לפני|התראה|מוקדמת")
WHEN = words(r"מתי|עד מתי|לכמה זמן|כמה זמן|ימים|שעות|מועד|תאריך|שבועות|משך|תוך כמה|תוקף")


def supports(question: str, passage: str) -> bool:
    q = intent.normalize(question)
    p = intent.normalize(passage)
    if any_of(
        q, PROCESS, FAILURE, DURING, EXTRA, intent.SURVEILLANCE, intent.COUNTING, intent.CONDITION
    ):
        return False
    if "הודעה המוקדמת" in p:
        if any_of(q, intent.REGISTERED, intent.RECORDS, intent.MATERIALS, intent.TEAM):
            return False
        if any_of(
            q.replace("הפסקת העבודה", "סיום העבודה").replace("הפסקת עבודה", "סיום עבודה"),
            intent.LEAVE,
            intent.EXEMPTION,
            intent.MONEY,
            intent.SANCTION,
        ):
            return False
        return (
            any_of(q, intent.EARLY_NOTICE, intent.ENDING, intent.AMENDMENT)
            and any_of(
                q, TERM, intent.DURATION, intent.VALIDITY, intent.DAY_COUNT, intent.AMENDMENT
            )
        ) or (
            intent.has(q, intent.ADVANCE, intent.DURATION, ADVANCE_PERIOD)
            and not intent.other_notice_subject(q)
        )
    if any_of(q, WHEN, intent.LEAVE, intent.DEEMED):
        return False
    if intent.SANCTION.search(q) and not PROOF_DUTY.search(q):
        return False
    if "הודעות בין הצדדים" in p:
        if intent.EARLY_NOTICE.search(q) and not intent.MEDIUM.search(q):
            return False
        return (
            any_of(q, intent.MESSAGE, DELIVERY, intent.REGISTERED)
            and any_of(q, intent.CHANNEL, intent.SEND, intent.PROOF, DELIVERY, DIRECTION)
        ) or intent.sends_messages(q)
    if "גישה לרשומות" in p:
        return any_of(q, intent.RECORDS, intent.TEAM) and any_of(
            q, intent.ACCESS, PERMISSION, intent.SHARE
        )
    if "ישמור את חומרי" in p:
        return any_of(q, intent.MATERIALS, intent.DOCUMENTS, intent.OUTSIDER) and any_of(
            q, PERMISSION, HANDLING, intent.STORE, intent.SHARE, intent.OUTSIDER
        )
    if "חומרי עבודה הם" in p:
        return any_of(q, intent.MATERIALS, intent.DOCUMENTS, intent.FOR_THE_JOB) and any_of(
            q, intent.DEFINE, CLASSIFY, intent.EMPLOYER_GIVES, intent.FOR_THE_JOB
        )
    if "רשומות שירות הן" in p:
        return any_of(
            q, intent.RECORDS, intent.RECORDED, words(r"מערכת השירות|פניה\b|דוח\b")
        ) and any_of(q, intent.DEFINE, CLASSIFY, intent.RECORDED)
    return "מסמכי הדרכה" in p and intent.defines_training(q)
