"""T-40 with real ingestion and expansion, independent of model and calibration."""

from itertools import permutations
from pathlib import Path
from types import SimpleNamespace

import pytest

from backend.kb.ingestion import ingest
from backend.kb.resolver import ResolutionError, resolve
from backend.kb.search import Hit, apply_gate, expand

A = "case:A-101"
B = "case:B-202"
ALL = ingest(Path("data/mock/cases"))
CASE = tuple(c for c in ALL if c.collection == A)
BASE, ADD, DRAFT, ONLY = (
    next(c for c in CASE if c.chunk_id == name)
    for name in (
        "A101-CONTRACT:p2:c4",
        "A101-ADDENDUM:p1:c2",
        "A101-DRAFT-OLD:p2:c4",
        "A101-DRAFT-OLD:p2:c5",
    )
)


@pytest.mark.parametrize("seed", [DRAFT, BASE, ADD])
def test_notice_from_each_seed(seed):
    result = resolve(A, expand(ALL, [seed]), CASE)
    assert result.status == "FOUND_CONFLICT_RESOLVED"
    assert result.leading.governing == ADD
    assert result.leading.basis == "SIGNED_AMENDMENT"
    assert "45" in result.leading.governing.text
    assert [(e.chunk, e.reason) for e in result.leading.excluded] == [
        (BASE, "SUPERSEDED"),
        (DRAFT, "UNSIGNED_EXCLUDED"),
    ]


@pytest.mark.parametrize("seed", [c for c in ALL if c not in (BASE, DRAFT, ADD, ONLY)])
def test_singletons(seed):
    inventory = [c for c in ALL if c.collection == seed.collection]
    result = resolve(seed.collection, expand(ALL, [seed]), inventory)
    assert result.status == "FOUND"
    assert result.leading.basis == "SIGNED_BASE"
    assert result.leading.governing == seed
    assert result.leading.excluded == ()
    if seed.collection == B and seed.clause == 4:
        assert "90" in seed.text


def test_order_versions_and_wording_do_not_decide():
    members = [
        BASE.model_copy(update={"version": 100}),
        DRAFT.model_copy(update={"version": 99}),
        ADD.model_copy(update={"version": 0, "text": "changed"}),
    ]
    for order in permutations(members):
        assert resolve(A, order, order).leading.governing == members[2]


def test_unsigned_amendment():
    unsigned = ADD.model_copy(update={"signed": False})
    result = resolve(A, [unsigned, BASE], [unsigned, BASE])
    assert result.leading.governing == BASE
    assert result.leading.excluded[0].reason == "UNSIGNED_EXCLUDED"


def test_no_survivors():
    result = resolve(A, [], CASE)
    assert result.leading is None and result.status == "NOT_FOUND"


@pytest.mark.parametrize(
    "seeds,status",
    [([ONLY], "NOT_FOUND"), ([ONLY, ADD], "NOT_FOUND"), ([ADD, ONLY], "FOUND_CONFLICT_RESOLVED")],
)
def test_draft_only_is_independent(seeds, status):
    selected = expand(ALL, seeds)
    before = selected.copy()
    result = resolve(A, selected, CASE)
    assert result == resolve(A, selected, CASE) and selected == before
    assert result.status == status
    group = next(g for g in result.groups if g.key == ONLY.lineage_key)
    assert group.governing is None
    assert [(e.chunk, e.reason) for e in group.excluded] == [(ONLY, "UNSIGNED_ONLY")]


def test_restored_version_keeps_original_hit_and_final_reason():
    index = SimpleNamespace(rows=lambda collection: [(c, None) for c in CASE])
    hits = [Hit(c, score, 0, score) for c, score in [(DRAFT, 1), (BASE, 0.3), (ONLY, 0.2)]]
    selected, rejected = apply_gate(index, A, hits, lambda h: h.fused > 0.5)
    assert rejected == [(hits[2], "BELOW_RELEVANCE")]
    restored = next(s for s in selected if s.chunk == BASE)
    assert restored.origin == "related_version" and restored.hit == hits[1]
    assert next(s for s in selected if s.chunk == ADD).hit is None
    result = resolve(A, [s.chunk for s in selected], CASE)
    assert result.leading.governing == ADD
    assert result.leading.excluded[0].reason == "SUPERSEDED"


@pytest.mark.parametrize(
    "scope,selected,inventory,code",
    [
        ("public", [], CASE, "SCOPE_MISMATCH"),
        (A, [], ALL, "SCOPE_MISMATCH"),
        (A, [next(c for c in ALL if c.collection == B)], CASE, "SCOPE_MISMATCH"),
        (A, [ONLY, ONLY], CASE, "SCOPE_MISMATCH"),
        (A, [], (*CASE, ADD), "SCOPE_MISMATCH"),
        (A, [ONLY.model_copy(update={"signed": True})], CASE, "SCOPE_MISMATCH"),
        (A, [BASE], CASE, "INCOMPLETE_GROUP"),
        (A, [ADD], [ADD], "TARGET_NOT_SIGNED"),
    ],
)
def test_bad_selection(scope, selected, inventory, code):
    with pytest.raises(ResolutionError, match=code):
        resolve(scope, selected, inventory)


@pytest.mark.parametrize(
    "invalid",
    [
        DRAFT.model_copy(update={"signed": True}),
        ADD.model_copy(update={"doc_id": "OTHER"}),
        ADD.model_copy(update={"doc_id": BASE.doc_id}),
        BASE.model_copy(update={"page": 3}),
    ],
)
def test_ambiguous_authority(invalid):
    members = [BASE, ADD, invalid]
    with pytest.raises(ResolutionError, match="AMBIGUOUS_AUTHORITY"):
        resolve(A, members, members)
