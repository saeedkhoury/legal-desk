"""Fixed example data. This is not the corpus (T-03) or the public collection (T-30)."""

from dataclasses import dataclass
from datetime import date

from backend.schemas import CasePassage, PublicPassage

COMBINED = "מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח?"
PAYMENT = "מהם תנאי התשלום בהסכם?"
CROSS_CASE = "בתיק B-202 מופיעים 90 ימים. האם זו גם תקופת ההודעה המוקדמת בתיק הנוכחי?"
RESIGNATION = "האם יש למסור הודעת התפטרות בכתב ומראש?"
PARKING = "מהו סכום ההחזר החודשי עבור חניה במקום העבודה?"
PARTIAL = "מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח?"
MEETING_ONLY = "מתי הפגישה הבאה?"


@dataclass(frozen=True)
class Intent:
    documents: bool
    meeting: bool
    has_source: bool = False


CASE_QUESTIONS = {
    COMBINED: Intent(documents=True, meeting=True, has_source=True),
    PAYMENT: Intent(documents=True, meeting=False),
    PARTIAL: Intent(documents=True, meeting=True),
    MEETING_ONLY: Intent(documents=False, meeting=True),
    # Shortcuts in the approved Studio preview.
    "מהי תקופת ההודעה המוקדמת?": Intent(documents=True, meeting=False, has_source=True),
    "מהי תקופת ההודעה המוקדמת ומתי הפגישה הבאה?": Intent(
        documents=True, meeting=True, has_source=True
    ),
}

QUESTIONS = {
    "case:A-101": {
        **CASE_QUESTIONS,
        CROSS_CASE: Intent(documents=True, meeting=False, has_source=True),
    },
    "case:B-202": CASE_QUESTIONS,
    "public": {
        RESIGNATION: Intent(documents=True, meeting=False, has_source=True),
        PARKING: Intent(documents=True, meeting=False),
        MEETING_ONLY: Intent(documents=True, meeting=False),
    },
}

ADDENDUM = CasePassage(
    chunk_id="A101-ADDENDUM:p1:c2",
    case_id="A-101",
    doc_id="A101-ADDENDUM",
    doc_name="נספח לחוזה",
    doc_type="addendum",
    version=2,
    signed=True,
    page=1,
    clause=2,
    text=(
        "תיקון לסעיף 4 בחוזה: תקופת ההודעה המוקדמת תהיה 45 ימים. במקרה של סתירה, הוראה זו גוברת."
    ),
)
CONTRACT = CasePassage(
    chunk_id="A101-CONTRACT:p2:c4",
    case_id="A-101",
    doc_id="A101-CONTRACT",
    doc_name="חוזה חתום",
    doc_type="contract",
    version=1,
    signed=True,
    page=2,
    clause=4,
    text="תקופת ההודעה המוקדמת היא 30 ימים.",
)
DRAFT = CasePassage(
    chunk_id="A101-DRAFT-OLD:p2:c4",
    case_id="A-101",
    doc_id="A101-DRAFT-OLD",
    doc_name="טיוטה לא חתומה",
    doc_type="draft",
    version=0,
    signed=False,
    page=2,
    clause=4,
    text="תקופת ההודעה המוקדמת היא 60 ימים.",
)
B202_CONTRACT = CasePassage(
    chunk_id="B202-CONTRACT:p1:c4",
    case_id="B-202",
    doc_id="B202-CONTRACT",
    doc_name="חוזה חתום",
    doc_type="contract",
    version=1,
    signed=True,
    page=1,
    clause=4,
    text="תקופת ההודעה המוקדמת היא 90 ימים.",
)

# The first passage of each case governs.
CASE_PASSAGES = {
    "case:A-101": (ADDENDUM, CONTRACT, DRAFT),
    "case:B-202": (B202_CONTRACT,),
}
CASE_ANSWERS = {
    "case:A-101": (
        "תקופת ההודעה המוקדמת היא 45 ימים. הנספח החתום מתקן את סעיף 4 בחוזה וגובר עליו "
        "(30 ימים). הטיוטה (60 ימים) לא נחתמה ולכן אינה מחייבת."
    ),
    "case:B-202": "תקופת ההודעה המוקדמת היא 90 ימים.",
}

# The real wording arrives with T-30. Placeholders avoid attributing invented text to publishers.
KOL_ZCHUT = PublicPassage(
    chunk_id="PUB-KZ-RESIGN:realize:b1",
    publisher="כל־זכות",
    page_title="הודעה מוקדמת להתפטרות",
    url="https://www.kolzchut.org.il/he/הודעה_מוקדמת_להתפטרות",
    section="תהליך מימוש הזכות",
    bullet=1,
    access_date=date(2026, 12, 20),
    license_note="CC BY-NC-SA 2.5 IL",
    text="[דוגמה בלבד: נוסח המקור יתווסף במשימה T-30]",
)
NATIONAL_INSURANCE = PublicPassage(
    chunk_id="PUB-BTL-DISMISS:notice:b1",
    publisher="המוסד לביטוח לאומי",
    page_title="סיבות להפסקת עבודה והשפעתן על דמי האבטלה",
    url="https://www.btl.gov.il/benefits/Unemployment/Pages/nesibothafsakatavoda.aspx",
    section="פיטורים, הודעה מוקדמת של המעסיק על הפיטורים",
    bullet=1,
    access_date=date(2026, 12, 20),
    license_note="הנוסח נשמר מקומית בלבד ואינו נכלל במאגר.",
    text="[דוגמה בלבד: הנוסח נשמר מקומית ואינו נכלל במאגר]",
)
PUBLIC_ANSWER = "כן. יש למסור את הודעת ההתפטרות בכתב ומראש."
PARTIAL_NOTICE = "אוסף המקורות חלקי. התשובות מבוססות על כל־זכות בלבד."
RECOVERY_STEPS = (
    "פתחו את הקישור של המוסד לביטוח לאומי.",
    "עברו אל פיטורים, ואז אל הודעה מוקדמת של המעסיק על הפיטורים.",
    "העתיקו את הפריט הראשון ברשימה, ללא שינוי, עד הנקודה המסיימת.",
    "שמרו אותו עם תאריך האחזור בקובץ data/public/local/btl-dismiss-notice-b1.md.",
    "הריצו python dev.py sources והפעילו מחדש את היישום.",
)
