"""Hybrid gate: intent_search selections first, then a careful compositional fallback.

The raw top three hits from search are always returned unchanged. When intent_search selects any
passage, its selection is kept as is. When it recognizes a topic but no retrieved passage covers
it, the gate abstains. Only when no topic is recognized does a broader reading apply. That reading
requires a subject facet shared by the question and the passage, a predicate facet in the
question, the topic's safety blockers to be absent, and the calibrated numeric score to clear a
relaxed threshold. Overlap in wording is never enough on its own.
"""

from .index import CaseIndex
from .intent_search import (
    ACCESS,
    ACCESS_NOUN,
    ADVANCE,
    AMENDMENT,
    CHANNEL,
    CONDITION,
    CONTRACT_WORD,
    DAY_COUNT,
    DEFINE,
    DOCUMENTS,
    DURATION,
    EARLY_NOTICE,
    EMPLOYER_GIVES,
    ENDING,
    FOR_THE_JOB,
    MATERIALS,
    MEDIUM,
    MESSAGE,
    OTHER_ACCESS,
    OUTSIDER,
    PERSONAL,
    PROOF,
    RECORDED,
    RECORDS,
    REGISTERED,
    SEND,
    SHARE,
    STORE,
    TEAM,
    TOPICS,
    TRAINING,
    VALIDITY,
    Topic,
    any_of,
    asks_period,
    in_scope,
    matching,
    normalize,
    other_notice_subject,
    questions,
    words,
)
from .intent_search import retrieve_case as strict_retrieve
from .relevance import CASE_SETTINGS
from .search import Hit, Selection, apply_gate

RELAX = 0.12  # Allowed shortfall from the calibrated threshold when the semantics are explicit.
SUBJECTS = (MATERIALS, RECORDS, TRAINING)

# Secondary vocabulary for paraphrases. The fallback also requires numerical support.
CLASSIFY = words(
    r"סוג|סיווג|מסווג|לסווג|מכוסה|מכסה|מופיע|נמנה|איזה|אילו|על מה|מה נכנס|רשימה|רשימת|קטגור|מתייחס|שם"
)
PERMISSION = words(r"מותר|רשאי|אסור|איסור|אישור|רשות|מאשר|לאשר|אישר|הסכמה|היתר")
DELIVERY = words(
    r"כתובת|נמען|מען|למי|תקין|תקינה|מספיק|מספיקה|הוכח|אסמכת|מאשר|קבלה|הגיע|מסר|צדדים|לשמור|לשמר|במה|איך|כיצד"
)
TENURE = words(r"פרק|טווח|מרווח|זמן|ימים|תקופה|מועד|מתי|אורך|משך")
# Facets per topic: (subject patterns, predicate patterns, the topic's own subject or None).
FACETS = {
    "materials definition": (
        (MATERIALS,),
        (DEFINE, FOR_THE_JOB, EMPLOYER_GIVES, CLASSIFY),
        MATERIALS,
    ),
    "records definition": ((RECORDS,), (DEFINE, RECORDED, CLASSIFY), RECORDS),
    "training definition": ((TRAINING,), (DEFINE,), TRAINING),
    "materials handling": ((MATERIALS, DOCUMENTS), (STORE, SHARE, OUTSIDER, PERMISSION), MATERIALS),
    "records access": (
        (RECORDS, TEAM, DOCUMENTS),
        (ACCESS, ACCESS_NOUN, SHARE, PERMISSION),
        RECORDS,
    ),
    "message delivery": ((MESSAGE, SEND, REGISTERED), (CHANNEL, MEDIUM, PROOF, DELIVERY), None),
    "notice period": (
        (EARLY_NOTICE, ENDING, DAY_COUNT),
        (DURATION, ADVANCE, VALIDITY, TENURE),
        None,
    ),
    "amendment": ((AMENDMENT,), (CONTRACT_WORD, VALIDITY), None),
}


def topic_of(text: str) -> Topic | None:
    """Infer which topic a passage covers from its own wording."""
    return next((t for t in TOPICS if t.covers.search(text)), None)


def foreign_subject(q: str, own) -> bool:
    """The question names another defined subject and not this topic's own subject."""
    if own is None:
        return False
    others = [s for s in SUBJECTS if s is not own]
    return not own.search(TRAINING.sub(" ", q) if own is MATERIALS else q) and any_of(q, *others)


def guarded(topic: Topic, q: str) -> bool:
    """Topic specific exclusions that mirror the strict intent rules."""
    if topic.name == "notice period":
        return other_notice_subject(q)
    if topic.name == "message delivery":
        return (asks_period(q) and not MEDIUM.search(q)) or (
            MATERIALS.search(q) is not None and not REGISTERED.search(q)
        )
    if topic.name == "records access":
        return bool(OTHER_ACCESS.search(q)) and not RECORDS.search(q)
    return False


def composes(topic: Topic, q: str, passage: str) -> bool:
    """Require a subject shared with the passage and a predicate asked by the question."""
    subjects, predicates, own = FACETS[topic.name]
    shared = any(p.search(q) and p.search(passage) for p in subjects)
    return (
        shared and any_of(q, *predicates) and not foreign_subject(q, own) and not guarded(topic, q)
    )


def numeric(hit: Hit) -> bool:
    s = CASE_SETTINGS
    score = hit.dense + s.lexical_weight * hit.lexical
    return score >= s.threshold - RELAX and hit.lexical >= s.min_lexical


def broad_accept(hit: Hit, scoped: str) -> bool:
    passage = normalize(hit.chunk.text)
    topic = topic_of(passage)
    if topic is None or not numeric(hit):
        return False
    for question, context in questions(scoped):
        if any_of(context, CONDITION, PERSONAL, *topic.blocked):
            continue
        if composes(topic, question, passage):
            return True
    return False


def retrieve_case(
    index: CaseIndex, collection: str, question: str
) -> tuple[list[Hit], list[Selection], list[tuple[Hit, str]]]:
    """Search one case, keep the raw top three, gate by intent, then broaden with care."""
    hits, selected, excluded = strict_retrieve(index, collection, question)
    if selected or not hits:
        return hits, selected, excluded
    scoped = in_scope(normalize(question), hits[0].chunk.case_id.casefold())
    if scoped and not matching(scoped):
        selected, excluded = apply_gate(index, collection, hits, lambda h: broad_accept(h, scoped))
    return hits, selected, excluded
