"""T-42 with the real corpus, expansion and resolver. Hits, calls and meetings are doubles."""

import subprocess
import sys
from datetime import UTC, date, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

from backend import schemas as api
from backend.kb.ingestion import ingest
from backend.kb.resolver import ResolutionError
from backend.kb.search import Hit, Selection, apply_gate
from backend.rag.evidence_only import Attempt, answer_case, answer_public, omit_documents
from backend.rag.generation import configured_mode, record

A, B = "case:A-101", "case:B-202"
QUERY = "מהי תקופת ההודעה המוקדמת?"
PAYMENT = "מהם תנאי התשלום בהסכם?"
ALL = tuple(ingest(Path("data/mock/cases")))
BY_ID = {c.chunk_id: c for c in ALL}
ADD = BY_ID["A101-ADDENDUM:p1:c2"]
BASE = BY_ID["A101-CONTRACT:p2:c4"]
DRAFT = BY_ID["A101-DRAFT-OLD:p2:c4"]
ONLY = BY_ID["A101-DRAFT-OLD:p2:c5"]
B_NOTICE = BY_ID["B202-CONTRACT:p1:c4"]
READ = {
    "source": "mcp:get_next_meeting",
    "read_id": "double-1",
    "read_at": datetime(2026, 12, 27, 9, 0, tzinfo=UTC),
}
MEETINGS = [
    api.ScheduledMeeting(
        status="SCHEDULED",
        starts_at=datetime(2030, 5, 12, 7, 0, tzinfo=UTC),
        display="12.05.2030 10:00",
        timezone="Asia/Jerusalem",
        **READ,
    ),
    api.NoMeeting(status="NO_MEETING", **READ),
    api.UnavailableMeeting(
        status="UNAVAILABLE", source=READ["source"], message="שירות", retryable=True
    ),
]


def case(collection, passing, failing=(), *, chunks=ALL, mode="EVIDENCE_ONLY", **options):
    """Run the real gate over hand-scored hits, in the given order."""
    inventory = [c for c in chunks if c.collection == collection]
    hits = [Hit(c, 0.9, 0.1, 1 - i / 10) for i, c in enumerate(passing)]
    hits += [Hit(c, 0.1, 0.0, 0.2 - i / 100) for i, c in enumerate(failing)]
    index = SimpleNamespace(rows=lambda _: [(c, None) for c in inventory])
    selected, _ = apply_gate(index, collection, hits, lambda h: h.fused > 0.5)
    options.setdefault("document_query", QUERY)
    return answer_case(collection, hits, selected, inventory, mode=mode, **options)


def response(part, *, collection=A, mode="EVIDENCE_ONLY", meeting=None):
    return api.AskResponse(
        is_stub=False,
        request_id="test",
        mode=mode,
        collection=collection,
        generation=part.generation,
        documents=part.documents,
        meeting=meeting,
        evidence=part.evidence,
    )


def ids(entries):
    return [e.chunk_id for e in entries]


def reasons(part):
    return {e.chunk_id: e.reason for e in part.evidence.chunks_excluded}


def attempt(outcome, chunks=(ADD, BASE), match=True):
    sent = tuple(
        api.SentCasePassage(
            **{f: getattr(c, f) for f in api.CasePassage.model_fields},
            origin="search",
            score=0.9,
        )
        for c in chunks
    )
    return Attempt(outcome, "test-model", sent, "sha256:test", match)


# Case digest


@pytest.mark.parametrize("seed", [DRAFT, BASE, ADD])
def test_notice_digest_from_each_seed(seed):
    part = case(A, [seed])
    docs = part.documents
    assert docs.status == "FOUND_CONFLICT_RESOLVED"
    assert docs.resolution.governing == ADD.chunk_id
    assert [c.model_dump() for c in docs.citations] == [
        {f: getattr(c, f) for f in api.CaseCitation.model_fields} for c in (ADD, BASE, DRAFT)
    ]
    label, governs, superseded, unsigned = docs.text.split("\n")
    assert "כללים" in label and not any(ch.isdigit() for ch in label)
    assert ADD.text in governs and "עמוד 1, סעיף 2" in governs
    assert BASE.text in superseded and "גובר" in superseded
    assert DRAFT.text in unsigned and "אינו חתום" in unsigned
    assert reasons(part) == {
        BASE.chunk_id: "SUPERSEDED",
        DRAFT.chunk_id: "UNSIGNED_EXCLUDED",
    }
    assert part.generation == record("skipped_no_key")
    assert part.evidence.chunks_sent == []
    assert part.evidence.payload_hash is None and part.evidence.payload_match is None
    response(part)


def test_every_number_comes_from_the_passages():
    changed = {ADD: "נוסח חלופי 71.", BASE: "נוסח חלופי 72.", DRAFT: "נוסח חלופי 73."}
    chunks = [c.model_copy(update={"text": changed.get(c, c.text)}) for c in ALL]
    seed = next(c for c in chunks if c.chunk_id == DRAFT.chunk_id)
    text = case(A, [seed], chunks=chunks).documents.text
    assert all(wording in text for wording in changed.values())
    assert not any(days in text for days in ("45", "30", "60", "90"))


def test_b202_is_isolated():
    part = case(B, [B_NOTICE])
    assert part.documents.status == "FOUND"
    assert ids(part.documents.citations) == [B_NOTICE.chunk_id]
    assert B_NOTICE.text in part.documents.text and "45" not in part.documents.text
    assert "A101" not in response(part, collection=B).model_dump_json()


@pytest.mark.parametrize(
    "seed", [c for c in ALL if c.signed and c not in (ADD, BASE)], ids=lambda c: c.chunk_id
)
def test_single_clause_is_quoted_whole(seed):
    docs = case(seed.collection, [seed]).documents
    assert docs.status == "FOUND" and ids(docs.citations) == [seed.chunk_id]
    assert seed.text in docs.text


def test_restored_authority_keeps_its_failed_score():
    part = case(A, [DRAFT], [ADD, ONLY])
    retrieved = {e.chunk_id: e for e in part.evidence.chunks_retrieved}
    assert retrieved[ADD.chunk_id].passed_relevance is False
    assert retrieved[ADD.chunk_id].score == pytest.approx(0.2)
    assert retrieved[DRAFT.chunk_id].passed_relevance is True
    assert part.documents.resolution.governing == ADD.chunk_id
    assert reasons(part) == {
        BASE.chunk_id: "SUPERSEDED",
        DRAFT.chunk_id: "UNSIGNED_EXCLUDED",
        ONLY.chunk_id: "BELOW_RELEVANCE",
    }


# No source


@pytest.mark.parametrize("mode", ["EVIDENCE_ONLY", "LIVE"])
@pytest.mark.parametrize(
    "passing,failing,expected",
    [
        ([ONLY], [], {ONLY.chunk_id: "UNSIGNED_ONLY"}),
        ([], [BASE], {BASE.chunk_id: "BELOW_RELEVANCE"}),
        ([], [], {}),
    ],
)
def test_no_source_takes_priority_over_the_mode(mode, passing, failing, expected):
    part = case(A, passing, failing, mode=mode, document_query=PAYMENT)
    assert part.documents.status == "NOT_FOUND"
    assert part.documents.citations == [] and part.documents.resolution is None
    assert PAYMENT in part.documents.text and "לא נמצא" in part.documents.text
    assert part.generation == record("skipped_no_source")
    assert reasons(part) == expected
    assert part.evidence.chunks_sent == []
    response(part, mode=mode)


def test_mixed_topics_follow_the_leading_group():
    refused = case(A, [ONLY, ADD])
    assert refused.documents.status == "NOT_FOUND"
    answered = case(A, [ADD, ONLY])
    assert ids(answered.documents.citations) == ids([ADD, BASE, DRAFT])
    assert ONLY.text not in answered.documents.text
    for part in (refused, answered):
        assert reasons(part)[ONLY.chunk_id] == "UNSIGNED_ONLY"


# Faults must not look like a missing source


def test_wrong_scope_is_an_error():
    inventory = [c for c in ALL if c.collection == A]
    with pytest.raises(ResolutionError, match="SCOPE_MISMATCH"):
        answer_case(
            A, [Hit(B_NOTICE, 0, 0, 0)], [], inventory, document_query=QUERY, mode="EVIDENCE_ONLY"
        )


def test_broken_metadata_is_an_error():
    chunks = [c.model_copy(update={"signed": True}) if c == DRAFT else c for c in ALL]
    with pytest.raises(ResolutionError, match="AMBIGUOUS_AUTHORITY"):
        case(A, [BASE], chunks=chunks)


def test_search_selection_must_have_been_retrieved():
    inventory = [c for c in ALL if c.collection == B]
    selected = [Selection(B_NOTICE, "search", None)]
    with pytest.raises(ResolutionError, match="SCOPE_MISMATCH"):
        answer_case(B, [], selected, inventory, document_query=QUERY, mode="EVIDENCE_ONLY")


@pytest.mark.parametrize(
    "sent",
    [
        B_NOTICE,
        BY_ID["A101-CONTRACT:p1:c1"],
        ONLY,
        ADD.model_copy(update={"text": "נוסח אחר."}),
    ],
    ids=["other-case", "not-selected", "unsigned-only", "altered"],
)
@pytest.mark.parametrize("outcome", ["abstained", "error", "invalid_output"])
def test_sent_passages_must_be_the_allowed_selection(outcome, sent):
    with pytest.raises(ResolutionError, match="SCOPE_MISMATCH"):
        case(A, [ADD, ONLY], mode="LIVE", call=attempt(outcome, chunks=(ADD, sent)))


# Generation record


@pytest.mark.parametrize(
    "outcome,by,invoked,reason",
    [
        ("ok", "claude", True, None),
        ("abstained", "none", True, None),
        ("skipped_no_source", "none", False, None),
        ("not_requested", "none", False, None),
        ("skipped_no_key", "rules", False, None),
        ("error", "rules", True, "LLM_ERROR"),
        ("invalid_output", "rules", True, "VALIDATION_FAILED"),
        ("skipped_budget", "rules", False, "BUDGET_EXHAUSTED"),
    ],
)
def test_generation_table(outcome, by, invoked, reason):
    model = "test-model" if invoked else None
    assert record(outcome, model).model_dump() == {
        "generated_by": by,
        "llm_invoked": invoked,
        "llm_outcome": outcome,
        "fallback_reason": reason,
        "model": model,
    }
    with pytest.raises(ValueError, match="model"):
        record(outcome, None if invoked else "test-model")


@pytest.mark.parametrize(
    "env,mode",
    [
        ({}, "EVIDENCE_ONLY"),
        ({"ANTHROPIC_API_KEY": "  "}, "EVIDENCE_ONLY"),
        ({"ANTHROPIC_API_KEY": "example"}, "LIVE"),
    ],
)
def test_configured_mode(env, mode):
    assert configured_mode(env) == mode


@pytest.mark.parametrize("match", [True, False])
@pytest.mark.parametrize("outcome", ["error", "invalid_output"])
def test_failed_call_keeps_what_was_sent(outcome, match):
    call = attempt(outcome, match=match)
    part = case(A, [ADD], mode="LIVE", call=call)
    assert part.documents == case(A, [ADD]).documents
    assert part.generation == record(outcome, "test-model")
    assert part.evidence.chunks_sent == list(call.sent)
    assert part.evidence.payload_hash == "sha256:test"
    assert part.evidence.payload_match is match
    response(part, mode="LIVE")


def test_budget_refusal_sends_nothing():
    part = case(A, [ADD], mode="LIVE", call="skipped_budget")
    assert part.generation == record("skipped_budget")
    assert part.documents.status == "FOUND_CONFLICT_RESOLVED"
    assert part.evidence.chunks_sent == [] and part.evidence.payload_match is None


def test_abstention_is_not_a_fallback():
    part = case(A, [ADD], mode="LIVE", call=attempt("abstained"))
    assert part.documents.status == "NOT_FOUND" and part.documents.citations == []
    assert "כללים" not in part.documents.text
    assert part.generation == record("abstained", "test-model")
    assert ids(part.evidence.chunks_sent) == ids([ADD, BASE])


@pytest.mark.parametrize(
    "passing,mode,call",
    [
        ([ADD], "EVIDENCE_ONLY", attempt("error")),
        ([ADD], "EVIDENCE_ONLY", "skipped_budget"),
        ([ADD], "LIVE", None),
        ([ONLY], "LIVE", attempt("error")),
        ([ADD], "LIVE", "skipped_no_key"),
        ([ADD], "LIVE", "not_requested"),
    ],
)
def test_impossible_states_are_errors(passing, mode, call):
    with pytest.raises(ValueError):
        case(A, passing, mode=mode, call=call)


def test_attempt_needs_a_failure_and_sent_passages():
    with pytest.raises(ValueError, match="successful"):
        attempt("ok")
    with pytest.raises(ValueError, match="submitted"):
        attempt("error", chunks=())


# Independent meeting


@pytest.mark.parametrize("meeting", MEETINGS, ids=lambda m: m.status)
def test_r1_and_meeting_only(meeting):
    r1 = response(case(A, [], [BASE], document_query=PAYMENT), meeting=meeting)
    assert r1.documents.status == "NOT_FOUND" and PAYMENT in r1.documents.text
    assert r1.meeting == meeting and r1.generation.llm_outcome == "skipped_no_source"

    only = response(omit_documents(), meeting=meeting).model_dump(mode="json")
    assert "documents" not in only
    assert only["generation"]["llm_outcome"] == "not_requested"
    assert only["evidence"]["chunks_retrieved"] == []


def test_document_path_does_not_load_the_meeting_client():
    code = (
        "import sys, backend.rag.evidence_only as m; "
        "assert not {'backend.mcp_client', 'mcp', 'anthropic'} & set(sys.modules)"
    )
    subprocess.run([sys.executable, "-c", code], check=True)


# Public collection


def public(name, passed):
    return api.RetrievedPublicPassage(
        chunk_id=name,
        publisher="מפרסם לדוגמה",
        page_title="עמוד לדוגמה",
        url="https://example.org/" + name,
        section="פרק",
        bullet=1,
        access_date=date(2026, 12, 20),
        license_note="דוגמה",
        text=f"נוסח לדוגמה {name}.",
        score=0.4,
        passed_relevance=passed,
    )


def test_public_digest_cites_only_relevant_passages():
    part = answer_public(
        [public("one", True), public("two", False)], document_query=QUERY, mode="EVIDENCE_ONLY"
    )
    answer = response(part, collection="public")
    assert answer.documents.status == "FOUND"
    assert [c.url for c in answer.documents.citations] == ["https://example.org/one"]
    assert "נוסח לדוגמה one." in answer.documents.text and "two" not in answer.documents.text
    assert reasons(part) == {"two": "BELOW_RELEVANCE"}
    assert part.generation == record("skipped_no_key")


def test_public_missing_source():
    part = answer_public([public("two", False)], document_query=QUERY, mode="LIVE")
    answer = response(part, collection="public", mode="LIVE")
    assert answer.documents.status == "NOT_ENOUGH_INFO" and answer.documents.citations == []
    assert "אין מספיק מידע" in answer.documents.text
    assert part.generation == record("skipped_no_source")


def sent_public(passage):
    fields = {f: getattr(passage, f) for f in api.PublicPassage.model_fields}
    return api.SentPublicPassage(**fields, origin="search", score=passage.score)


def test_public_failed_call_keeps_only_relevant_public_passages():
    one, two = public("one", True), public("two", False)
    call = Attempt("error", "test-model", (sent_public(one),), "sha256:test", True)
    part = answer_public([one, two], document_query=QUERY, mode="LIVE", call=call)
    assert part.evidence.chunks_sent == [sent_public(one)]
    assert part.generation == record("error", "test-model")
    response(part, collection="public", mode="LIVE")
    for wrong in (sent_public(two), attempt("error").sent[0]):
        call = Attempt("error", "test-model", (wrong,), "sha256:test", True)
        with pytest.raises(ResolutionError, match="SCOPE_MISMATCH"):
            answer_public([one, two], document_query=QUERY, mode="LIVE", call=call)
