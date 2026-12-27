"""Return raw candidates before gating. T-12 supplies the calibrated gate."""

import re
from dataclasses import dataclass

import numpy as np

from .index import CaseIndex
from .ingestion import Chunk


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    dense: float
    lexical: float
    fused: float


def grams(text: str):
    tokens = re.findall(r"\w+", text.casefold())
    return {
        word[i : i + 3]
        for token in tokens
        for word in [" " + token + " "]
        for i in range(len(token))
    }


def lexical(query: str, text: str):
    a, b = grams(query), grams(text)
    return len(a & b) / max(1, len(a | b))


def score(rows, query, vector):
    matrix = np.stack([v for c, v in rows])
    norms = np.linalg.norm(matrix, axis=1) * np.linalg.norm(vector)
    dense = (matrix @ vector) / np.maximum(norms, 1e-12)
    lex = [lexical(query, c.text) for c, v in rows]

    # Equal scores share rank, so an all-zero lexical channel cannot favor a document ID.
    def reciprocal(values, value):
        return 1 / (61 + sum(other > value for other in values))

    return [
        Hit(c, float(d), l, float(reciprocal(dense, d) + reciprocal(lex, l)))
        for (c, _), d, l in zip(rows, dense, lex, strict=True)
    ]


def search(
    index: CaseIndex, collection: str, document_query: str, *, k: int, mode="hybrid"
) -> list[Hit]:
    rows = index.rows(collection)
    if not document_query.strip() or k < 1 or mode not in ("dense", "lexical", "hybrid"):
        raise ValueError("Invalid search parameters")
    if mode == "lexical":
        hits = [Hit(c, 0.0, lexical(document_query, c.text), 0.0) for c, v in rows]
    else:
        vector = index.embedder.encode([document_query])[0]
        if not np.isfinite(vector).all():
            raise ValueError("Invalid query vector")
        hits = score(rows, document_query, vector)
    field = "fused" if mode == "hybrid" else mode
    return sorted(hits, key=lambda h: (-getattr(h, field), h.chunk.chunk_id))[:k]


def expand(chunks, selected: list[Chunk]) -> list[Chunk]:
    """Preserve selected order, then add same-case versions exactly once."""
    keys = {(c.collection, c.lineage_key) for c in selected}
    if len({c.collection for c in selected}) > 1:
        raise ValueError("Mixed case selection")
    return list(
        dict.fromkeys([*selected, *(c for c in chunks if (c.collection, c.lineage_key) in keys)])
    )


@dataclass(frozen=True)
class Selection:
    chunk: Chunk
    origin: str
    hit: Hit | None


def apply_gate(index: CaseIndex, collection: str, retrieved: list[Hit], passes):
    corpus = [c for c, _ in index.rows(collection)]
    if any(h.chunk not in corpus for h in retrieved):
        raise ValueError("Hit outside scoped index")
    hits = {h.chunk: h for h in retrieved}
    seeds = [h.chunk for h in retrieved if passes(h)]
    selected = [
        Selection(c, "search" if c in seeds else "related_version", hits.get(c))
        for c in expand(corpus, seeds)
    ]
    included = {s.chunk for s in selected}
    excluded = [(h, "BELOW_RELEVANCE") for h in retrieved if h.chunk not in included]
    return selected, excluded
