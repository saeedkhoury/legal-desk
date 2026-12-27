"""The calibrated relevance gate for case collections (T-12, architecture §7).

The public collection needs its own calibration in T-31. Do not reuse these numbers there.
"""

import math
from dataclasses import dataclass

from .index import CaseIndex
from .search import Hit, Selection, apply_gate, search


@dataclass(frozen=True)
class Settings:
    model: str
    header: bool
    mode: str
    k: int
    lexical_weight: float
    threshold: float
    min_lexical: float

    def passes(self, hit: Hit) -> bool:
        """Weigh meaning and wording together. The fused rank cannot show absolute relevance."""
        score = hit.dense + self.lexical_weight * hit.lexical
        if not math.isfinite(score):
            raise ValueError("Invalid relevance score")
        # Some shared wording is required, so a guess from meaning alone never passes.
        return score >= self.threshold and hit.lexical >= self.min_lexical


def retrieve(
    index: CaseIndex, collection: str, document_query: str, settings: Settings
) -> tuple[list[Hit], list[Selection], list[tuple[Hit, str]]]:
    """Search one case, apply the gate, then add related versions."""
    if (index.embedder.name, index.header) != (settings.model, settings.header):
        raise ValueError("Index was built with different settings")
    hits = search(index, collection, document_query, k=settings.k, mode=settings.mode)
    selected, excluded = apply_gate(index, collection, hits, settings.passes)
    return hits, selected, excluded


CASE_SETTINGS = Settings(
    model="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    header=False,
    mode="hybrid",
    k=3,
    lexical_weight=1.5,
    threshold=0.7379,
    min_lexical=0.04,
)
