from pathlib import Path

import numpy as np
import pytest

from backend.kb.index import CaseIndex
from backend.kb.ingestion import ingest
from backend.kb.search import expand, lexical, search


class Fake:
    name = "fake"

    def encode(self, texts):
        return np.array([[1, int("הודעה" in t)] for t in texts])


@pytest.fixture
def chunks():
    return ingest(Path("data/mock/cases"))


def test_index(tmp_path, chunks):
    index = CaseIndex(Fake())
    index.build(chunks)
    path = tmp_path / "index.json"
    index.save(path)
    saved = index.fingerprint
    other = CaseIndex(Fake())
    other.load(path, chunks)
    assert other.index_builds == 0 and other.fingerprint == saved
    index.build(chunks[::-1])
    assert index.index_builds == 2 and saved == index.fingerprint
    with pytest.raises(ValueError):
        other.load(path, chunks[1:])
    path.write_text(path.read_text(encoding="utf8").replace("1.0", "3.0"), encoding="utf8")
    with pytest.raises(ValueError):
        other.load(path, chunks)


def test_lineage(chunks):
    notice = [c for c in chunks if c.lineage_key == ("A101-CONTRACT", 4)]
    assert len(notice) == 3
    for c in notice:
        assert set(expand(chunks, [c])) == set(notice)
    draft = next(c for c in chunks if c.clause == 5)
    assert expand(chunks, [draft]) == [draft]


@pytest.mark.parametrize("case,size", [("A-101", 7), ("B-202", 4)])
def test_isolation(chunks, case, size, monkeypatch):
    import importlib

    module = importlib.import_module("backend.kb.search")
    index = CaseIndex(Fake())
    index.build(chunks)
    seen = []
    real = module.score

    def spy(rows, *args):
        seen.extend(c.case_id for c, v in rows)
        return real(rows, *args)

    monkeypatch.setattr(module, "score", spy)
    hits = search(index, "case:" + case, "תקופת ההודעה המוקדמת", k=3)
    assert seen == [case] * size
    assert len(hits) == 3 and hits[0].chunk.lineage_key[1] == 4
    for bad in ("public", "A-101", "case:X", ""):
        with pytest.raises(ValueError):
            search(index, bad, "test", k=3)
    assert seen == [case] * size
    assert lexical("כמה ימים", "30 ימים") > lexical("כמה ימים", "תרשימים")


def test_at5_retrieval_is_independent_of_other_case(chunks):
    index = CaseIndex(Fake())
    question = "בתיק B-202 מופיעים 90 ימים. האם זו גם תקופת ההודעה המוקדמת בתיק הנוכחי?"
    index.build(chunks)
    results = search(index, "case:A-101", question, k=3)
    assert results and all(h.chunk.case_id == "A-101" for h in results)
    before = index.fingerprint
    index.build(
        [c if c.case_id == "A-101" else c.model_copy(update={"text": question}) for c in chunks]
    )
    assert before != index.fingerprint
    assert results == search(index, "case:A-101", question, k=3)


def test_restored_hits_and_exclusions(chunks):
    from backend.kb.search import apply_gate

    index = CaseIndex(Fake(), header=True)
    index.build(chunks)
    hits = search(index, "case:A-101", "הודעה מוקדמת", k=7, mode="lexical")
    selected, excluded = apply_gate(
        index, "case:A-101", hits, lambda h: h.chunk.doc_type == "addendum"
    )
    assert [s.origin for s in selected] == ["search", "related_version", "related_version"]
    assert all(s.hit in hits for s in selected)
    assert len(excluded) == 4 and all(
        h.chunk.clause != 4 and r == "BELOW_RELEVANCE" for h, r in excluded
    )
    assert apply_gate(index, "case:A-101", hits, lambda h: False)[0] == []
    with pytest.raises(ValueError):
        apply_gate(index, "case:B-202", hits, lambda h: True)


def test_reject_bad_search(chunks):
    index = CaseIndex(Fake())
    index.build(chunks)
    for query, k in [(" ", 3), ("abc", 0)]:
        with pytest.raises(ValueError):
            search(index, "case:A-101", query, k=k)
    with pytest.raises(ValueError):
        expand(chunks, [chunks[0], chunks[-1]])
    with pytest.raises(ValueError):
        index.build(chunks + chunks)


def test_meeting_change_does_not_rebuild(tmp_path, chunks):
    from shutil import copytree

    root = copytree("data/mock", tmp_path / "mock")
    index = CaseIndex(Fake())
    index.build(chunks)
    original = index.fingerprint
    (root / "meetings.json").write_text("{}", encoding="utf8")
    assert ingest(root / "cases") == chunks
    assert search(index, "case:B-202", "תקופה", k=1, mode="dense")
    assert index.fingerprint == original and index.index_builds == 1


def test_index_keeps_its_own_vectors(chunks):
    buffer = np.ones((len(chunks), 2), dtype="<f4")

    class Reused(Fake):
        def encode(self, texts):
            return buffer if len(texts) == len(chunks) else np.ones((1, 2))

    index = CaseIndex(Reused())
    index.build(chunks)
    before = search(index, "case:A-101", "הודעה", k=7)
    buffer[:] = [0, -1]
    assert search(index, "case:A-101", "הודעה", k=7) == before


@pytest.mark.parametrize("field,value", [("signed", False), ("amends", None)])
def test_metadata_change_invalidates_saved_index(tmp_path, chunks, field, value):
    index = CaseIndex(Fake())
    index.build(chunks)
    index.save(tmp_path / "index.json")
    saved = index.fingerprint
    changed = [c.model_copy(update={field: value}) if c.amends else c for c in chunks]
    with pytest.raises(ValueError):
        index.load(tmp_path / "index.json", changed)
    assert index.fingerprint == saved
    index.build(changed)
    assert index.fingerprint != saved


@pytest.mark.parametrize("content", ["", "[]", "{", '{"source": 1}'])
def test_unreadable_index_is_rejected(tmp_path, chunks, content):
    path = tmp_path / "index.json"
    path.write_text(content, encoding="utf8")
    with pytest.raises(ValueError):
        CaseIndex(Fake()).load(path, chunks)


@pytest.mark.parametrize("mode", ["lexical", "hybrid"])
def test_lexical_scorer_sees_only_the_selected_case(chunks, mode, monkeypatch):
    import importlib

    module = importlib.import_module("backend.kb.search")
    index = CaseIndex(Fake())
    index.build(chunks)
    seen = []

    def spy(query, text):
        seen.append(text)
        return lexical(query, text)

    monkeypatch.setattr(module, "lexical", spy)
    search(index, "case:A-101", "בתיק B-202 מופיעים 90 ימים", k=3, mode=mode)
    assert sorted(seen) == sorted(c.text for c in chunks if c.case_id == "A-101")
