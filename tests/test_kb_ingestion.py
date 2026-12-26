from pathlib import Path
from shutil import copytree

import pytest

from backend.kb.ingestion import ingest, split_sentences

ROOT = Path("data/mock/cases")


def test_corpus():
    chunks = ingest(ROOT)
    assert len(chunks) == 11
    assert len({c.lineage_key for c in chunks}) == 9
    assert sum(len(c.spans) for c in chunks) == 14
    amendment = next(c for c in chunks if c.amends)
    assert amendment.chunk_id == "A101-ADDENDUM:p1:c2"
    assert amendment.spans == ((0, 55), (56, 87))
    assert amendment.sentence(0).endswith("45 ימים.")
    assert split_sentences("A: B! C? D") == ((0, 5), (6, 8), (9, 10))
    with pytest.raises(IndexError):
        amendment.sentence(-1)


@pytest.mark.parametrize(
    "old,new",
    [
        ("signed: true", 'signed: "false"'),
        ("version: 1", "version: true"),
        ("A-101", "B-202"),
        ("30 ימים", "31 ימים"),
        ("page: 2", "page: 3"),
        ("סעיף 3", "סעיף 5"),
        ("סעיף 3", "סעיף 2"),
        ("doc_name:", "wrong:"),
        ("signed: true", "signed: false\nsigned: true"),
        *[
            ("תרשימים", term)
            for term in (
                "תשלום",
                "השכר",
                "פגישה",
                "14 ימים",
                "שלושים יום",
                "יומיים",
                "שבועיים",
                "חודש",
                "12/03/2026",
                "14 ימי עבודה",
                "שבימים",
                "100 ש״ח",
                "תמורה חודשית",
                "חשבונית",
                "ייפגשו",
                "12 במאי 2030",
                "בשעה 10:00",
                "מסמכים\u200f",
                "יוֹם",
            )
        ],
    ],
)
def test_invalid_corpus(tmp_path, old, new):
    root = copytree(ROOT, tmp_path / "cases")
    f = root / "A-101/contract.md"
    f.write_text(f.read_text(encoding="utf8").replace(old, new), encoding="utf8")
    with pytest.raises(ValueError):
        ingest(root)


@pytest.mark.parametrize("target", ["B202-CONTRACT", "MISSING"])
def test_target(tmp_path, target):
    root = copytree(ROOT, tmp_path / "cases")
    f = root / "A-101/addendum.md"
    f.write_text(f.read_text(encoding="utf8").replace("A101-CONTRACT", target), encoding="utf8")
    with pytest.raises(ValueError):
        ingest(root)


def test_windows_and_extra_amendment(tmp_path):
    root = copytree(ROOT, tmp_path / "cases")
    f = root / "A-101/addendum.md"
    f.write_bytes(f.read_text(encoding="utf8").replace("\n", "\r\n").encode())
    assert ingest(root) == ingest(ROOT)
    with f.open("a", encoding="utf8") as out:
        out.write("\n### סעיף 3\nנוסח נוסף.")
    with pytest.raises(ValueError):
        ingest(root)


def test_cross_case_draft(tmp_path):
    root = copytree(ROOT, tmp_path / "cases")
    f = root / "A-101/old-draft.md"
    f.write_text(
        f.read_text(encoding="utf8").replace("A101-CONTRACT", "B202-CONTRACT"), encoding="utf8"
    )
    with pytest.raises(ValueError):
        ingest(root)


@pytest.mark.parametrize(
    "old,new",
    [("version: 1", "version: one"), ("<!-- page: 1 -->", "text"), ("### סעיף 1", "## סעיף 1")],
)
def test_errors_name_the_file(tmp_path, old, new):
    root = copytree(ROOT, tmp_path / "cases")
    f = root / "A-101/contract.md"
    f.write_text(f.read_text(encoding="utf8").replace(old, new), encoding="utf8")
    with pytest.raises(ValueError, match="contract.md"):
        ingest(root)


def with_sentence(tmp_path, sentence):
    """Copy the corpus and put one sentence before the text of A-101 contract section 2."""
    root = copytree(ROOT, tmp_path / "cases")
    f = root / "A-101/contract.md"
    text = f.read_text(encoding="utf8")
    marker = "### סעיף 2\n"
    assert text.count(marker) == 1
    f.write_text(text.replace(marker, f"{marker}{sentence} "), encoding="utf8")
    return root


@pytest.mark.parametrize(
    "sentence",
    [
        # Tamer's three examples from the PR #6 review.
        "המעסיק ישלם לעובד מאה דולרים.",
        "העובד ימסור את המסמכים בתוך 14 יממות.",
        "ישיבות הצוות יתקיימו במשרדי החברה.",
        # The singular and prefixed forms.
        "העובד ימסור את המסמכים בתוך יממה.",
        "המעסיק ימסור הודעה וישלם לעובד.",
        "המסמכים יוצגו בישיבות הצוות.",
    ],
)
def test_prohibited_sentence_in_context(tmp_path, sentence):
    with pytest.raises(ValueError, match="Prohibited content in A101-CONTRACT:p1:c2"):
        ingest(with_sentence(tmp_path, sentence))


@pytest.mark.parametrize("sentence", ["התיקייה כוללת תרשימים.", "העובד ישלים את המסמכים."])
def test_similar_words_are_allowed(tmp_path, sentence):
    assert len(ingest(with_sentence(tmp_path, sentence))) == 11
