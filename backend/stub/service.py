"""Builds example responses. No search, model, MCP call or file access happens here."""

import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta, timezone
from typing import Literal
from uuid import uuid4

from backend import schemas as api
from backend.stub import data

GenerationScenario = Literal[
    "keyless",
    "live",
    "abstained",
    "llm_error",
    "invalid_output",
    "budget_exhausted",
    "scope_failure",
]
MeetingScenario = Literal["scheduled", "changed", "unavailable"]
PublicScenario = Literal["partial", "complete"]

EXAMPLE_MODEL = "stub-no-model-called"
MEETING_SOURCE = "mcp:get_next_meeting"
ISRAEL_SUMMER = timezone(timedelta(hours=3))
MEETING_TIMES = {
    "scheduled": datetime(2030, 5, 12, 10, 0, tzinfo=ISRAEL_SUMMER),
    "changed": datetime(2030, 5, 14, 11, 30, tzinfo=ISRAEL_SUMMER),
}
RELEVANT_SCORES = (0.71, 0.66)
IRRELEVANT_SCORE = 0.18

# scenario: generated_by, llm_invoked, llm_outcome, fallback_reason
GENERATION_WITH_SOURCE = {
    "keyless": ("rules", False, "skipped_no_key", None),
    "live": ("claude", True, "ok", None),
    "abstained": ("none", True, "abstained", None),
    "llm_error": ("rules", True, "error", "LLM_ERROR"),
    "invalid_output": ("rules", True, "invalid_output", "VALIDATION_FAILED"),
    "budget_exhausted": ("rules", False, "skipped_budget", "BUDGET_EXHAUSTED"),
}


class NoExampleError(Exception):
    """The stub has no example for this question in this collection."""


class ScopeCheckError(Exception):
    """Example of a payload that failed the scope check before the model call."""


@dataclass(frozen=True)
class Identity:
    """Values that differ on every request. Published examples pass fixed ones."""

    request_id: str
    read_id: str
    read_at: datetime


def new_identity() -> Identity:
    return Identity(f"stub-req-{uuid4()}", f"stub-read-{uuid4()}", datetime.now(UTC))


def build_answer(
    request: api.AskRequest,
    identity: Identity,
    generation: GenerationScenario = "keyless",
    meeting: MeetingScenario = "scheduled",
    public: PublicScenario = "partial",
) -> api.AskResponse:
    intent = data.QUESTIONS[request.collection].get(" ".join(request.question.split()))
    if intent is None:
        raise NoExampleError
    if intent.has_source and generation == "scope_failure":
        raise ScopeCheckError
    outcome = _generation(intent, generation)
    return api.AskResponse(
        is_stub=True,
        request_id=identity.request_id,
        mode="EVIDENCE_ONLY" if generation == "keyless" else "LIVE",
        collection=request.collection,
        generation=outcome,
        documents=_documents(request.collection, intent, outcome),
        meeting=_meeting(request.collection, meeting, identity) if intent.meeting else None,
        evidence=_evidence(request.collection, intent, outcome, public),
    )


def _generation(intent: data.Intent, scenario: GenerationScenario) -> api.Generation:
    if not intent.documents:
        values = ("none", False, "not_requested", None)
    elif not intent.has_source:
        values = ("none", False, "skipped_no_source", None)
    else:
        values = GENERATION_WITH_SOURCE[scenario]
    generated_by, invoked, outcome, reason = values
    return api.Generation(
        generated_by=generated_by,
        llm_invoked=invoked,
        llm_outcome=outcome,
        fallback_reason=reason,
        model=EXAMPLE_MODEL if invoked else None,
    )


def _documents(
    collection: api.Collection, intent: data.Intent, generation: api.Generation
) -> api.CaseDocuments | api.PublicDocuments | None:
    if not intent.documents:
        return None
    found = generation.generated_by != "none"
    label = "סיכום מבוסס כללים, ללא מודל: " if generation.generated_by == "rules" else ""
    if collection == "public":
        return api.PublicDocuments(
            status="FOUND" if found else "NOT_ENOUGH_INFO",
            text=label + data.PUBLIC_ANSWER
            if found
            else "אין מספיק מידע. המקורות שנאספו אינם עונים על השאלה.",
            citations=[_pick(api.PublicSource, data.KOL_ZCHUT)] if found else [],
        )
    if not found:
        return api.CaseDocuments(
            status="NOT_FOUND",
            text="לא נמצא מקור במסמכי התיק שעונה על השאלה.",
            citations=[],
            resolution=None,
        )
    passages = data.CASE_PASSAGES[collection]
    return api.CaseDocuments(
        status="FOUND_CONFLICT_RESOLVED" if len(passages) > 1 else "FOUND",
        text=label + data.CASE_ANSWERS[collection],
        citations=[_pick(api.CaseCitation, passage) for passage in passages],
        resolution=api.Resolution(governing=passages[0].chunk_id),
    )


def _meeting(
    collection: api.Collection, scenario: MeetingScenario, identity: Identity
) -> api.ScheduledMeeting | api.NoMeeting | api.UnavailableMeeting:
    if scenario == "unavailable":
        return api.UnavailableMeeting(
            status="UNAVAILABLE",
            source=MEETING_SOURCE,
            message="שירות היומן אינו זמין כרגע. אפשר לנסות שוב.",
            retryable=True,
        )
    read = {
        "source": MEETING_SOURCE,
        "read_id": identity.read_id,
        "read_at": identity.read_at,
    }
    if collection == "case:B-202":
        return api.NoMeeting(status="NO_MEETING", **read)
    starts_at = MEETING_TIMES[scenario]
    return api.ScheduledMeeting(
        status="SCHEDULED",
        starts_at=starts_at,
        display=starts_at.strftime("%d.%m.%Y %H:%M"),
        timezone="Asia/Jerusalem",
        **read,
    )


def _evidence(
    collection: api.Collection,
    intent: data.Intent,
    generation: api.Generation,
    public: PublicScenario,
) -> api.Evidence:
    if not intent.documents:
        retrieved, sent, excluded = [], [], []
    elif collection == "public":
        retrieved, sent, excluded = _public_lists(intent, public)
    else:
        retrieved, sent, excluded = _case_lists(collection, intent)
    if not generation.llm_invoked:
        sent = []
    return api.Evidence(
        chunks_retrieved=retrieved,
        chunks_sent=sent,
        chunks_excluded=excluded,
        payload_hash=_hash(sent) if sent else None,
        payload_match=True if sent else None,
    )


def _case_lists(collection: api.Collection, intent: data.Intent):
    passages = data.CASE_PASSAGES[collection]
    if not intent.has_source:
        return (
            [_extend(api.RetrievedCasePassage, p, **_below_relevance()) for p in passages],
            [],
            [_extend(api.ExcludedCasePassage, p, reason="BELOW_RELEVANCE") for p in passages],
        )
    # Search finds the first two. The rest join as related versions, without a score.
    scored = list(zip(passages, RELEVANT_SCORES, strict=False))
    related = passages[len(scored) :]
    retrieved = [
        _extend(api.RetrievedCasePassage, p, score=score, passed_relevance=True)
        for p, score in scored
    ]
    sent = [
        *(_extend(api.SentCasePassage, p, origin="search", score=score) for p, score in scored),
        *(_extend(api.SentCasePassage, p, origin="related_version", score=None) for p in related),
    ]
    excluded = [
        _extend(
            api.ExcludedCasePassage, p, reason="SUPERSEDED" if p.signed else "UNSIGNED_EXCLUDED"
        )
        for p in passages[1:]
    ]
    return retrieved, sent, excluded


def _public_lists(intent: data.Intent, scenario: PublicScenario):
    relevant = [data.KOL_ZCHUT] if intent.has_source else []
    others = [p for p in _loaded_public(scenario) if p not in relevant]
    score = RELEVANT_SCORES[0]
    retrieved = [
        *(
            _extend(api.RetrievedPublicPassage, p, score=score, passed_relevance=True)
            for p in relevant
        ),
        *(_extend(api.RetrievedPublicPassage, p, **_below_relevance()) for p in others),
    ]
    sent = [_extend(api.SentPublicPassage, p, origin="search", score=score) for p in relevant]
    excluded = [_extend(api.ExcludedPublicPassage, p, reason="BELOW_RELEVANCE") for p in others]
    return retrieved, sent, excluded


def _below_relevance() -> dict:
    return {"score": IRRELEVANT_SCORE, "passed_relevance": False}


def _loaded_public(scenario: PublicScenario) -> tuple[api.PublicPassage, ...]:
    if scenario == "complete":
        return (data.KOL_ZCHUT, data.NATIONAL_INSURANCE)
    return (data.KOL_ZCHUT,)


def _extend(target, passage, **extra):
    return target(**passage.model_dump(), **extra)


def _pick(target, passage):
    """Copy only the fields the target publishes."""
    return target(**passage.model_dump(include=set(target.model_fields)))


def _hash(sent) -> str:
    payload = json.dumps([passage.model_dump(mode="json") for passage in sent], sort_keys=True)
    return "sha256:" + hashlib.sha256(payload.encode()).hexdigest()


def build_health() -> api.HealthResponse:
    return api.HealthResponse(
        is_stub=True,
        mode="EVIDENCE_ONLY",
        mcp=api.McpHealth(status="NOT_CONNECTED"),
        index_fingerprint="stub:no-index",
        index_builds=0,
    )


def build_collections(scenario: PublicScenario = "partial") -> api.CollectionsResponse:
    is_partial = scenario == "partial"
    missing = data.NATIONAL_INSURANCE.model_dump(exclude={"text"})
    return api.CollectionsResponse(
        is_stub=True,
        cases=[
            api.CaseSummary(collection=collection, case_id=passages[0].case_id)
            for collection, passages in data.CASE_PASSAGES.items()
        ],
        public=api.PublicCollection(
            collection="public",
            status="PARTIAL" if is_partial else "COMPLETE",
            loaded=[_pick(api.PublicSource, p) for p in _loaded_public(scenario)],
            missing=[api.MissingPublicPassage(**missing, reason="MISSING")] if is_partial else [],
            notice=data.PARTIAL_NOTICE if is_partial else None,
            recovery_steps=list(data.RECOVERY_STEPS) if is_partial else [],
        ),
    )


def find_document(doc_id: str, collection: api.Collection) -> api.DocumentResponse | None:
    """Return a document registered in this collection. An ID is never used as a path."""
    passages = [p for p in data.CASE_PASSAGES.get(collection, ()) if p.doc_id == doc_id]
    if not passages:
        return None
    first = passages[0]
    return api.DocumentResponse(
        is_stub=True,
        collection=collection,
        doc_id=first.doc_id,
        doc_name=first.doc_name,
        doc_type=first.doc_type,
        version=first.version,
        signed=first.signed,
        passages=[_pick(api.DocumentPassage, p) for p in passages],
    )
