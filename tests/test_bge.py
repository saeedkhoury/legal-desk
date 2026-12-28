"""BGE checks without downloads, cloud calls or replaying spent questions."""

import json
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np
import pytest

from backend import main
from backend.kb import bge, bge_files, contextual
from backend.kb.rerank import retrieve_reranked
from backend.kb.search import search
from evals.fixture_app import FixtureEncoder
from tools import anchor_evaluation as anchor
from tools import bge_evaluation as experiment
from tools import context_evaluation as second
from tools import fields_evaluation as fields
from tools import guard_evaluation as guard
from tools import retrieval_eval as ev
from tools import semantic_evaluation as semantic
from tools import support_evaluation as support

QUESTION = "מהי תקופת ההודעה המוקדמת?"


@pytest.fixture
def index():
    return ev.build(FixtureEncoder(), False)


def test_rerank_scoped_top_three_and_restore(index):
    scope = "case:A-101"
    original = search(index, scope, QUESTION, k=7)

    def scores(question, texts):
        assert question == QUESTION
        assert texts == [h.chunk.text for h in original]
        assert all(h.chunk.collection == scope for h in original)
        return [5 if "60" in t else -6 for t in texts]

    hits, selected, excluded = retrieve_reranked(
        index, scope, QUESTION, SimpleNamespace(scores=scores)
    )
    assert len(hits) == 3 and hits[0].fused == 5 and "60" in hits[0].chunk.text
    assert {s.chunk.doc_type for s in selected} == {"draft", "contract", "addendum"}
    assert [s.origin for s in selected].count("search") == 1
    assert all(h.chunk not in {s.chunk for s in selected} for h, _ in excluded)


@pytest.mark.parametrize("values", [[0], [0, 1, 2, float("nan")], [float("inf")] * 4])
def test_bad_scores(index, values):
    with pytest.raises(ValueError, match="Invalid reranker"):
        retrieve_reranked(index, "case:B-202", QUESTION, Mock(scores=Mock(return_value=values)))


@pytest.mark.parametrize(
    ("query", "values"),
    [
        (QUESTION, [-4] * 4),
        ("מהו סכום התשלום החודשי?", [10] * 4),
        ("מהי תקופת ההודעה המוקדמת בתיק A-101?", [10] * 4),
    ],
)
def test_abstain(index, query, values):
    hits, selected, excluded = retrieve_reranked(
        index, "case:B-202", query, Mock(scores=Mock(return_value=values))
    )
    assert not selected and len(hits) == len(excluded) == 3


def test_signature_and_logits(monkeypatch, tmp_path):
    for name in (bge.MODEL_FILE, bge.TOKENIZER_FILE):
        (tmp_path / name).touch()
    tokenizer = Mock()
    tokenizer.encode.return_value = SimpleNamespace(ids=[0, 1], attention_mask=[1, 1])
    session = Mock()
    session.get_inputs.return_value = [SimpleNamespace(name=n) for n in bge.INPUTS]
    session.get_outputs.return_value = [SimpleNamespace(name=bge.OUTPUT)]
    monkeypatch.setattr(bge, "Tokenizer", Mock(from_file=Mock(return_value=tokenizer)))
    monkeypatch.setattr(bge.ort, "InferenceSession", Mock(return_value=session))
    model = bge.BGEReranker(tmp_path)
    session.run.side_effect = [[np.array([[v]])] for v in (1.0, -4.0, np.nan)]
    assert model.scores(QUESTION, ["א", "ב"]) == [1.0, -4.0]
    with pytest.raises(ValueError, match="finite"):
        model.scores(QUESTION, ["ג"])
    with pytest.raises(ValueError):
        model.scores("", ["א"])


def test_offline_verification(monkeypatch, tmp_path):
    monkeypatch.setattr(bge_files, "FOLDER", tmp_path)
    monkeypatch.setattr(bge_files, "FILES", {"test": (3, ev.sha256(b"abc"))})
    with pytest.raises(RuntimeError):
        bge_files.verified_folder()
    (tmp_path / "test").write_bytes(b"bad")
    with pytest.raises(RuntimeError):
        bge_files.verified_folder()
    (tmp_path / "test").write_bytes(b"abc")
    assert bge_files.verified_folder() == tmp_path


def test_switch_is_explicit_and_public_is_separate(monkeypatch):
    monkeypatch.delenv("LEGAL_DESK_EXPERIMENTAL_RETRIEVAL", raising=False)
    monkeypatch.delenv("LEGAL_DESK_BGE", raising=False)
    monkeypatch.setattr(main, "verified_folder", lambda: None)
    scorer = Mock()
    monkeypatch.setattr(main, "BGEReranker", lambda _: scorer)
    assert main.Service(FixtureEncoder()).reranker is None
    monkeypatch.setenv("LEGAL_DESK_BGE", "1")
    service = main.Service(FixtureEncoder())
    assert service.reranker is scorer
    service.documents("public", QUESTION, "EVIDENCE_ONLY")
    scorer.scores.assert_not_called()
    monkeypatch.setenv("LEGAL_DESK_EXPERIMENTAL_RETRIEVAL", "1")
    with pytest.raises(ValueError):
        main.Service(FixtureEncoder())


@pytest.mark.parametrize("study", [experiment, second, guard, support, semantic, anchor, fields])
def test_result_is_sealed_and_cannot_replay(monkeypatch, index, study):
    result = json.loads(study.RESULT.read_text())
    for path, digest in json.loads(study.LOCK.read_text()).items():
        if study is not fields and path == "backend/main.py":
            continue  # The latest lock covers the evolving mode selector.
        source = (ev.ROOT / path).read_bytes().replace(b"\r\n", b"\n")
        if study in (experiment, second) and path == "backend/kb/bge.py":
            # Recover the exact evaluated bytes across the scanner-related attribute rename.
            source = source.replace(b"self.encoder", b"self.tokenizer")
        assert ev.sha256(source) == digest
    assert result["status"] == "complete"
    assert result["data"] == ev.sha256(study.DATA.read_bytes().replace(b"\r\n", b"\n"))
    assert result["lock"] == ev.sha256(study.LOCK.read_bytes().replace(b"\r\n", b"\n"))
    rows = study.load(index)
    assert len(rows) == {fields: 128, anchor: 128, semantic: 128, support: 128, guard: 112}.get(
        study, 96
    )
    if study in (support, semantic, anchor, fields):
        fresh = study.novel(rows)
        methods = {
            support: ("guarded", "verified"),
            semantic: ("guarded", "semantic"),
            anchor: ("guarded", "semantic", "anchored"),
            fields: ("guarded", "fields"),
        }
        for method in methods[study]:
            report = result[method]
            assert len(report["false_admission_lines"]) == report["fresh"]["negatives_passed"][0]
            for case in ("case:A-101", "case:B-202"):
                subset = [r for r in fresh if r["collection"] == case]
                scores = report["by_case"][case]
                assert scores["exit"][1] == sum(r["kind"] == "positive" for r in subset) >= 30
                assert (
                    scores["negatives_passed"][1]
                    == sum(r["kind"] == "negative" for r in subset)
                    >= 18
                )
    if study is guard:
        fresh = study.novel(rows)
        for kind, minimum in [("positive", 48), ("negative", 36)]:
            assert sum(r["kind"] == kind for r in fresh) >= minimum
        for method in ("context", "guarded"):
            assert result[method]["fresh"]["exit"][1] == sum(r["kind"] == "positive" for r in fresh)
            assert result[method]["fresh"]["negatives_passed"][1] == sum(
                r["kind"] == "negative" for r in fresh
            )
    monkeypatch.setattr(sys, "argv", ["bge_evaluation", "challenge"])
    with pytest.raises(SystemExit, match="Already run"):
        study.main()


@pytest.mark.parametrize("outside", [2, 6])
def test_topic_descriptions_are_never_evidence(index, outside):
    collection = "case:B-202"
    corpus = [c for c, _ in index.rows(collection)]

    def scores(query, passages):
        assert len(passages) == len(corpus) + 1
        assert passages[-1] == contextual.SCOPE["topics"]["B-202:outside"]
        return [5.0] * len(corpus) + [outside]

    hits, selected, excluded = contextual.retrieve_contextual(
        index, collection, QUESTION, SimpleNamespace(scores=scores)
    )
    assert bool(selected) == (outside == 2)
    assert all(h.chunk in corpus for h in hits + selected)
    assert all(h.chunk in corpus for h, _ in excluded)


def test_scope_rejects_changed_source(index, monkeypatch):
    monkeypatch.setitem(contextual.SCOPE, "source_hashes", {})
    with pytest.raises(ValueError, match="changed source"):
        contextual.retrieve_contextual(index, "case:A-101", QUESTION, Mock())
