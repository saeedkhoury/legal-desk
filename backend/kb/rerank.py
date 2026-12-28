"""Rerank only the selected case. Keep version resolution downstream of the top three."""

import math
from dataclasses import replace

from . import intent_search as intent
from .bge import BGEReranker
from .index import CaseIndex
from .search import Hit, Selection, apply_gate, search

# Raw logits, not probabilities. See the preregistered calibration procedure.
FLOOR = -3.25
MAX_GAP = 2.0

# These constraints aren't described anywhere in the synthetic contracts.
# Topical similarity alone is especially misleading when a question asks about them.
UNSUPPORTED = intent.words(
    r"תגמול|מסים|מיסוי|רכב|נסיעות|הטבות|ביטוח|דלק|השתלמות|תחרות|שיפוט|משפט|בוררות"
    r"|מגבלה כספית|רישיו[ןנ]|תוקף ה?הסמכ|ביטול|לבטל|פקיע|פוקע|מחדש|חידוש|תדירות"
    r"|השבתה|תקלה|אינה זמינה|לא זמי[נן]|סודיות|קניין|זכויות יוצרים|חתימה אלקטרונית"
)
DEADLINE = intent.words(r"תוך כמה|תוך איזה|תאריך|נכנס לתוקף|ממתי|מאיזה מועד|באיזה מועד|שנים|שעות")
RETENTION = intent.words(r"לכמה זמן|כמה זמן (?:\w+ ){0,3}(?:לשמור|שומר|נשמר|להחזיק|לשמר)")


def permits(text: str, passage: str) -> bool:
    """Reject requests about missing constraints even when a passage mentions the subject."""
    if intent.any_of(
        text,
        intent.MONEY,
        intent.CONDITION,
        intent.SANCTION,
        intent.SURVEILLANCE,
        intent.COUNTING,
        UNSUPPORTED,
        DEADLINE,
        RETENTION,
    ):
        return False
    for topic in intent.TOPICS:
        if topic.covers.search(passage) and intent.any_of(text, *topic.blocked):
            return False
    return True


def retrieve_reranked(
    index: CaseIndex, collection: str, question: str, model: BGEReranker
) -> tuple[list[Hit], list[Selection], list[tuple[Hit, str]]]:
    # The current collections contain four to seven clauses. Hybrid ranking breaks ties.
    candidates = search(index, collection, question, k=len(index.rows(collection)))
    logits = model.scores(question, [h.chunk.text for h in candidates])
    if len(logits) != len(candidates) or not all(math.isfinite(v) for v in logits):
        raise ValueError("Invalid reranker scores")
    ranked = [replace(h, fused=value) for h, value in zip(candidates, logits, strict=True)]
    hits = sorted(ranked, key=lambda h: -h.fused)[:3]
    text = intent.in_scope(intent.normalize(question), hits[0].chunk.case_id.casefold())
    floor = max(FLOOR, hits[0].fused - MAX_GAP)

    def passes(hit: Hit) -> bool:
        return bool(text) and hit.fused >= floor and permits(text, intent.normalize(hit.chunk.text))

    selected, excluded = apply_gate(index, collection, hits, passes)
    return hits, selected, excluded
