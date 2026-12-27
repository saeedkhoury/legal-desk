"""API contract from plan.md section 7. OpenAPI is generated from these models."""

from datetime import date
from typing import Annotated, Literal

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_serializer,
    model_validator,
)
from pydantic.json_schema import SkipJsonSchema

MAX_QUESTION_LENGTH = 500

CaseCollection = Literal["case:A-101", "case:B-202"]
Collection = Literal["case:A-101", "case:B-202", "public"]
Mode = Literal["LIVE", "EVIDENCE_ONLY"]
CaseId = Literal["A-101", "B-202"]
MeetingSource = Literal["mcp:get_next_meeting"]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Labelled(Contract):
    is_stub: bool = Field(description="True while responses are examples and not runtime results.")


# Passages and evidence


class CasePassage(Contract):
    chunk_id: str
    case_id: CaseId
    doc_id: str
    doc_name: str
    doc_type: Literal["contract", "addendum", "draft"]
    version: int
    signed: bool
    page: int
    clause: int
    text: str


class PublicSource(Contract):
    chunk_id: str
    publisher: str
    page_title: str
    url: str
    section: str
    bullet: int
    access_date: date
    license_note: str


class PublicPassage(PublicSource):
    text: str


class Retrieval(Contract):
    score: float
    passed_relevance: bool


class Submission(Contract):
    origin: Literal["search", "related_version"]
    score: float | None = Field(description="Null for a related version that search did not score.")


class Exclusion(Contract):
    reason: Literal["BELOW_RELEVANCE", "SUPERSEDED", "UNSIGNED_EXCLUDED", "UNSIGNED_ONLY"]


class RetrievedCasePassage(CasePassage, Retrieval):
    pass


class RetrievedPublicPassage(PublicPassage, Retrieval):
    pass


class SentCasePassage(CasePassage, Submission):
    pass


class SentPublicPassage(PublicPassage, Submission):
    pass


class ExcludedCasePassage(CasePassage, Exclusion):
    pass


class ExcludedPublicPassage(PublicPassage, Exclusion):
    pass


class Evidence(Contract):
    chunks_retrieved: list[RetrievedCasePassage | RetrievedPublicPassage]
    chunks_sent: list[SentCasePassage | SentPublicPassage] = Field(
        description="Passages in the model request, in order. Empty when no model call occurred."
    )
    chunks_excluded: list[ExcludedCasePassage | ExcludedPublicPassage]
    payload_hash: str | None
    payload_match: bool | None = Field(
        description="Null when no model call occurred. Show no verification badge."
    )


# Answer parts


class CaseCitation(Contract):
    chunk_id: str
    doc_id: str
    doc_name: str
    version: int
    page: int
    clause: int


class Resolution(Contract):
    governing: str


class CaseDocuments(Contract):
    status: Literal["FOUND", "FOUND_CONFLICT_RESOLVED", "NOT_FOUND"]
    text: str
    citations: list[CaseCitation]
    resolution: Resolution | None

    @model_validator(mode="after")
    def check_citations(self):
        if (self.status == "NOT_FOUND") == bool(self.citations):
            raise ValueError("citations are required when found and forbidden when missing")
        return self


class PublicDocuments(Contract):
    status: Literal["FOUND", "NOT_ENOUGH_INFO"]
    text: str
    citations: list[PublicSource]

    @model_validator(mode="after")
    def check_citations(self):
        if (self.status == "NOT_ENOUGH_INFO") == bool(self.citations):
            raise ValueError("citations are required when found and forbidden when missing")
        return self


class ScheduledMeeting(Contract):
    status: Literal["SCHEDULED"]
    starts_at: AwareDatetime
    display: str
    timezone: Literal["Asia/Jerusalem"]
    source: MeetingSource
    read_id: str
    read_at: AwareDatetime


class NoMeeting(Contract):
    status: Literal["NO_MEETING"]
    source: MeetingSource
    read_id: str
    read_at: AwareDatetime


class UnavailableMeeting(Contract):
    """Carries no read ID and no time, so an earlier result cannot be mistaken for this one."""

    status: Literal["UNAVAILABLE"]
    source: MeetingSource
    message: str
    retryable: Literal[True]


Meeting = Annotated[
    ScheduledMeeting | NoMeeting | UnavailableMeeting, Field(discriminator="status")
]


class Generation(Contract):
    generated_by: Literal["claude", "rules", "none"]
    llm_invoked: bool
    llm_outcome: Literal[
        "ok",
        "abstained",
        "skipped_no_source",
        "not_requested",
        "skipped_no_key",
        "error",
        "invalid_output",
        "skipped_budget",
    ]
    fallback_reason: Literal["LLM_ERROR", "VALIDATION_FAILED", "BUDGET_EXHAUSTED"] | None
    model: str | None


# Requests and responses


class AskRequest(Contract):
    collection: Collection
    question: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=MAX_QUESTION_LENGTH),
    ]


class AskResponse(Labelled):
    request_id: str
    mode: Mode = Field(description="Configured mode. `generation` records what happened.")
    collection: Collection
    generation: Generation
    documents: CaseDocuments | PublicDocuments | SkipJsonSchema[None] = Field(
        default=None, description="Omitted for a meeting-only question."
    )
    meeting: Meeting | SkipJsonSchema[None] = Field(
        default=None, description="Omitted when not asked for, and always in public mode."
    )
    evidence: Evidence

    @model_validator(mode="after")
    def check_scope(self):
        entries = [
            *self.evidence.chunks_retrieved,
            *self.evidence.chunks_sent,
            *self.evidence.chunks_excluded,
        ]
        if self.collection == "public":
            if self.meeting is not None or not isinstance(self.documents, PublicDocuments):
                raise ValueError("public answers have public documents and no meeting")
            expected = None
        else:
            if isinstance(self.documents, PublicDocuments):
                raise ValueError("case answers cannot use public documents")
            if self.documents is None and self.meeting is None:
                raise ValueError("an answer needs at least one part")
            expected = self.collection.removeprefix("case:")
        if any(getattr(entry, "case_id", None) != expected for entry in entries):
            raise ValueError("evidence is outside the selected collection")
        return self

    @model_serializer(mode="wrap")
    def omit_unrequested_parts(self, handler):
        return {
            key: value
            for key, value in handler(self).items()
            if value is not None or key not in {"documents", "meeting"}
        }


class McpHealth(Contract):
    status: Literal["REACHABLE", "UNAVAILABLE", "NOT_CONNECTED"] = Field(
        description="NOT_CONNECTED means this build has no MCP client, as in the stub."
    )


class HealthResponse(Labelled):
    mode: Mode
    mcp: McpHealth
    index_fingerprint: str
    index_builds: int


class CaseSummary(Contract):
    collection: CaseCollection
    case_id: CaseId


class MissingPublicPassage(PublicSource):
    reason: Literal["MISSING", "INVALID"]


class PublicCollection(Contract):
    collection: Literal["public"]
    status: Literal["COMPLETE", "PARTIAL", "UNAVAILABLE"]
    loaded: list[PublicSource]
    missing: list[MissingPublicPassage]
    notice: str | None
    recovery_steps: list[str]


class CollectionsResponse(Labelled):
    cases: list[CaseSummary]
    public: PublicCollection


class DocumentPassage(Contract):
    chunk_id: str
    page: int
    clause: int
    text: str


class DocumentResponse(Labelled):
    collection: CaseCollection
    doc_id: str
    doc_name: str
    doc_type: Literal["contract", "addendum", "draft"]
    version: int
    signed: bool
    passages: list[DocumentPassage]


ErrorCode = Literal[
    "INVALID_REQUEST",
    "INVALID_QUESTION",
    "INVALID_COLLECTION",
    "DOCUMENT_NOT_FOUND",
    "NOT_FOUND",
    "METHOD_NOT_ALLOWED",
    "SCOPE_CHECK_FAILED",
    "INTERNAL_ERROR",
    "STUB_NO_EXAMPLE",
]


class ErrorDetail(Contract):
    code: ErrorCode
    message: str


class ErrorResponse(Labelled):
    request_id: str
    error: ErrorDetail


class DocumentItem(Contract):
    doc_id: str
    doc_name: str
    doc_type: Literal["contract", "addendum", "draft"]
    version: int
    signed: bool


class DocumentList(Labelled):
    collection: CaseCollection
    documents: list[DocumentItem]
