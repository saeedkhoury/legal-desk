"""Case-scoped checks with intentionally misleading relevance scores."""

from unittest.mock import Mock

import pytest

from backend.kb.verified import retrieve_verified
from evals.fixture_app import FixtureEncoder
from tools import retrieval_eval as ev


@pytest.fixture
def index():
    return ev.build(FixtureEncoder(), False)


def rank(index, case, query, clause):
    def scores(q, texts):
        return [8 if clause in t else 3 for t in texts[:-1]] + [-9]

    return retrieve_verified(index, "case:" + case, query, Mock(scores=scores))


@pytest.mark.parametrize(
    ("case", "topic", "query"),
    [
        ("A-101", "חומרי העבודה", "מי משלם עבור גיבוי חומרי העבודה?"),
        ("A-101", "חומרי העבודה", "תוך כמה ימים ניתן האישור לשתף קובץ עם גורם חיצוני?"),
        ("A-101", "אישור מסירה", "באיזו שפה יש למסור את ההודעה?"),
        ("A-101", "הודעה מוקדמת", "אילו מטלות נוספות מוטלות על העובד בתקופת ההודעה המוקדמת?"),
        ("B-202", "רשומות השירות", "מי אחראי לבטל הסמכת גישה לרשומות השירות?"),
        ("B-202", "רשומות השירות", "מי נדרש לחתום על דוחות טיפול?"),
        ("B-202", "דואר רשום", "מה זמן ההגעה של הודעה בדואר רשום?"),
        ("B-202", "הודעה מוקדמת", "איך מקצרים את תקופת ההודעה המוקדמת?"),
        ("B-202", "הודעה מוקדמת", "מהי תקופת ההודעה המוקדמת בתיק A-101?"),
    ],
)
def test_reject_missing_detail(index, case, topic, query):
    hits, selected, excluded = rank(index, case, query, topic)
    assert len(hits) == len(excluded) == 3
    assert not selected


@pytest.mark.parametrize(
    ("case", "topic", "query"),
    [
        ("A-101", "חומרי עבודה", "האם מסמך שהמעסיק סיפק לי לתפקידי נחשב חומר עבודה?"),
        ("A-101", "בתיקייה", "היכן לשמור את חומרי העבודה שלי?"),
        ("A-101", "אישור מסירה", "איך מוכיחים מסירת הודעה במערכת הארגונית?"),
        ("A-101", "45", "כמה ימי הודעה מוקדמת נדרשים לפי התיקון?"),
        ("B-202", "רשומות שירות", "האם דוח טיפול שנרשם במערכת נחשב רשומת שירות?"),
        ("B-202", "מנהל הצוות", "מי רשאי לעיין ברשומות השירות?"),
        ("B-202", "דואר רשום", "מי מחויב לשמור את אישור המשלוח?"),
        ("B-202", "90", "מהו משך ההודעה המוקדמת?"),
    ],
)
def test_support_and_isolation(index, case, topic, query):
    _, selected, _ = rank(index, case, query, topic)
    assert any(topic in s.chunk.text for s in selected)
    assert all(s.chunk.case_id == case for s in selected)


def test_no_evidence_means_no_generation(monkeypatch):
    from backend import main

    monkeypatch.setenv("LEGAL_DESK_BGE", "verified")
    monkeypatch.delenv("LEGAL_DESK_EXPERIMENTAL_RETRIEVAL", raising=False)
    monkeypatch.setattr(main, "verified_folder", lambda: None)
    scorer = Mock(scores=lambda q, texts: [7] * (len(texts) - 1) + [-8])
    monkeypatch.setattr(main, "BGEReranker", lambda _: scorer)
    generate = Mock(side_effect=AssertionError("Unexpected generation"))
    monkeypatch.setattr("backend.rag.answer.generate", generate)
    service = main.Service(FixtureEncoder())
    part = service.documents("case:B-202", "מי משלם את הוצאות הדואר הרשום?", "LIVE")
    assert part.documents.status == "NOT_FOUND"
    assert not part.documents.citations and not part.evidence.chunks_sent
    generate.assert_not_called()


def test_notice_expands_after_gate(index):
    _, selected, _ = rank(index, "A-101", "מהי תקופת ההודעה המוקדמת?", "60")
    assert {s.chunk.doc_type for s in selected} == {"addendum", "draft", "contract"}
    assert all(s.chunk.case_id == "A-101" for s in selected)


def test_weak_evidence_is_rejected(index):
    scorer = Mock(scores=lambda q, texts: [-7.0] * len(texts))
    _, selected, _ = retrieve_verified(index, "case:B-202", "מהי תקופת ההודעה המוקדמת?", scorer)
    assert not selected


@pytest.mark.parametrize(
    ("case", "topic", "query"),
    [
        ("A-101", "אישור", "האם אישור בכתב למסירת חומרים לספק פוקע מעצמו?"),
        ("A-101", "חומרי עבודה", "מי בעל זכויות היוצרים בחומרי העבודה?"),
        ("A-101", "הודעות", "האם צריך לצרף מסמכים להודעה שנשלחת במערכת?"),
        ("A-101", "הודעות", "מה עושים כשלא התקבל אישור מסירה?"),
        ("A-101", "תיקון", "באיזה תאריך נחתם התיקון להודעה המוקדמת?"),
        ("A-101", "45", "האם ניתן לעבוד במשרה אחרת במהלך ההודעה המוקדמת?"),
        ("B-202", "מנהל הצוות", "מה התוקף של ההסמכה שמעניק מנהל הצוות?"),
        ("B-202", "מנהל הצוות", "מי ממלא את מקומו של מנהל הצוות באישור גישה?"),
        ("B-202", "רשומות", "האם מותר להדפיס את רשומות השירות?"),
        ("B-202", "רשומות", "אילו פרטים נדרשים בעת הזנת פנייה?"),
        ("B-202", "דואר", "כמה ניסיונות מסירה צריך לבצע בדואר רשום?"),
        ("B-202", "דואר", "האם יש לפנות לשליח אם הנמען לא קיבל את הדואר הרשום?"),
        ("B-202", "90", "האם ניתן לצאת לחופשה בתקופת ההודעה?"),
    ],
)
def test_unsupported_related_topic(index, case, topic, query):
    _, selected, _ = rank(index, case, query, topic)
    assert not selected


@pytest.mark.parametrize(
    "question",
    [
        "כמה ימים יש לשמור את אישור מסירת ההודעה?",
        "מתי יש לשלוח הודעה?",
        "תוך כמה ימים צריך לדווח על הודעה?",
        "כמה ימים נדרשים למסירת הודעה?",
        "תוך כמה ימים יש לענות להודעה שנשלחה למעסיק?",
        "מתי נחשבת הודעה כאילו התקבלה?",
        "האם צריך לדווח למעסיק על מחלה מראש וכמה ימים לפני כן?",
        "איזה מועד נקבע למסירת הודעה על החלפת כתובת?",
    ],
)
def test_unrelated_deadline_is_not_a_notice_period(index, question):
    _, selected, _ = rank(index, "A-101", question, "45")
    assert not selected
