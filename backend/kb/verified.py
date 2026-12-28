"""Admit only selected-case clauses that answer the requested detail."""

from . import intent_search as intent
from .bge import BGEReranker
from .contextual import retrieve_contextual
from .facets import supports
from .index import CaseIndex
from .search import Hit, Selection, apply_gate
from .unsupported import unsupported


def retrieve_verified(
    index: CaseIndex, collection: str, question: str, model: BGEReranker
) -> tuple[list[Hit], list[Selection], list[tuple[Hit, str]]]:
    hits, _, _ = retrieve_contextual(index, collection, question, model)
    case = hits[0].chunk.case_id
    text = intent.in_scope(intent.normalize(question), case.casefold())

    # The cross-encoder orders the candidates. A matching topic on its own
    # does not establish support, even for a very high logit.
    eligible = bool(text) and not unsupported(text, case)

    def passes(hit: Hit) -> bool:
        return eligible and hit.fused >= -4.0 and supports(text, hit.chunk.text)

    return hits, *apply_gate(index, collection, hits, passes)
