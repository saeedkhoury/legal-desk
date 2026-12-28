"""Contrast a clause description plus source with an outside-scope description.

Only original chunks leave this module. The extra text is never evidence.
"""

import hashlib
import json
import math
from dataclasses import replace
from pathlib import Path

from . import intent_search as intent
from .bge import BGEReranker
from .index import CaseIndex
from .rerank import DEADLINE, MAX_GAP, RETENTION, UNSUPPORTED
from .search import Hit, Selection, apply_gate, search

SCOPE = json.loads(Path(__file__).with_name("scope.json").read_text(encoding="utf8"))


def context(hit: Hit) -> str:
    chunk = hit.chunk
    if hashlib.sha256(chunk.text.encode()).hexdigest() != SCOPE["source_hashes"].get(
        chunk.chunk_id
    ):
        raise ValueError("Unreviewed retrieval description for changed source")
    return SCOPE["topics"][chunk.chunk_id] + " " + chunk.text


def retrieve_contextual(
    index: CaseIndex, collection: str, question: str, model: BGEReranker
) -> tuple[list[Hit], list[Selection], list[tuple[Hit, str]]]:
    candidates = search(index, collection, question, k=len(index.rows(collection)))
    case = candidates[0].chunk.case_id
    passages = [context(h) for h in candidates]
    passages.append(SCOPE["topics"][case + ":outside"])
    values = model.scores(question, passages)
    if len(values) != len(passages) or not all(math.isfinite(v) for v in values):
        raise ValueError("Invalid contextual scores")
    outside = values[-1]
    ranked = [replace(h, fused=v) for h, v in zip(candidates, values[:-1], strict=True)]
    hits = sorted(ranked, key=lambda h: -h.fused)[:3]
    text = intent.in_scope(intent.normalize(question), case.casefold())
    unsupported = intent.any_of(
        text,
        intent.MONEY,
        intent.CONDITION,
        intent.SANCTION,
        intent.COUNTING,
        intent.SURVEILLANCE,
        intent.EXEMPTION,
        intent.LEAVE,
        UNSUPPORTED,
        DEADLINE,
        RETENTION,
    )
    floor = max(-4.0, outside + 0.25, hits[0].fused - MAX_GAP)

    def passes(hit: Hit) -> bool:
        return bool(text) and not unsupported and hit.fused >= floor

    selected, excluded = apply_gate(index, collection, hits, passes)
    return hits, selected, excluded
