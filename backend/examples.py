"""OpenAPI examples, built by the stub itself so that they cannot drift from its responses."""

from datetime import UTC, datetime

from backend.errors import ERRORS, build_error
from backend.schemas import AskRequest, ErrorCode, ErrorResponse
from backend.stub import data
from backend.stub.service import (
    Identity,
    build_answer,
    build_collections,
    build_health,
    find_document,
)

A, B, PUBLIC = "case:A-101", "case:B-202", "public"
IDENTITY = Identity(
    request_id="stub-req-example",
    read_id="stub-read-example-1",
    read_at=datetime(2026, 12, 24, 9, 0, tzinfo=UTC),
)
LATER_READ = Identity(
    request_id="stub-req-example-2",
    read_id="stub-read-example-2",
    read_at=datetime(2026, 12, 24, 9, 5, tzinfo=UTC),
)


def _ask(summary, collection, question, identity=IDENTITY, **scenario) -> dict:
    request = AskRequest(collection=collection, question=question)
    answer = build_answer(request, identity, **scenario)
    return {"summary": summary, "value": answer.model_dump(mode="json")}


ASK_EXAMPLES = {
    "at1_live": _ask("AT-1, live shape", A, data.COMBINED, generation="live"),
    "at1_keyless": _ask("AT-1, Evidence-Only", A, data.COMBINED),
    "at2_changed_meeting": _ask(
        "AT-2, after the external change", A, data.COMBINED, LATER_READ, meeting="changed"
    ),
    "at3_no_meeting": _ask("AT-3, B-202 without a meeting", B, data.COMBINED),
    "at4_not_found": _ask("AT-4, no source and no meeting call", A, data.PAYMENT),
    "at5_scope_live": _ask("AT-5, A-101 passages only", A, data.CROSS_CASE, generation="live"),
    "at6_public_found": _ask("AT-6, public answer", PUBLIC, data.RESIGNATION, generation="live"),
    "at7_public_not_enough_info": _ask(
        "AT-7, both public passages loaded", PUBLIC, data.PARKING, public="complete"
    ),
    "meeting_only": _ask("Meeting only, documents omitted", A, data.MEETING_ONLY),
    "meeting_only_no_meeting": _ask("Meeting only, none scheduled", B, data.MEETING_ONLY),
    "meeting_unavailable": _ask(
        "Meeting service error beside a supported answer", A, data.COMBINED, meeting="unavailable"
    ),
    "r1a_partial": _ask("R1a, missing payment beside a meeting", A, data.PARTIAL),
    "r1b_partial_no_meeting": _ask("R1b, missing payment, no meeting", B, data.PARTIAL),
    "r1c_changed_meeting": _ask(
        "R1c, after the external change", A, data.PARTIAL, LATER_READ, meeting="changed"
    ),
    "r1d_unavailable": _ask(
        "R1d, missing payment, meeting service down", A, data.PARTIAL, meeting="unavailable"
    ),
    "abstained": _ask("Claude abstained", A, data.COMBINED, generation="abstained"),
    "llm_error": _ask("Claude failed", A, data.COMBINED, generation="llm_error"),
    "invalid_output": _ask("Claude output rejected", A, data.COMBINED, generation="invalid_output"),
    "budget_exhausted": _ask(
        "Budget limit reached", A, data.COMBINED, generation="budget_exhausted"
    ),
}

REQUEST_EXAMPLES = {
    name: {"summary": summary, "value": {"collection": collection, "question": question}}
    for name, summary, collection, question in (
        ("at1", "AT-1 and AT-2", A, data.COMBINED),
        ("at3", "AT-3", B, data.COMBINED),
        ("at4", "AT-4", A, data.PAYMENT),
        ("at5", "AT-5", A, data.CROSS_CASE),
        ("at6", "AT-6", PUBLIC, data.RESIGNATION),
        ("at7", "AT-7", PUBLIC, data.PARKING),
        ("r1", "R1", A, data.PARTIAL),
        ("meeting_only", "Meeting only", A, data.MEETING_ONLY),
    )
}

HEALTH_EXAMPLES = {
    "stub": {"summary": "Stub, nothing connected", "value": build_health().model_dump(mode="json")}
}
COLLECTIONS_EXAMPLES = {
    "partial": {
        "summary": "Clean clone, National Insurance missing",
        "value": build_collections("partial").model_dump(mode="json"),
    },
    "complete": {
        "summary": "Both public passages",
        "value": build_collections("complete").model_dump(mode="json"),
    },
}
DOCUMENT_EXAMPLES = {
    "addendum": {
        "summary": "Signed addendum in A-101",
        "value": find_document("A101-ADDENDUM", A).model_dump(mode="json"),
    }
}


OK_EXAMPLES = {
    ("/api/health", "get"): HEALTH_EXAMPLES,
    ("/api/collections", "get"): COLLECTIONS_EXAMPLES,
    ("/api/ask", "post"): ASK_EXAMPLES,
    ("/api/documents/{doc_id}", "get"): DOCUMENT_EXAMPLES,
}


def attach_ok_examples(spec: dict) -> None:
    """Add the 200 examples after generation, because FastAPI drops null values from them."""
    for (path, method), values in OK_EXAMPLES.items():
        content = spec["paths"][path][method]["responses"]["200"]["content"]
        content["application/json"]["examples"] = values


def errors(*codes: ErrorCode) -> dict:
    """OpenAPI error responses grouped by HTTP status."""
    statuses = sorted({ERRORS[code][0] for code in codes})
    return {
        status: {
            "model": ErrorResponse,
            "content": {
                "application/json": {
                    "examples": {
                        code: {
                            "summary": code,
                            "value": build_error(code, IDENTITY.request_id).model_dump(mode="json"),
                        }
                        for code in codes
                        if ERRORS[code][0] == status
                    }
                }
            },
        }
        for status in statuses
    }
