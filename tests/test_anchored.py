"""Check the post-filter independently from model accuracy."""

import pytest

from backend.kb import anchored as a
from tools import retrieval_eval as ev


@pytest.mark.parametrize(
    "topic,question",
    [
        ("PERIOD", "אילו נימוקים חייבים להופיע בהודעה המוקדמת?"),
        ("DELIVERY", "האם כדאי לרכוש מכשיר טלפון?"),
        ("ACCESS", "מתי מתחדשת ההסמכה של צוות השירות?"),
        ("DEFINITION", "מה מדיניות הגיבוי של רשומות השירות?"),
    ],
)
def test_unrelated_fact(topic, question):
    assert not a.matches(a.i.normalize(question), "case:B-202", topic)


def test_coverage_of_calibration_intents():
    for row in ev.load_calibration():
        if row["kind"] in ("positive", "conflict"):
            c = row["collection"]
            (topic,) = (k for k, v in a.CATALOG[c].items() if row["governing"] in v.chunks)
            assert a.matches(a.i.normalize(row["document_query"]), c, topic)
