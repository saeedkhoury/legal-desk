"""Orchestrate deterministic resolution, optional selection and safe rendering."""

from backend import schemas as api
from backend.kb.resolver import resolve

from . import evidence_only as rules
from .client import generate
from .generation import record


def _success(base, result):
    _, outgoing, model = result
    evidence = base.evidence.model_copy(
        update={
            "chunks_sent": outgoing.chunks_sent,
            "payload_hash": outgoing.payload_hash,
            "payload_match": outgoing.payload_match,
        }
    )
    return rules.DocumentPart(base.documents, record("ok", model), evidence)


def case_answer(collection, hits, selected, inventory, query, mode, **transport):
    def build(call=None):
        return rules.answer_case(
            collection, hits, selected, inventory, document_query=query, mode=mode, call=call
        )

    if mode == "EVIDENCE_ONLY":
        return build()
    resolution = resolve(collection, [s.chunk for s in selected], inventory)
    if resolution.status == "NOT_FOUND":
        return build()
    eligible = {}
    links = set()
    sendable = set()
    for group in resolution.groups:
        if not group.governing:
            continue
        key = group.governing.chunk_id
        eligible[key] = group
        links.add(("GOVERNS", key))
        sendable.add(key)
        for excluded in group.excluded:
            old = excluded.chunk.chunk_id
            sendable.add(old)
            links.add(
                ("OVERRIDDEN_BY", old, key)
                if excluded.reason == "SUPERSEDED"
                else ("EXCLUDED_UNSIGNED", old)
            )
    sent = [
        rules._copy(
            api.SentCasePassage, s.chunk, origin=s.origin, score=s.hit.fused if s.hit else None
        )
        for s in selected
        if s.chunk.chunk_id in sendable
    ]
    result = generate(collection, query, sent, eligible, links, **transport)
    if not isinstance(result, tuple):
        return build(result)
    quotes = result[0]
    group = eligible[quotes[0][0]]
    # The selected group supplies its own complete comparisons, even if it ranked second.
    chosen = group.governing
    versions = [chosen, *(e.chunk for e in group.excluded)]
    lines = rules._case_lines(group)
    if not group.excluded:
        lines = [
            f"{chosen.doc_name} · גרסה {chosen.version} · חתום · סעיף {chosen.clause}: „{chosen.sentence(i)}”"
            for _, i in dict.fromkeys(quotes)
        ]
    doc = api.CaseDocuments(
        status="FOUND_CONFLICT_RESOLVED" if group.excluded else "FOUND",
        text="\n".join(lines),
        citations=[rules._copy(api.CaseCitation, c) for c in versions],
        resolution=api.Resolution(governing=chosen.chunk_id),
    )
    base = rules.answer_case(
        collection, hits, selected, inventory, document_query=query, mode="EVIDENCE_ONLY"
    )
    return _success(rules.DocumentPart(doc, base.generation, base.evidence), result)


def public_answer(retrieved, query, mode, **transport):
    def build(call=None):
        return rules.answer_public(retrieved, document_query=query, mode=mode, call=call)

    sent = [
        rules._copy(api.SentPublicPassage, p, origin="search", score=p.score)
        for p in retrieved
        if p.passed_relevance
    ]
    if not sent or mode == "EVIDENCE_ONLY":
        return build()
    choices = {p.chunk_id: p for p in sent}
    result = generate("public", query, sent, choices, set(), **transport)
    if not isinstance(result, tuple):
        return build(result)
    p = choices[result[0][0][0]]
    doc = api.PublicDocuments(
        status="FOUND",
        text=f"{p.publisher}: „{p.text}”",
        citations=[rules._copy(api.PublicSource, p)],
    )
    base = rules.answer_public(retrieved, document_query=query, mode="EVIDENCE_ONLY")
    return _success(rules.DocumentPart(doc, base.generation, base.evidence), result)
