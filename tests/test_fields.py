"""Field availability is independent of a high similarity score."""

import pytest

from backend.kb.fields import CATALOG, fields
from backend.kb.intent_search import normalize
from tools import retrieval_eval as ev


@pytest.mark.parametrize(
    "text",
    [
        "באיזה רגע נחשבת הודעה כמסורה?",
        "האם החברה מספקת מכשירי טלפון?",
        "אילו נימוקים נדרשים עם הודעת התפטרות?",
        "לכמה שנים נשמר אישור מסירה?",
        "יש תשלום במקום ימי הודעה מוקדמת?",
    ],
)
def test_missing_field(text):
    for c in CATALOG:
        assert not fields(normalize(text), c[5:])


def test_calibration_field_availability():
    for row in ev.load_calibration():
        c = row["collection"]
        allowed = fields(normalize(row["document_query"]), c[5:])
        if row["kind"] in ("positive", "conflict"):
            assert any(row["governing"] in t.chunks for k, t in CATALOG[c].items() if k in allowed)
        elif row["kind"] in ("negative", "partial"):
            assert not allowed
