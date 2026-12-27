"""T-30: public records, local National Insurance copy, validation states and sources.md."""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

from backend.kb import public
from backend.kb.ingestion import ingest

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "public"
# A stand-in bullet. The real National Insurance wording must never enter Git.
FAKE = "זהו משפט בדיקה בלבד ואינו הנוסח של המקור."


@pytest.fixture
def root(tmp_path):
    target = tmp_path / "public"
    shutil.copytree(DATA, target, ignore=shutil.ignore_patterns(public.LOCAL))
    return target


def set_field(path: Path, key: str, value: str):
    text = path.read_text(encoding="utf8")
    new = re.sub(rf"^{key}: .*$", f"{key}: {value}", text, count=1, flags=re.MULTILINE)
    assert new != text, key
    path.write_text(new, encoding="utf8")


def add_local(root: Path, text=FAKE, passage=public.BTL, retrieved="2026-12-27"):
    set_field(root / public.FILES[public.BTL], "sha256", public.fingerprint(text))
    local = root / public.LOCAL
    local.mkdir(exist_ok=True)
    (local / public.FILES[public.BTL]).write_text(
        f'---\npassage_id: "{passage}"\nretrieved: {retrieved}\n---\n{text}\n', encoding="utf8"
    )


def test_clean_clone_has_kol_zchut_only(root):
    state = public.load(root)
    assert [p.chunk_id for p in state.passages] == [public.KZ]
    assert state.status == "partial"
    assert state.notice == "אוסף המקורות חלקי. התשובות מבוססות על כל־זכות בלבד."


def test_kol_zchut_supports_writing_and_advance_with_no_number(root):
    (passage,) = public.load(root).passages
    assert "בכתב" in passage.text
    assert "ומראש" in passage.text
    assert not re.search(r"\d", passage.text)
    assert passage.collection == "public"
    assert passage.case_id is None
    assert passage.record.url.startswith("https://www.kolzchut.org.il/")
    assert "CC BY-NC-SA 2.5 IL" in passage.record.license_note


def test_national_insurance_text_is_not_in_git():
    record, body = public.read_record(DATA / public.FILES[public.BTL])
    assert body == ""
    assert not record.text_in_git
    assert record.steps
    tracked = subprocess.run(
        ["git", "ls-files", "data/public"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.split()
    assert sorted(tracked) == sorted(f"data/public/{name}" for name in public.FILES.values())
    ignored = subprocess.run(
        ["git", "check-ignore", "-q", "data/public/local/btl-dismiss-notice-b1.md"],
        cwd=ROOT,
        check=False,
    )
    assert ignored.returncode == 0


def test_complete_with_a_valid_local_copy(root):
    add_local(root)
    state = public.load(root)
    assert state.status == "complete"
    assert state.notice is None
    btl = next(p for p in state.passages if p.chunk_id == public.BTL)
    assert btl.text == FAKE
    assert btl.retrieved.isoformat() == "2026-12-27"


@pytest.mark.parametrize(
    ("kwargs", "reason"),
    [
        ({"passage": public.KZ}, "another passage"),
        ({"retrieved": "not-a-date"}, "front matter"),
    ],
)
def test_bad_local_front_matter_is_invalid(root, kwargs, reason):
    add_local(root, **kwargs)
    state = public.load(root)
    assert state.status == "partial"
    assert reason in state.invalid[public.BTL]


def test_changed_source_text_needs_a_new_human_check(root):
    add_local(root)
    path = root / public.LOCAL / public.FILES[public.BTL]
    path.write_text(path.read_text(encoding="utf8").replace("בדיקה", "בחינה"), encoding="utf8")
    state = public.load(root)
    assert state.status == "partial"
    assert "check the source again" in state.invalid[public.BTL]


@pytest.mark.parametrize(
    "text",
    ["", "שורה ראשונה.\nשורה שנייה.", "- " + FAKE, FAKE.rstrip(".")],
    ids=["empty", "two-lines", "list-marker", "no-full-stop"],
)
def test_one_complete_bullet_is_required(root, text):
    add_local(root, text=text)
    assert public.BTL in public.load(root).invalid


def test_whitespace_and_hidden_marks_do_not_change_the_hash():
    assert public.fingerprint(f"  {FAKE}\r\n") == public.fingerprint(FAKE)
    assert public.fingerprint(FAKE.replace(" ", "\u200f ")) == public.fingerprint(FAKE)
    assert public.fingerprint(FAKE.replace("בדיקה", "בחינה")) != public.fingerprint(FAKE)


def test_edited_kol_zchut_text_makes_public_mode_unavailable(root):
    path = root / public.FILES[public.KZ]
    path.write_text(path.read_text(encoding="utf8").replace("ומראש", "מראש"), encoding="utf8")
    state = public.load(root)
    assert state.status == "unavailable"
    assert public.KZ in state.invalid
    assert "invalid  PUB-KZ-RESIGN:realize:b1" in public.report(state)


def test_missing_and_invalid_passages_are_named(root):
    text = public.report(public.load(root))
    assert "missing  PUB-BTL-DISMISS:notice:b1" in text
    assert "sources.md" in text


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda r: (r / "extra.md").write_text("x", encoding="utf8"), "Expected exactly"),
        (lambda r: (r / public.FILES[public.KZ]).unlink(), "Expected exactly"),
        (lambda r: set_field(r / public.FILES[public.KZ], "sha256", "abc"), "Invalid hash"),
        (lambda r: set_field(r / public.FILES[public.KZ], "text_in_git", "false"), "storage"),
        (lambda r: set_field(r / public.FILES[public.KZ], "bullet", '"1"'), "Invalid metadata"),
        (lambda r: set_field(r / public.FILES[public.KZ], "url", "not a url"), "Invalid metadata"),
        (
            lambda r: set_field(r / public.FILES[public.KZ], "passage_id", f'"{public.BTL}"'),
            "does not match",
        ),
        (
            lambda r: (r / public.FILES[public.BTL]).write_text(
                (r / public.FILES[public.BTL]).read_text(encoding="utf8") + FAKE, encoding="utf8"
            ),
            "no passage text",
        ),
    ],
    ids=["extra", "missing-record", "hash", "storage", "type", "url", "id", "btl-text"],
)
def test_record_errors_stop_the_collection(root, change, message):
    change(root)
    with pytest.raises(ValueError, match=message):
        public.load(root)


def test_filenames_have_no_colons():
    assert all(":" not in name for name in public.FILES.values())


def test_sources_md_matches_the_records():
    expected = public.render_sources(public.load(DATA).records)
    assert (ROOT / "sources.md").read_text(encoding="utf8") == expected
    for record in public.load(DATA).records.values():
        assert record.url in expected
        assert record.publisher in expected
        assert record.access_date.isoformat() in expected
    assert "data/public/local/btl-dismiss-notice-b1.md" in expected
    assert "python dev.py sources" in expected


def test_sources_command_regenerates_and_reports(root, tmp_path, capsys):
    out = tmp_path / "sources.md"
    assert public.main(["--root", str(root), "--sources", str(out)]) == 0
    assert out.read_text(encoding="utf8") == public.render_sources(public.load(root).records)
    assert "Public collection: partial" in capsys.readouterr().out


def test_sources_command_prints_a_local_hash(root, capsys):
    add_local(root)
    path = root / public.LOCAL / public.FILES[public.BTL]
    assert public.main(["--hash", str(path)]) == 0
    assert capsys.readouterr().out.strip() == public.fingerprint(FAKE)


def test_public_passages_never_enter_case_ingestion():
    chunks = ingest(ROOT / "data" / "mock" / "cases")
    assert all(c.collection.startswith("case:") for c in chunks)
    ids = {c.chunk_id for c in chunks}
    assert not ids & set(public.FILES)
