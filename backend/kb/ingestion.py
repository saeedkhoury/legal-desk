"""Parse the approved case fixtures. Never read the meeting store."""

import re
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, PositiveInt


class Amendment(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True, extra="forbid")
    doc_id: str
    clause: PositiveInt
    priority: Literal["overrides"]


class Document(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True, extra="forbid")
    case_id: str
    doc_id: str
    doc_name: str
    doc_type: Literal["contract", "draft", "addendum"]
    version: int
    signed: bool
    amends: Amendment | None = None
    draft_of: str | None = None


class Chunk(Document):
    page: PositiveInt
    clause: PositiveInt
    text: str
    spans: tuple[tuple[int, int], ...]

    @property
    def collection(self):
        return f"case:{self.case_id}"

    @property
    def chunk_id(self):
        return f"{self.doc_id}:p{self.page}:c{self.clause}"

    @property
    def lineage_key(self):
        if self.amends:
            return self.amends.doc_id, self.amends.clause
        return self.draft_of or self.doc_id, self.clause

    def sentence(self, index: int) -> str:
        if index < 0:
            raise IndexError(index)
        start, end = self.spans[index]
        return self.text[start:end]


def split_sentences(text: str):
    return tuple(m.span() for m in re.finditer(r"\S.*?(?:[.!?](?=\s|$)|\Z)", text, re.DOTALL))


class UniqueLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        if len(result) != len(node.value):
            raise ValueError("Duplicate metadata key")
        return result


# plan §2. The four required clauses are the only permitted notice periods.
RULES = {
    "A-101/contract.md": ("A101-CONTRACT", "contract", 1, True, 2, 4, 30),
    "A-101/addendum.md": ("A101-ADDENDUM", "addendum", 2, True, 1, 2, 45),
    "A-101/old-draft.md": ("A101-DRAFT-OLD", "draft", 0, False, 2, 4, 60),
    "B-202/contract.md": ("B202-CONTRACT", "contract", 1, True, 1, 4, 90),
}
MONTHS = "ינואר|פברואר|מרץ|אפריל|מאי|יוני|יולי|אוגוסט|ספטמבר|אוקטובר|נובמבר|דצמבר"
UNITS = "ימים|ימי|יום|יומיים|יממה|יממות|שבועיים|שבועות|שבוע|חודשיים|חודשים|חודש"
FORBIDDEN = re.compile(
    # Payment terms and meeting references.
    r"תשלו[םמ]|לשלם|משכורת|שכר|שקלים|₪|ש[״\"]ח|שכ[״\"]ט|תמורה|חשבונית|עמלה"
    r"|פגיש|פגש|ישיבה|מפגש|דיון ביומן|meeting|payment|salary|\bdays?\b"
    # Dates and clock times.
    rf"|\d+[./-]\d+[./-]\d+|\d{{1,2}}:\d{{2}}|\d\s*[בל]?(?:{MONTHS})"
    # Whole words with optional prefixes, so תרשימים is not read as ימים.
    rf"|(?<![^\W\d_])[בלמהכוש]{{0,3}}(?:ישלם|ישיבות|{UNITS})\b",
    re.IGNORECASE,
)
# Vowel points, direction marks and zero-width characters could hide a term from the lint.
HIDDEN = re.compile(
    "[\u0591-\u05bd\u05bf-\u05c7\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]"
)


def parse(path: Path, root: Path) -> list[Chunk]:
    rule = RULES[path.relative_to(root).as_posix()]
    raw = path.read_text(encoding="utf8")
    if HIDDEN.search(raw):
        raise ValueError(f"Hidden character in {path}")
    header = re.match(r"---\n(.*?)\n---\n", raw, re.DOTALL)
    if not header:
        raise ValueError(f"Missing front matter in {path}")
    try:
        doc = Document.model_validate(yaml.load(header[1], Loader=UniqueLoader))
    except (yaml.YAMLError, ValueError) as exc:
        raise ValueError(f"Invalid metadata in {path}") from exc
    if (
        doc.case_id != path.parent.name
        or not doc.doc_name.strip()
        or (doc.doc_id, doc.doc_type, doc.version, doc.signed) != rule[:4]
        or (doc.amends is not None) != (doc.doc_type == "addendum")
        or (doc.draft_of is not None) != (doc.doc_type == "draft")
        or FORBIDDEN.search(doc.doc_name)
    ):
        raise ValueError(f"Incorrect metadata in {path}")
    page = None
    chunks = []
    parts = re.split(
        r"^(<!-- page: [1-9]\d* -->|### סעיף [1-9]\d*)$", raw[header.end() :], flags=re.MULTILINE
    )
    if parts[0].strip():
        raise ValueError(f"Text before first marker in {path}")
    for marker, body in zip(parts[1::2], parts[2::2], strict=True):
        number = int(re.search(r"\d+", marker)[0])
        if marker.startswith("<!--"):
            if body.strip() or (page and (not chunks or chunks[-1].page != page or number <= page)):
                raise ValueError(f"Unexpected page marker in {path}")
            page = number
            continue
        text = body.strip()
        if not page or not text or re.search(r"^(?:#|<!--)", text, re.MULTILINE):
            raise ValueError(f"Malformed clause in {path}")
        chunks.append(
            Chunk(
                **doc.model_dump(), page=page, clause=number, text=text, spans=split_sentences(text)
            )
        )
    if not chunks or chunks[-1].page != page or len({c.clause for c in chunks}) != len(chunks):
        raise ValueError(f"Duplicate clause or empty page in {path}")
    p, n, days = rule[4:]
    expected = f"תקופת ההודעה המוקדמת היא {days} ימים."
    if doc.amends:
        expected = "תיקון לסעיף 4 בחוזה: תקופת ההודעה המוקדמת תהיה 45 ימים. במקרה של סתירה, הוראה זו גוברת."
        if len(chunks) != 1 or doc.amends.clause != 4:
            raise ValueError(f"Invalid amendment scope in {path}")
    if not any((c.page, c.clause, c.text) == (p, n, expected) for c in chunks):
        raise ValueError(f"Required passage missing in {path}")
    for c in chunks:
        if c.clause != n and FORBIDDEN.search(c.text):
            raise ValueError(f"Prohibited content in {c.chunk_id}")
    return chunks


def ingest(root: Path) -> list[Chunk]:
    paths = sorted(root.rglob("*.md"))
    if {p.relative_to(root).as_posix() for p in paths} != RULES.keys():
        raise ValueError("Unexpected case document set")
    chunks = [c for path in paths for c in parse(path, root)]
    contracts = {(c.case_id, c.doc_id, c.clause) for c in chunks if c.doc_type == "contract"}
    for c in chunks:
        base, n = c.lineage_key
        if c.doc_type != "contract" and base != "A101-CONTRACT":
            raise ValueError("Missing or cross-case contract")
        if c.amends and (c.case_id, base, n) not in contracts:
            raise ValueError("Missing amendment target")
        if c.draft_of and n != 4 and (c.case_id, base, n) in contracts:
            raise ValueError("Unrelated clauses share a lineage")
    if len(chunks) != 11 or not any(c.draft_of and c.clause == 5 for c in chunks):
        raise ValueError("Incomplete fixture corpus")
    return chunks
