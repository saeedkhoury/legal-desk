"""Separate clause relevance from support for the requested detail."""

import re

from . import intent_search as intent
from .bge import BGEReranker
from .contextual import retrieve_contextual
from .index import CaseIndex
from .rerank import DEADLINE, RETENTION, UNSUPPORTED
from .search import Hit, Selection, apply_gate
from .unsupported import unsupported


def retrieve_guarded(
    index: CaseIndex, collection: str, question: str, model: BGEReranker
) -> tuple[list[Hit], list[Selection], list[tuple[Hit, str]]]:
    hits, selected, excluded = retrieve_contextual(index, collection, question, model)
    case = hits[0].chunk.case_id
    text = intent.in_scope(intent.normalize(question), case.casefold())
    if not text or unsupported(text, case):
        return hits, *apply_gate(index, collection, hits, lambda _: False)
    if selected:
        return hits, selected, excluded

    # A supporting clause can lose to the broad outside-topic description.
    # Recover only a high-scoring top hit that independently matches the request.
    best = hits[0]
    if best.fused < 0:
        return hits, selected, excluded
    # Disambiguate responsibility for keeping proof from liability for a breach.
    request = re.sub(r"אחראי(?:ת)? (?:על )?(?=ל?שמ[וי]ר|שמירת)", "", text)
    request = re.sub(r"מה עולה מ", "מה נאמר ב", request)
    if intent.any_of(
        request,
        intent.CONDITION,
        intent.EXEMPTION,
        intent.COUNTING,
        intent.LEAVE,
        intent.DEEMED,
        UNSUPPORTED,
        DEADLINE,
        RETENTION,
    ) or not intent.supported([best.chunk], request):
        return hits, selected, excluded
    return hits, *apply_gate(index, collection, hits, lambda h: h == best)
