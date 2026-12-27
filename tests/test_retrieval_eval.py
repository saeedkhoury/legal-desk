"""T-12: the relevance gate, the calibration-only loader and the single holdout run."""

import json
from pathlib import Path

import numpy as np
import pytest

from backend.kb.index import CaseIndex
from backend.kb.ingestion import ingest
from backend.kb.relevance import CASE_SETTINGS, Settings, retrieve
from backend.kb.search import Hit
from tools import retrieval_eval as ev


class Fake:
    """Notice questions match notice clauses. Everything else is unrelated."""

    name = "fake"

    def encode(self, texts):
        return np.array([[1.0, 0.0] if "ההודעה המוקדמת" in t else [0.0, 1.0] for t in texts])


@pytest.fixture
def index():
    index = CaseIndex(Fake())
    index.build(ingest(Path("data/mock/cases")))
    return index


SETTINGS = Settings(
    model="fake",
    header=False,
    mode="hybrid",
    k=3,
    lexical_weight=1.0,
    threshold=0.9,
    min_lexical=0.1,
)


def hit(chunk, dense, lexical):
    return Hit(chunk, dense, lexical, 0.0)


def row(**changes):
    base = {
        "id": "X",
        "collection": "case:A-101",
        "document_query": "מהי תקופת ההודעה המוקדמת?",
        "kind": "conflict",
        "relevant": ["A101-ADDENDUM:p1:c2"],
        "governing": "A101-ADDENDUM:p1:c2",
        "expected_status": "FOUND_CONFLICT_RESOLVED",
        "split": "calibration",
    }
    return {**base, **changes}


def test_gate_combines_both_scores_and_includes_the_boundary(index):
    chunk = index.rows("case:A-101")[0][0]
    assert SETTINGS.passes(hit(chunk, 0.5, 0.4))
    assert not SETTINGS.passes(hit(chunk, 0.5, 0.39))
    assert SETTINGS.passes(hit(chunk, 0.9, 0.1))
    assert not SETTINGS.passes(hit(chunk, 1.0, 0.09)), "meaning alone is not enough"


@pytest.mark.parametrize("bad", [float("nan"), float("inf")])
def test_gate_rejects_broken_scores(index, bad):
    with pytest.raises(ValueError):
        SETTINGS.passes(hit(index.rows("case:A-101")[0][0], bad, 0.1))


def test_retrieve_returns_the_whole_notice_group_or_nothing(index):
    retrieved, selected, excluded = retrieve(
        index, "case:A-101", "מהי תקופת ההודעה המוקדמת?", SETTINGS
    )
    assert len(retrieved) == 3 and not excluded
    assert {s.chunk.doc_id for s in selected} == {
        "A101-CONTRACT",
        "A101-ADDENDUM",
        "A101-DRAFT-OLD",
    }
    strict = Settings(**{**SETTINGS.__dict__, "threshold": 9.0})
    retrieved, selected, excluded = retrieve(index, "case:A-101", "רכב צמוד", strict)
    assert selected == [] and len(excluded) == len(retrieved) == 3


def test_retrieve_rejects_an_index_built_with_other_settings(index):
    for field, value in (("model", "other"), ("header", True)):
        with pytest.raises(ValueError, match="settings"):
            retrieve(index, "case:A-101", "שאלה", Settings(**{**SETTINGS.__dict__, field: value}))


def test_calibration_loader_never_returns_holdout():
    rows = ev.load_calibration()
    assert len(rows) == 44 and {r["split"] for r in rows} == {"calibration"}


def test_loader_rejects_a_changed_dataset(tmp_path):
    path = tmp_path / "cases.jsonl"
    path.write_bytes(ev.CASES.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="dataset"):
        ev.load_calibration(path)


def test_metrics_count_entry_exit_and_negatives(index):
    rows = [
        row(),
        row(relevant=["A101-CONTRACT:p1:c1"], governing="A101-CONTRACT:p1:c1", kind="positive"),
        row(
            document_query="רכב צמוד",
            kind="negative",
            relevant=[],
            governing=None,
            expected_status="NOT_FOUND",
        ),
    ]
    loose = Settings(**{**SETTINGS.__dict__, "min_lexical": 0.0})
    result = ev.measure(index, rows, loose)
    assert result["entry"] == [1, 2] and result["exit"] == [1, 2]
    assert result["negatives_passed"] == [1, 1]  # The fake embeds this query like most clauses.
    strict = Settings(**{**SETTINGS.__dict__, "threshold": 9.0})
    result = ev.measure(index, rows, strict)
    assert result["entry"] == [1, 2] and result["exit"] == [0, 2]
    assert result["negatives_passed"] == [0, 1]


def test_draft_only_rows_count_towards_status_only(index):
    draft = row(
        kind="draft_only",
        relevant=["A101-DRAFT-OLD:p2:c5"],
        governing=None,
        expected_status="NOT_FOUND",
        document_query="מהם מסמכי הדרכה לפי הנוסח המוצע?",
    )
    result = ev.measure(index, [draft], SETTINGS)
    assert result["entry"] == result["exit"] == result["negatives_passed"] == [0, 0]
    assert result["expected_status"][1] == 1


def test_aggregates_never_name_a_row(index):
    text = json.dumps(ev.measure(index, [row(id="SECRET-ID")], SETTINGS), ensure_ascii=False)
    assert "SECRET-ID" not in text and "תקופת" not in text and "A101" not in text


def test_lineage_is_complete_from_every_member(index):
    assert ev.lineage(index) == [11, 11]


def test_frozen_file_matches_the_running_settings():
    frozen = json.loads(ev.FROZEN.read_text(encoding="utf8"))
    assert frozen["settings"] == CASE_SETTINGS.__dict__
    assert frozen["dataset_sha256"] == ev.DATASET_SHA256
    assert frozen["freeze_sha256"] == ev.seal(frozen)


def test_holdout_result_belongs_to_the_frozen_settings():
    frozen = json.loads(ev.FROZEN.read_text(encoding="utf8"))
    result = json.loads(ev.HOLDOUT.read_text(encoding="utf8"))
    assert result["freeze_sha256"] == frozen["freeze_sha256"]
    assert result["status"] == "complete"


def test_holdout_refuses_a_second_run(tmp_path, monkeypatch):
    done = tmp_path / "holdout.json"
    done.write_text("{}", encoding="utf8")
    monkeypatch.setattr(ev, "HOLDOUT", done)
    monkeypatch.setattr(ev, "_read", lambda *a: pytest.fail("holdout was read"))
    with pytest.raises(SystemExit, match="already"):
        ev.run_holdout()


def test_holdout_refuses_changed_settings(tmp_path, monkeypatch):
    frozen = json.loads(ev.FROZEN.read_text(encoding="utf8"))
    frozen["settings"]["threshold"] += 0.01
    path = tmp_path / "frozen.json"
    path.write_text(json.dumps(frozen), encoding="utf8")
    monkeypatch.setattr(ev, "FROZEN", path)
    monkeypatch.setattr(ev, "HOLDOUT", tmp_path / "holdout.json")
    monkeypatch.setattr(ev, "_read", lambda *a: pytest.fail("holdout was read"))
    with pytest.raises(SystemExit, match="[Ff]rozen"):
        ev.run_holdout()
    assert not (tmp_path / "holdout.json").exists()


@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    """Fake model, temporary records and calibration rows in place of the holdout."""
    monkeypatch.setattr(ev, "LocalEmbedder", lambda name: Fake())
    monkeypatch.setattr(ev, "CASE_SETTINGS", SETTINGS)
    monkeypatch.setattr(ev, "model_files", lambda embedder: {"model.onnx": "0"})
    monkeypatch.setattr(ev, "FROZEN", tmp_path / "frozen.json")
    monkeypatch.setattr(ev, "HOLDOUT", tmp_path / "holdout.json")
    calibration = ev.load_calibration()
    splits = []
    monkeypatch.setattr(ev, "_read", lambda split, path=None: splits.append(split) or calibration)
    return splits


def test_calibrate_reads_only_calibration_rows(sandbox, capsys):
    ev.calibrate("fake")
    lines = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert len(lines) == 7 and set(sandbox) == {"calibration"}
    assert {(x["header"], x["mode"]) for x in lines[1:]} == {
        (h, m) for h in (False, True) for m in ("dense", "hybrid", "lexical")
    }


def test_holdout_runs_once_after_a_freeze(sandbox):
    ev.freeze()
    assert set(sandbox) == {"calibration"}
    ev.run_holdout()
    assert sandbox.count("holdout") == 1
    result = json.loads(ev.HOLDOUT.read_text(encoding="utf8"))
    assert result["status"] == "complete" and "A101-" not in json.dumps(result)
    for command in (ev.run_holdout, ev.freeze):
        with pytest.raises(SystemExit, match="already"):
            command()
    assert sandbox.count("holdout") == 1


def test_a_crash_still_uses_up_the_holdout(sandbox, monkeypatch):
    ev.freeze()

    def crash(*args):
        raise RuntimeError("stopped")

    monkeypatch.setattr(ev, "measure", crash)
    with pytest.raises(RuntimeError):
        ev.run_holdout()
    with pytest.raises(SystemExit, match="already"):
        ev.run_holdout()


def test_holdout_refuses_another_model_file(sandbox, monkeypatch):
    ev.freeze()
    monkeypatch.setattr(ev, "model_files", lambda embedder: {"model.onnx": "1"})
    with pytest.raises(SystemExit, match="model"):
        ev.run_holdout()
    assert "holdout" not in sandbox and not ev.HOLDOUT.exists()
