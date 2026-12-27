"""Two public passages scored independently of case evidence (T-31)."""

import re
from dataclasses import dataclass

import numpy as np

from .index import Embedder
from .public import BTL, KZ, PublicPassage, PublicState, normalize
from .search import Hit, score

# Neither passage supplies a duration, a sum, or a particular messaging channel.
UNSUPPORTED = re.compile(r"כמה|סכום|מספר (?:ה)?ימים|משך|גובה|וואטסאפ|ווטסאפ|דוא[״\"]ל|מסרון|פיצוי")


@dataclass(frozen=True)
class Result:
    retrieved: tuple[Hit, ...]
    selected: tuple[Hit, ...]


def supported(query: str, hit: Hit) -> bool:
    if hit.dense < 0.62 or hit.lexical < 0.12 or UNSUPPORTED.search(query):
        return False
    if hit.chunk.chunk_id == KZ:
        return "התפטר" in query
    return hit.chunk.chunk_id == BTL and "אבטל" in query and "פיטור" in query


class PublicIndex:
    def __init__(self, state: PublicState, embedder: Embedder):
        self.embedder = embedder
        self.rows = []
        for p in state.passages:
            if not isinstance(p, PublicPassage) or p.chunk_id not in (KZ, BTL):
                raise ValueError("Expected public passages only")
        if state.status == "unavailable":
            return
        vectors = embedder.encode([p.text for p in state.passages])
        if not np.isfinite(vectors).all():
            raise ValueError("Invalid public vectors")
        self.rows = list(zip(state.passages, vectors, strict=True))

    def search(self, question: str) -> Result:
        query = normalize(question)
        if not self.rows or not query:
            return Result((), ())
        vector = self.embedder.encode([query])[0]
        if not np.isfinite(vector).all():
            raise ValueError("Invalid public query")
        hits = tuple(
            sorted(score(self.rows, query, vector), key=lambda h: (-h.fused, h.chunk.chunk_id))
        )
        return Result(hits, tuple(h for h in hits if supported(query, h)))
