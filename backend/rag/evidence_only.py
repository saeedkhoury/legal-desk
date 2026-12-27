"""Build the document part by rules, without model text (plan.md sections 7, 8 and 12)."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

from backend import schemas as api
from backend.kb.ingestion import Chunk
from backend.kb.resolver import GroupResult, Resolution, ResolutionError, resolve
from backend.kb.search import Hit, Selection

from .generation import Outcome, record

# True without a key and after a failed call. The interface adds the specific fallback reason.
LABEL = "סיכום מבוסס כללים, ללא שימוש בפלט המודל."
NOT_FOUND = "לא נמצא במסמכי התיק מקור שעונה על: „{query}”"
NOT_ENOUGH_INFO = "אין מספיק מידע. המקורות שנאספו אינם עונים על: „{query}”"
GOVERNS = {
    "SIGNED_BASE": "הנוסח המחייב",
    "SIGNED_AMENDMENT": "הנוסח המחייב, מתוך נספח חתום שמתקן את הסעיף",
}
EXPLANATIONS = {
    "SUPERSEDED": "הסעיף חתום, אך נספח חתום מתקן אותו במפורש וגובר עליו.",
    "UNSIGNED_EXCLUDED": "המסמך אינו חתום ולכן אינו מחייב.",
}


@dataclass(frozen=True)
class Attempt:
    """A model call that produced no usable answer, with the passages actually sent."""

    outcome: Literal["abstained", "error", "invalid_output"]
    model: str
    sent: tuple[api.SentCasePassage | api.SentPublicPassage, ...]
    payload_hash: str
    payload_match: bool

    def __post_init__(self):
        if self.outcome not in ("abstained", "error", "invalid_output"):
            raise ValueError("A successful answer is not a rule-based digest")
        if not self.sent:
            raise ValueError("A model call needs submitted passages")


# None when there was nothing to call: no key, or no source.
Call = Attempt | Literal["skipped_budget"] | None


@dataclass(frozen=True)
class DocumentPart:
    documents: api.CaseDocuments | api.PublicDocuments | None
    generation: api.Generation
    evidence: api.Evidence


def omit_documents() -> DocumentPart:
    """Meeting-only question: no search, no model call and no document part."""
    return DocumentPart(None, record("not_requested"), _evidence([], [], None))


def answer_case(
    collection: api.CaseCollection,
    retrieved: Sequence[Hit],
    selected: Sequence[Selection],
    case_chunks: Sequence[Chunk],
    *,
    document_query: str,
    mode: api.Mode,
    call: Call = None,
) -> DocumentPart:
    """Answer from the gate's output. The first selected topic decides, as in the resolver."""
    found = [hit.chunk for hit in retrieved]
    if any(c not in case_chunks for c in found) or any(
        s.origin == "search" and s.chunk not in found for s in selected
    ):
        raise ResolutionError("SCOPE_MISMATCH")
    resolution = resolve(collection, [s.chunk for s in selected], case_chunks)
    outcome = _outcome(resolution.status != "NOT_FOUND", mode, call)
    draft_only = [e.chunk for g in resolution.groups if not g.governing for e in g.excluded]
    _check_sent(call, api.CasePassage, [s.chunk for s in selected if s.chunk not in draft_only])
    if _is_digest(outcome):
        documents = _case_digest(resolution)
    else:
        documents = api.CaseDocuments(
            status="NOT_FOUND",
            text=NOT_FOUND.format(query=document_query),
            citations=[],
            resolution=None,
        )
    evidence = _evidence(
        _retrieved(retrieved, selected), _excluded(retrieved, selected, resolution), call
    )
    return DocumentPart(documents, _generation(outcome, call), evidence)


def answer_public(
    retrieved: Sequence[api.RetrievedPublicPassage],
    *,
    document_query: str,
    mode: api.Mode,
    call: Call = None,
) -> DocumentPart:
    """Public passages have no versions, so every relevant one is quoted and cited."""
    relevant = [p for p in retrieved if p.passed_relevance]
    outcome = _outcome(bool(relevant), mode, call)
    _check_sent(call, api.PublicPassage, relevant)
    if _is_digest(outcome):
        quotes = [f"{p.publisher}, {p.page_title}: „{p.text}”" for p in relevant]
        documents = api.PublicDocuments(
            status="FOUND",
            text="\n".join([LABEL, *quotes]),
            citations=[_copy(api.PublicSource, p) for p in relevant],
        )
    else:
        documents = api.PublicDocuments(
            status="NOT_ENOUGH_INFO",
            text=NOT_ENOUGH_INFO.format(query=document_query),
            citations=[],
        )
    excluded = [
        _copy(api.ExcludedPublicPassage, p, reason="BELOW_RELEVANCE")
        for p in retrieved
        if not p.passed_relevance
    ]
    return DocumentPart(
        documents, _generation(outcome, call), _evidence(list(retrieved), excluded, call)
    )


def _outcome(has_source: bool, mode: api.Mode, call: Call) -> Outcome:
    """Reject states that cannot happen, so a caller bug never becomes a wrong label."""
    if call is not None and (not has_source or mode != "LIVE"):
        raise ValueError("The model is called only in live mode and with a source")
    if not has_source:
        return "skipped_no_source"
    if mode == "EVIDENCE_ONLY":
        return "skipped_no_key"
    if isinstance(call, Attempt):
        return call.outcome
    if call != "skipped_budget":
        raise ValueError("Live mode with a source needs a call result or a budget refusal")
    return call


def _check_sent(call: Call, passage_type, allowed: Sequence) -> None:
    """Record a submission only if it repeats allowed passages exactly. T-41 checks before sending."""
    if not isinstance(call, Attempt):
        return
    expected = [_copy(passage_type, source) for source in allowed]
    if any(
        not isinstance(p, passage_type) or _copy(passage_type, p) not in expected for p in call.sent
    ):
        raise ResolutionError("SCOPE_MISMATCH")


def _generation(outcome: Outcome, call: Call) -> api.Generation:
    return record(outcome, call.model if isinstance(call, Attempt) else None)


def _is_digest(outcome: Outcome) -> bool:
    return outcome not in ("skipped_no_source", "abstained")


def _case_digest(resolution: Resolution) -> api.CaseDocuments:
    group = resolution.leading
    versions = [group.governing, *(e.chunk for e in group.excluded)]
    return api.CaseDocuments(
        status=resolution.status,
        text="\n".join([LABEL, *_case_lines(group)]),
        citations=[_copy(api.CaseCitation, c) for c in versions],
        resolution=api.Resolution(governing=group.governing.chunk_id),
    )


def _case_lines(group: GroupResult) -> list[str]:
    return [
        f"{GOVERNS[group.basis]}: {_quote(group.governing)}",
        *(f"{_quote(e.chunk)} {EXPLANATIONS[e.reason]}" for e in group.excluded),
    ]


def _quote(chunk: Chunk) -> str:
    return f"{chunk.doc_name}, עמוד {chunk.page}, סעיף {chunk.clause}: „{chunk.text}”"


def _retrieved(retrieved: Sequence[Hit], selected: Sequence[Selection]):
    """A restored version keeps its failed relevance result."""
    passed = {s.chunk for s in selected if s.origin == "search"}
    return [
        _copy(
            api.RetrievedCasePassage,
            hit.chunk,
            score=hit.fused,
            passed_relevance=hit.chunk in passed,
        )
        for hit in retrieved
    ]


def _excluded(retrieved: Sequence[Hit], selected: Sequence[Selection], resolution: Resolution):
    """The resolver's reasons, then the hits that the filter removed and nothing restored."""
    kept = {s.chunk for s in selected}
    return [
        *(
            _copy(api.ExcludedCasePassage, e.chunk, reason=e.reason)
            for group in resolution.groups
            for e in group.excluded
        ),
        *(
            _copy(api.ExcludedCasePassage, hit.chunk, reason="BELOW_RELEVANCE")
            for hit in retrieved
            if hit.chunk not in kept
        ),
    ]


def _evidence(retrieved: list, excluded: list, call: Call) -> api.Evidence:
    attempt = call if isinstance(call, Attempt) else None
    return api.Evidence(
        chunks_retrieved=retrieved,
        chunks_sent=list(attempt.sent) if attempt else [],
        chunks_excluded=excluded,
        payload_hash=attempt.payload_hash if attempt else None,
        payload_match=attempt.payload_match if attempt else None,
    )


def _copy(target, source, **extra):
    """Copy only the fields the target publishes."""
    fields = target.model_fields.keys() - extra.keys()
    return target(**{f: getattr(source, f) for f in fields}, **extra)
