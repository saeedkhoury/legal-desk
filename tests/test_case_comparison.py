"""No scoring of either held-out dataset in automated checks."""

import json
import sys

import pytest

from evals.fixture_app import FixtureEncoder
from tools import case_comparison as comparison
from tools import retrieval_eval as ev


def test_challenge_lock_and_single_use(monkeypatch):
    # Only the deployment switch was added to the API after the experiment.
    frozen = json.loads(comparison.LOCK.read_text())
    assert set(frozen) == set(comparison.FILES)
    for path, expected in frozen.items():
        if path != "backend/main.py":
            assert ev.sha256((ev.ROOT / path).read_bytes().replace(b"\r\n", b"\n")) == expected
    result = json.loads(comparison.RESULT.read_text())
    assert result["lock"] == ev.sha256(comparison.LOCK.read_bytes().replace(b"\r\n", b"\n"))
    assert result["status"] == "complete"
    monkeypatch.setattr(sys, "argv", ["case_comparison", "challenge"])
    with pytest.raises(SystemExit, match="already scored"):
        comparison.main()


def test_signed_labels_and_balance():
    rows = comparison.challenge(ev.build(FixtureEncoder(), False))
    assert len({(r["collection"], r["document_query"]) for r in rows}) == 72
    assert all(r["document_query"].strip() for r in rows)
    assert sum(r["kind"] == "negative" for r in rows) == 24


def test_baseline_scoring_parity_on_calibration():
    index = ev.build(FixtureEncoder(), False)
    rows = ev.load_calibration()
    original = ev.measure(index, rows, comparison.CASE_SETTINGS)
    paired = comparison.score(index, rows, comparison.baseline)
    for metric in ("entry", "exit", "exit_by_case", "negatives_passed"):
        assert paired[metric] == original[metric]
    assert paired["leading"] == original["leading_topic_governs"]


def test_related_versions_do_not_inflate_seed_hit_rate():
    index = ev.build(FixtureEncoder(), False)
    question = "מהי תקופת ההודעה המוקדמת?"
    hits, selected, excluded = comparison.baseline(index, "case:A-101", question)
    assert selected
    from dataclasses import replace

    related = [replace(s, origin="related_version") for s in selected]
    result = comparison.score(
        index,
        [
            {
                "kind": "positive",
                "collection": "case:A-101",
                "document_query": question,
                "relevant": [selected[0].chunk.chunk_id],
                "governing": None,
            }
        ],
        lambda *_: (hits, related, excluded),
    )
    assert result["exit"] == [0, 1]


def test_runtime_preserves_case_boundaries_and_lineage():
    index = ev.build(FixtureEncoder(), False)
    for case, count in (("case:A-101", 3), ("case:B-202", 1)):
        hits, selected, excluded = comparison.retrieve_case(
            index, case, "מהי תקופת ההודעה המוקדמת?"
        )
        assert 1 <= len(hits) <= 3
        assert all(h.chunk.collection == case for h in hits)
        assert all(s.chunk.collection == case for s in selected)
        assert all(h.chunk.collection == case for h, _ in excluded)
        assert len([s for s in selected if "המוקדמת" in s.chunk.text]) == count


def test_calibration_abstentions():
    index = ev.build(FixtureEncoder(), False)
    for row in ev.load_calibration():
        if row["kind"] in {"partial", "negative"}:
            _, selected, _ = comparison.retrieve_case(
                index, row["collection"], row["document_query"]
            )
            assert not selected, row["id"]


@pytest.mark.parametrize("flag,expected", [(None, False), ("0", False), ("1", True)])
def test_opt_in(monkeypatch, flag, expected):
    from backend import main

    name = "LEGAL_DESK_EXPERIMENTAL_RETRIEVAL"
    if flag is None:
        monkeypatch.delenv(name, raising=False)
    else:
        monkeypatch.setenv(name, flag)
    service = main.Service(FixtureEncoder())
    calls = []

    def record(*args):
        calls.append(args[1])
        return comparison.retrieve_case(*args)

    monkeypatch.setattr(main, "retrieve_case", record)
    service.documents("case:A-101", "מהי תקופת ההודעה המוקדמת?", "EVIDENCE_ONLY")
    assert calls == (["case:A-101"] if expected else [])


def test_deduplication_excludes_repeated_wording():
    rows = [
        {"collection": "case:A-101", "document_query": q}
        for q in ("בדיקת כפל ניסוח ייחודית?", "בדיקת   כפל ניסוח ייחודית!")
    ]
    assert comparison.novel_rows(rows) == rows[:1]
