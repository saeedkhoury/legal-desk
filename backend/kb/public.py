"""Public guidance collection (plan §5). Two single-bullet passages, never whole pages.

Kol Zchut is stored in Git under CC BY-NC-SA 2.5 IL. National Insurance text is
all rights reserved, so Git holds only its record and hash. The text lives in a
Git-ignored local file that the user copies from the source page.
"""

import hashlib
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, HttpUrl, ValidationError

from .ingestion import UniqueLoader

COLLECTION = "public"
KZ = "PUB-KZ-RESIGN:realize:b1"
BTL = "PUB-BTL-DISMISS:notice:b1"
# Filenames avoid the colons in passage IDs, which Windows forbids.
FILES = {KZ: "kz-resign-realize-b1.md", BTL: "btl-dismiss-notice-b1.md"}
LOCAL = "local"
PARTIAL_NOTICE = "אוסף המקורות חלקי. התשובות מבוססות על כל־זכות בלבד."


class Record(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True, extra="forbid")
    passage_id: Literal["PUB-KZ-RESIGN:realize:b1", "PUB-BTL-DISMISS:notice:b1"]
    publisher: str
    title: str
    url: str
    access_date: date
    section: str
    bullet: int
    license_note: str
    text_in_git: bool
    sha256: str
    steps: tuple[str, ...] = ()


class LocalCopy(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True, extra="forbid")
    passage_id: str
    retrieved: date


@dataclass(frozen=True)
class PublicPassage:
    record: Record
    text: str
    retrieved: date

    @property
    def chunk_id(self):
        return self.record.passage_id

    @property
    def collection(self):
        return COLLECTION

    @property
    def case_id(self):
        return None


@dataclass(frozen=True)
class PublicState:
    records: dict[str, Record]
    passages: tuple[PublicPassage, ...]
    missing: tuple[str, ...] = ()
    invalid: dict[str, str] = field(default_factory=dict)

    @property
    def status(self) -> Literal["complete", "partial", "unavailable"]:
        loaded = {p.chunk_id for p in self.passages}
        if KZ not in loaded:
            return "unavailable"
        return "complete" if BTL in loaded else "partial"

    @property
    def notice(self):
        return PARTIAL_NOTICE if self.status == "partial" else None


def normalize(text: str) -> str:
    """NFC, no hidden format characters, single spaces. The hash is taken after this."""
    text = unicodedata.normalize("NFC", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Cf")
    return " ".join(text.split())


def fingerprint(text: str) -> str:
    return hashlib.sha256(normalize(text).encode("utf8")).hexdigest()


def split_front_matter(raw: str, path: Path):
    raw = raw.replace("\r\n", "\n")
    found = re.match(r"---\n(.*?)\n---\n?", raw, re.DOTALL)
    if not found:
        raise ValueError(f"Missing front matter in {path.name}")
    try:
        meta = yaml.load(found[1], Loader=UniqueLoader)
    except (yaml.YAMLError, ValueError) as exc:
        raise ValueError(f"Invalid metadata in {path.name}") from exc
    if isinstance(meta, dict):
        return meta, raw[found.end() :]
    raise ValueError(f"Invalid metadata in {path.name}")


def check_bullet(text: str):
    """One complete, nonempty bullet: a single line that ends with a full stop."""
    if not text or "\n" in text.strip():
        return "must be one nonempty bullet on a single line"
    if re.match(r"^\s*(?:[-*•·]|\d+[.)])\s", text):
        return "must not include a list marker"
    if not text.strip().endswith("."):
        return "must end with its final full stop"
    return None


def read_record(path: Path) -> tuple[Record, str]:
    meta, body = split_front_matter(path.read_text(encoding="utf8"), path)
    if isinstance(meta.get("steps"), list):
        meta["steps"] = tuple(meta["steps"])
    try:
        record = Record.model_validate(meta)
        HttpUrl(record.url)
    except ValidationError as exc:
        raise ValueError(f"Invalid metadata in {path.name}") from exc
    if FILES[record.passage_id] != path.name:
        raise ValueError(f"{path.name} does not match {record.passage_id}")
    if not re.fullmatch(r"[0-9a-f]{64}", record.sha256):
        raise ValueError(f"Invalid hash in {path.name}")
    if record.text_in_git == (record.passage_id == BTL):
        raise ValueError(f"Wrong storage rule in {path.name}")
    if not record.text_in_git and (body.strip() or not record.steps):
        raise ValueError(f"{path.name} must hold steps and no passage text")
    return record, body.strip()


def read_records(root: Path) -> dict[str, tuple[Record, str]]:
    found = sorted(p.name for p in root.glob("*.md"))
    if found != sorted(FILES.values()):
        raise ValueError(f"Expected exactly {sorted(FILES.values())} in {root}")
    pairs = [read_record(root / name) for name in FILES.values()]
    return {record.passage_id: (record, body) for record, body in pairs}


def verify(record: Record, text: str):
    problem = check_bullet(text)
    if problem:
        return problem
    if fingerprint(text) != record.sha256:
        return "text differs from the verified passage; a person must check the source again"
    return None


def load(root: Path) -> PublicState:
    """Validate both records and return the passages that can be indexed."""
    pairs = read_records(root)
    passages, missing, invalid = [], [], {}
    for passage_id, (record, body) in pairs.items():
        retrieved = record.access_date
        if not record.text_in_git:
            local = root / LOCAL / FILES[passage_id]
            if not local.exists():
                missing.append(passage_id)
                continue
            try:
                meta, body = split_front_matter(local.read_text(encoding="utf8"), local)
                copy = LocalCopy.model_validate(meta)
            except (ValueError, ValidationError):
                invalid[passage_id] = "local file needs passage_id and retrieved date front matter"
                continue
            if copy.passage_id != passage_id:
                invalid[passage_id] = "local file names another passage"
                continue
            retrieved, body = copy.retrieved, body.strip()
        problem = verify(record, body)
        if problem:
            invalid[passage_id] = problem
            continue
        passages.append(PublicPassage(record, normalize(body), retrieved))
    return PublicState(
        records={k: r for k, (r, _) in pairs.items()},
        passages=tuple(passages),
        missing=tuple(missing),
        invalid=invalid,
    )


def render_sources(records: dict[str, Record]) -> str:
    """sources.md is generated from the two records and must match them."""
    lines = [
        "# Public sources",
        "",
        "Generated by `python dev.py sources` from `data/public/*.md`. Do not edit by hand.",
        "",
        "The public collection holds exactly two single-bullet passages, never whole pages.",
        "Public guidance never establishes case facts.",
        "",
        "| Passage | Publisher | Page | Section | Bullet | Access date | Text in Git | Licence |",
        "| --- | --- | --- | --- | ---: | --- | --- | --- |",
    ]
    for passage_id in FILES:
        r = records[passage_id]
        lines.append(
            f"| `{r.passage_id}` | {r.publisher} | [{r.title}]({r.url}) | {r.section} "
            f"| {r.bullet} | {r.access_date.isoformat()} | {'Yes' if r.text_in_git else 'No'} "
            f"| {r.license_note} |"
        )
    for passage_id in FILES:
        r = records[passage_id]
        if r.steps:
            lines += ["", f"## Adding `{r.passage_id}` locally", ""]
            lines += [f"{n}. {step}" for n, step in enumerate(r.steps, 1)]
    return "\n".join(lines) + "\n"


def report(state: PublicState) -> str:
    lines = [f"Public collection: {state.status}"]
    lines += [f"  loaded   {p.chunk_id}" for p in state.passages]
    lines += [f"  missing  {pid}" for pid in state.missing]
    lines += [f"  invalid  {pid}: {why}" for pid, why in state.invalid.items()]
    if state.missing or state.invalid:
        lines.append("  See sources.md for the steps to add or recheck a passage.")
    return "\n".join(lines)


def main(argv=None):
    import argparse
    import sys

    parser = argparse.ArgumentParser(prog="python dev.py sources")
    parser.add_argument("--root", type=Path, default=Path("data/public"))
    parser.add_argument("--sources", type=Path, default=Path("sources.md"))
    parser.add_argument("--hash", type=Path, help="print the hash of a local passage file and exit")
    args = parser.parse_args(argv)
    if args.hash:
        _, body = split_front_matter(args.hash.read_text(encoding="utf8"), args.hash)
        problem = check_bullet(body.strip())
        if problem:
            raise SystemExit(f"{args.hash.name}: {problem}")
        print(fingerprint(body))
        return 0
    try:
        state = load(args.root)
    except ValueError as exc:
        print(f"Public collection unavailable: {exc}", file=sys.stderr)
        return 1
    args.sources.write_text(render_sources(state.records), encoding="utf8", newline="\n")
    print(report(state))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
