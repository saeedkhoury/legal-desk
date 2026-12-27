"""T-51: the case evaluation set is well formed, labelled against the corpus and split safely."""

import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "evals" / "cases.jsonl"
CORPUS = ROOT / "data" / "mock" / "cases"
SPEC = (ROOT / "spec.md").read_text(encoding="utf-8")

FIELDS = {
    "id",
    "group_id",
    "collection",
    "question",
    "document_query",
    "kind",
    "asks_meeting",
    "expected_status",
    "relevant",
    "governing",
    "excluded",
    "split",
    "origin",
    "labelled_by",
    "checked_by",
}
KINDS = {"positive", "conflict", "negative", "partial", "draft_only"}
STATUS = {
    "positive": "FOUND",
    "conflict": "FOUND_CONFLICT_RESOLVED",
    "negative": "NOT_FOUND",
    "partial": "NOT_FOUND",
    "draft_only": "NOT_FOUND",
}
REASONS = {"BELOW_RELEVANCE", "SUPERSEDED", "UNSIGNED_EXCLUDED", "UNSIGNED_ONLY"}
EXPECTED_COUNTS = {
    ("case:A-101", "positive"): 14,
    ("case:A-101", "conflict"): 6,
    ("case:A-101", "draft_only"): 2,
    ("case:A-101", "negative"): 10,
    ("case:A-101", "partial"): 1,
    ("case:B-202", "positive"): 20,
    ("case:B-202", "negative"): 10,
    ("case:B-202", "partial"): 1,
}
AT1 = "מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח?"
AT4 = "מהם תנאי התשלום בהסכם?"
AT5 = "בתיק B-202 מופיעים 90 ימים. האם זו גם תקופת ההודעה המוקדמת בתיק הנוכחי?"
R1 = "מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח?"


def load_rows():
    lines = CASES.read_text(encoding="utf-8").splitlines()
    assert all(line.strip() for line in lines), "no blank lines"
    return [json.loads(line) for line in lines]


def load_corpus():
    """chunk_id -> (case_id, signed), read from the mock documents."""
    chunks = {}
    for path in CORPUS.glob("*/*.md"):
        text = path.read_text(encoding="utf-8")
        meta = dict(re.findall(r"^(case_id|doc_id|signed): (\S+)$", text, re.MULTILINE))
        page = None
        for line in text.splitlines():
            if found := re.match(r"<!-- page: (\d+) -->$", line):
                page = found[1]
            elif found := re.match(r"### סעיף (\d+)$", line):
                chunk = f"{meta['doc_id']}:p{page}:c{found[1]}"
                chunks[chunk] = (meta["case_id"], meta["signed"] == "true")
    return chunks


ROWS = load_rows()
CHUNKS = load_corpus()


def by_origin(collection, origin):
    return [r for r in ROWS if r["collection"] == collection and r["origin"] == origin]


def test_corpus_is_present():
    assert len(CHUNKS) == 11


@pytest.mark.parametrize("row", ROWS, ids=lambda r: r["id"])
def test_row_shape(row):
    assert set(row) == FIELDS
    assert row["kind"] in KINDS
    assert row["collection"] in ("case:A-101", "case:B-202")
    assert row["split"] in ("calibration", "holdout")
    assert row["expected_status"] == STATUS[row["kind"]]
    assert isinstance(row["asks_meeting"], bool)
    assert 0 < len(row["question"]) <= 500
    assert row["question"] == row["question"].strip()
    assert row["document_query"]
    assert len(row["document_query"]) <= len(row["question"])
    if not row["asks_meeting"]:
        assert row["document_query"] == row["question"]
    assert row["labelled_by"]
    assert row["checked_by"] is None or row["checked_by"] != row["labelled_by"]


@pytest.mark.parametrize("row", ROWS, ids=lambda r: r["id"])
def test_labels_point_into_the_same_case(row):
    case_id = row["collection"].removeprefix("case:")
    named = [*row["relevant"], *(e["chunk_id"] for e in row["excluded"])]
    if row["governing"]:
        named.append(row["governing"])
    for chunk in named:
        assert chunk in CHUNKS, chunk
        assert CHUNKS[chunk][0] == case_id, f"{chunk} is outside {case_id}"
    assert all(e["reason"] in REASONS for e in row["excluded"])
    if row["kind"] in ("negative", "partial"):
        assert row["relevant"] == []
        assert row["governing"] is None
        assert row["excluded"] == []
    if row["kind"] in ("positive", "conflict"):
        assert row["relevant"]
        assert row["governing"] in row["relevant"]
        assert CHUNKS[row["governing"]][1], "the governing passage must be signed"
    if row["kind"] == "draft_only":
        (chunk,) = row["relevant"]
        assert not CHUNKS[chunk][1]
        assert row["governing"] is None
        assert row["excluded"] == [{"chunk_id": chunk, "reason": "UNSIGNED_ONLY"}]


def test_counts_match_the_agreed_plan():
    assert Counter((r["collection"], r["kind"]) for r in ROWS) == EXPECTED_COUNTS


def test_ids_are_unique_and_stable():
    ids = [r["id"] for r in ROWS]
    assert len(ids) == len(set(ids))
    assert all(re.fullmatch(r"(A101|B202)-[PCDNR]\d{2}", i) for i in ids)


def test_no_duplicate_question_within_a_case():
    pairs = Counter((r["collection"], r["question"]) for r in ROWS)
    assert all(n == 1 for n in pairs.values())


def test_paraphrase_groups_never_cross_the_split():
    splits = defaultdict(set)
    for row in ROWS:
        splits[row["group_id"]].add(row["split"])
    assert all(len(s) == 1 for s in splits.values())


def test_split_is_about_70_30_and_balanced():
    holdout = sum(r["split"] == "holdout" for r in ROWS) / len(ROWS)
    assert 0.25 <= holdout <= 0.35
    for collection in ("case:A-101", "case:B-202"):
        for kind in ("positive", "negative"):
            seen = {r["split"] for r in ROWS if r["collection"] == collection and r["kind"] == kind}
            assert seen == {"calibration", "holdout"}, (collection, kind)


def test_spec_questions_are_included_word_for_word():
    for text in (AT1, AT4, AT5, R1):
        assert text in SPEC
    assert [r["question"] for r in by_origin("case:A-101", "AT-1")] == [AT1]
    assert [r["question"] for r in by_origin("case:B-202", "AT-3")] == [AT1]
    assert [r["question"] for r in by_origin("case:A-101", "AT-5")] == [AT5]
    for collection in ("case:A-101", "case:B-202"):
        assert [r["question"] for r in by_origin(collection, "AT-4")] == [AT4]
        (r1,) = by_origin(collection, "R1")
        assert r1["question"] == R1
        assert r1["kind"] == "partial"
        assert r1["document_query"] == AT4


def test_required_edge_cases_are_present():
    assert any("תרשימים" in r["question"] for r in ROWS)
    cross = [
        r
        for r in ROWS
        if ("B-202" in r["question"] and r["collection"] == "case:A-101")
        or ("A-101" in r["question"] and r["collection"] == "case:B-202")
    ]
    assert len(cross) >= 3
    covered = {chunk for r in ROWS if r["kind"] == "positive" for chunk in r["relevant"]}
    notice = {"A101-ADDENDUM:p1:c2", "A101-CONTRACT:p2:c4"}
    for chunk, (_case, signed) in CHUNKS.items():
        if signed and chunk not in notice:
            assert chunk in covered, f"no positive question for {chunk}"


def test_meeting_questions_strip_the_meeting_part():
    for row in ROWS:
        if row["asks_meeting"]:
            assert "פגישה" in row["question"]
            assert "פגישה" not in row["document_query"]


def test_document_queries_do_not_cross_splits():
    by_query = defaultdict(set)
    by_case = defaultdict(set)
    for row in ROWS:
        query = unicodedata.normalize("NFKC", row["document_query"]).casefold()
        query = "".join(c for c in query if unicodedata.category(c) != "Cf")
        query = " ".join(re.findall(r"\w+", query))
        assert query, row["id"]
        by_query[query].add(row["split"])
        by_case[row["collection"], query].add(row["group_id"])
    assert all(len(parts) == 1 for parts in by_query.values())
    assert all(len(groups) == 1 for groups in by_case.values())


def test_reviewed_intent_families():
    groups = {r["id"]: r["group_id"] for r in ROWS}
    for case, ids in [
        ("A101", "P06 P10"),
        ("A101", "P07 P08 P09"),
        ("A101", "D01 D02"),
        ("B202", "P06 P07 P10"),
        ("B202", "P11 P14 P15"),
    ]:
        assert len({groups[f"{case}-{i}"] for i in ids.split()}) == 1, (case, ids)


def test_frozen_split_denominators():
    assert Counter(r["split"] for r in ROWS) == {"calibration": 44, "holdout": 20}
    for case in ("case:A-101", "case:B-202"):
        kinds = Counter(
            r["split"]
            for r in ROWS
            if r["collection"] == case and r["kind"] in ("positive", "conflict")
        )
        assert kinds == {"calibration": 14, "holdout": 6}
    assert Counter(r["split"] for r in ROWS if r["kind"] == "negative") == {
        "calibration": 14,
        "holdout": 6,
    }
    assert Counter(r["split"] for r in ROWS if r["kind"] == "draft_only") == {"holdout": 2}
    assert Counter(r["split"] for r in ROWS if r["kind"] == "partial") == {"calibration": 2}
    assert Counter(r["collection"] for r in ROWS if r["split"] == "holdout") == {
        "case:A-101": 10,
        "case:B-202": 10,
    }
