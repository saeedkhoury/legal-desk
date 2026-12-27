"""Decide authority within expanded case lineages, independently of retrieval scores."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal, get_args

from backend.schemas import CaseCollection

from .ingestion import Chunk

Key = tuple[str, int]
ErrorCode = Literal[
    "SCOPE_MISMATCH", "INCOMPLETE_GROUP", "TARGET_NOT_SIGNED", "AMBIGUOUS_AUTHORITY"
]


class ResolutionError(ValueError):
    """A broken selection or inventory must never look like a missing answer."""

    def __init__(self, code: ErrorCode):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class Excluded:
    chunk: Chunk
    reason: Literal["SUPERSEDED", "UNSIGNED_EXCLUDED", "UNSIGNED_ONLY"]


@dataclass(frozen=True)
class GroupResult:
    key: Key
    governing: Chunk | None
    basis: Literal["SIGNED_BASE", "SIGNED_AMENDMENT"] | None
    excluded: tuple[Excluded, ...]


@dataclass(frozen=True)
class Resolution:
    groups: tuple[GroupResult, ...]

    @property
    def leading(self) -> GroupResult | None:
        return self.groups[0] if self.groups else None

    @property
    def status(self) -> Literal["NOT_FOUND", "FOUND", "FOUND_CONFLICT_RESOLVED"]:
        # A different topic cannot supply authority for a leading draft-only clause.
        group = self.leading
        if not group or not group.governing:
            return "NOT_FOUND"
        return "FOUND_CONFLICT_RESOLVED" if group.excluded else "FOUND"


def _decide(key: Key, members: list[Chunk]) -> GroupResult:
    base = amendment = None
    unsigned = []
    for chunk in members:
        if not chunk.signed:
            unsigned.append(chunk)
        elif (
            chunk.doc_type == "contract"
            and not chunk.amends
            and not chunk.draft_of
            and (chunk.doc_id, chunk.clause) == key
            and base is None
        ):
            base = chunk
        elif (
            chunk.doc_type == "addendum"
            and chunk.amends
            and chunk.amends.priority == "overrides"
            and chunk.doc_id != key[0]
            and not chunk.draft_of
            and amendment is None
        ):
            amendment = chunk
        else:
            raise ResolutionError("AMBIGUOUS_AUTHORITY")

    if amendment and not base:
        raise ResolutionError("TARGET_NOT_SIGNED")
    unsigned.sort(key=lambda c: c.chunk_id)
    if not base:
        return GroupResult(key, None, None, tuple(Excluded(c, "UNSIGNED_ONLY") for c in unsigned))
    excluded = tuple(Excluded(c, "UNSIGNED_EXCLUDED") for c in unsigned)
    if amendment:
        return GroupResult(
            key, amendment, "SIGNED_AMENDMENT", (Excluded(base, "SUPERSEDED"), *excluded)
        )
    return GroupResult(key, base, "SIGNED_BASE", excluded)


def resolve(
    collection: CaseCollection, selected: Sequence[Chunk], case_chunks: Sequence[Chunk]
) -> Resolution:
    """Use the complete trusted inventory for one case and the output of expansion."""
    if collection not in get_args(CaseCollection) or not case_chunks:
        raise ResolutionError("SCOPE_MISMATCH")
    inventory = {}
    groups: dict[Key, list[Chunk]] = {}
    for chunk in case_chunks:
        if chunk.collection != collection or chunk.chunk_id in inventory:
            raise ResolutionError("SCOPE_MISMATCH")
        inventory[chunk.chunk_id] = chunk
        groups.setdefault(chunk.lineage_key, []).append(chunk)

    seen = set()
    for chunk in selected:
        if chunk.chunk_id in seen or inventory.get(chunk.chunk_id) != chunk:
            raise ResolutionError("SCOPE_MISMATCH")
        seen.add(chunk.chunk_id)
    keys = dict.fromkeys(chunk.lineage_key for chunk in selected)
    if any(c.chunk_id not in seen for key in keys for c in groups[key]):
        raise ResolutionError("INCOMPLETE_GROUP")
    return Resolution(tuple(_decide(key, groups[key]) for key in keys))
