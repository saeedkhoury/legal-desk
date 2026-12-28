"""Exercise the opt-in check without test-set prompts, model downloads or API keys."""

from unittest.mock import Mock

import pytest

from backend import main
from backend.kb.guarded import retrieve_guarded
from evals.fixture_app import FixtureEncoder
from tools.retrieval_eval import build


@pytest.fixture
def index():
    return build(FixtureEncoder(), False)


def confident(query, texts):
    return [6.0] * (len(texts) - 1) + [-6.0]


@pytest.mark.parametrize(
    ("case", "question"),
    [
        ("A-101", "האם קיימת חובה לגיבוי החומרים?"),
        ("A-101", "איזה מנגנון הצפנה נדרש עבור תרשימים?"),
        ("B-202", "כמה עולה משלוח מכתב רשום?"),
        ("B-202", "האם יש נוהל למחיקת רשומות השירות?"),
        ("B-202", "מתי מסתיימת ההרשאה לעיין ברשומות השירות?"),
        ("A-101", "מה אורך ההודעה המוקדמת בתיק B-202?"),
    ],
)
def test_high_similarity_is_insufficient(index, case, question):
    hits, selected, excluded = retrieve_guarded(
        index, "case:" + case, question, Mock(scores=confident)
    )
    assert not selected
    assert len(hits) == len(excluded) == 3
    assert all(h.chunk.case_id == case for h in hits)


@pytest.mark.parametrize(
    ("case", "question"),
    [
        ("A-101", "מה נכלל בחומרי העבודה בחוזה הזה?"),
        ("B-202", "מי מוסמך לתת אישור לגישה לרשומות השירות?"),
        ("A-101", "כמה ימי הודעה מוקדמת קובע הנספח?"),
        ("B-202", "כיצד שולחים הודעות על פי ההסכם?"),
    ],
)
def test_supported_subjects_survive(index, case, question):
    _, selected, _ = retrieve_guarded(index, "case:" + case, question, Mock(scores=confident))
    assert selected and all(s.chunk.case_id == case for s in selected)


def test_guarded_service_no_model_for_rejection(monkeypatch):
    monkeypatch.setenv("LEGAL_DESK_BGE", "guarded")
    monkeypatch.delenv("LEGAL_DESK_EXPERIMENTAL_RETRIEVAL", raising=False)
    monkeypatch.setattr(main, "verified_folder", lambda: None)
    monkeypatch.setattr(main, "BGEReranker", lambda _: Mock(scores=confident))
    service = main.Service(FixtureEncoder())
    generate = Mock(side_effect=AssertionError("unexpected model call"))
    monkeypatch.setattr("backend.rag.answer.generate", generate)
    result = service.documents("case:B-202", "האם ניתן למחוק רשומות שירות?", "LIVE")
    assert result.documents.status == "NOT_FOUND"
    assert not result.documents.citations
    assert not result.evidence.chunks_sent
    generate.assert_not_called()


def test_balanced_evidence_can_recover_specific_request(index):
    def close_scores(query, passages):
        return [4 if "90" in text else -5 for text in passages[:-1]] + [4.1]

    hits, selected, _ = retrieve_guarded(
        index, "case:B-202", "מה תקופת ההודעה המוקדמת?", Mock(scores=close_scores)
    )
    assert [s.chunk for s in selected] == [hits[0].chunk]
    assert "90" in selected[0].chunk.text


def test_unknown_request_with_weak_scores_stays_rejected(index):
    def weak(query, passages):
        return [-6] * len(passages)

    _, selected, _ = retrieve_guarded(
        index, "case:B-202", "מה תקופת ההודעה המוקדמת?", Mock(scores=weak)
    )
    assert not selected


@pytest.mark.parametrize(
    ("question", "case", "reject"),
    [
        ("מי מחליף את מנהל הצוות בזמן חופשה?", "B-202", True),
        ("האם קובץ שכר מוגדר כחומרי העבודה?", "A-101", False),
        ("מהו השכר? ואיך שולחים הודעות?", "B-202", False),
        ("מה גובה השכר? וכמה חופשה יש?", "A-101", True),
        ("מהם מסמכי הדרכה?", "B-202", True),
        ("מהם מסמכי הדרכה?", "A-101", False),
        ("מה מוגדר כרשומות שירות?", "A-101", True),
        ("מה מוגדר כרשומות שירות?", "B-202", False),
    ],
)
def test_requested_detail_and_case(question, case, reject):
    from backend.kb.unsupported import unsupported

    assert unsupported(question, case) is reject
