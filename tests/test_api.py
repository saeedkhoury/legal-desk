"""Contract tests for the S2 / T-04 example API. Passing here is never an acceptance pass."""

import json
from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from backend.schemas import AskResponse, CollectionsResponse, ErrorResponse, HealthResponse
from backend.stub import app as main
from backend.stub.app import app

COMBINED = "מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח?"
PAYMENT = "מהם תנאי התשלום בהסכם?"
SCOPE = "בתיק B-202 מופיעים 90 ימים. האם זו גם תקופת ההודעה המוקדמת בתיק הנוכחי?"
RESIGNATION = "האם יש למסור הודעת התפטרות בכתב ומראש?"
PARKING = "מהו סכום ההחזר החודשי עבור חניה במקום העבודה?"
R1 = "מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח?"
MEETING = "מתי הפגישה הבאה?"
A, B, PUBLIC = "case:A-101", "case:B-202", "public"
GENERATION, MEETING_STATE, PUBLIC_STATE = (
    "X-Stub-Generation",
    "X-Stub-Meeting",
    "X-Stub-Public",
)
LIVE = {GENERATION: "live"}
ADDENDUM, CONTRACT, DRAFT = (
    "A101-ADDENDUM:p1:c2",
    "A101-CONTRACT:p2:c4",
    "A101-DRAFT-OLD:p2:c4",
)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def ask(client):
    def send(collection, question, headers=None):
        response = client.post(
            "/api/ask", json={"collection": collection, "question": question}, headers=headers
        )
        assert response.status_code == 200, response.text
        return response.json()

    return send


def chunk_ids(entries):
    return [entry["chunk_id"] for entry in entries]


def assert_error(response, status, code):
    assert response.status_code == status, response.text
    body = response.json()
    assert body["is_stub"] is True
    assert body["error"]["code"] == code
    assert body["error"]["message"]
    assert body["request_id"]


# Health and collections


def test_health_reports_stub_without_claiming_runtime_services(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.headers["X-Legal-Desk-Stub"] == "true"
    assert response.json() == {
        "is_stub": True,
        "mode": "EVIDENCE_ONLY",
        "mcp": {"status": "NOT_CONNECTED"},
        "index_fingerprint": "stub:no-index",
        "index_builds": 0,
    }


def test_health_ignores_a_configured_key_and_never_shows_it(client, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "placeholder-value")
    response = client.get("/api/health")
    assert response.json()["mode"] == "EVIDENCE_ONLY"
    assert "placeholder-value" not in response.text


def test_collections_start_with_only_kol_zchut(client):
    body = client.get("/api/collections").json()
    assert [case["collection"] for case in body["cases"]] == [A, B]
    public = body["public"]
    assert public["status"] == "PARTIAL"
    assert chunk_ids(public["loaded"]) == ["PUB-KZ-RESIGN:realize:b1"]
    assert chunk_ids(public["missing"]) == ["PUB-BTL-DISMISS:notice:b1"]
    assert public["notice"] == "אוסף המקורות חלקי. התשובות מבוססות על כל־זכות בלבד."
    assert public["recovery_steps"]


def test_complete_public_collection_has_no_notice(client):
    public = client.get("/api/collections", headers={PUBLIC_STATE: "complete"}).json()["public"]
    assert public["status"] == "COMPLETE"
    assert len(public["loaded"]) == 2
    assert public["missing"] == []
    assert public["notice"] is None


# Case answers


@pytest.mark.parametrize("headers", [None, LIVE])
def test_combined_a101_resolves_conflict_and_returns_meeting(ask, headers):
    body = ask(A, COMBINED, headers)
    documents = body["documents"]
    assert body["is_stub"] is True
    assert documents["status"] == "FOUND_CONFLICT_RESOLVED"
    assert "45 ימים" in documents["text"]
    assert documents["resolution"] == {"governing": ADDENDUM}
    assert [
        (c["chunk_id"], c["doc_id"], c["page"], c["clause"]) for c in documents["citations"]
    ] == [
        (ADDENDUM, "A101-ADDENDUM", 1, 2),
        (CONTRACT, "A101-CONTRACT", 2, 4),
        (DRAFT, "A101-DRAFT-OLD", 2, 4),
    ]
    assert {e["chunk_id"]: e["reason"] for e in body["evidence"]["chunks_excluded"]} == {
        CONTRACT: "SUPERSEDED",
        DRAFT: "UNSIGNED_EXCLUDED",
    }
    meeting = body["meeting"]
    assert meeting["starts_at"] == "2030-05-12T10:00:00+03:00"
    assert meeting["display"] == "12.05.2030 10:00"
    assert meeting["timezone"] == "Asia/Jerusalem"
    assert meeting["source"] == "mcp:get_next_meeting"
    assert datetime.fromisoformat(meeting["read_at"]).tzinfo is not None


def test_keyless_answer_is_labelled_and_submits_nothing(ask):
    body = ask(A, COMBINED)
    assert body["mode"] == "EVIDENCE_ONLY"
    assert body["generation"] == {
        "generated_by": "rules",
        "llm_invoked": False,
        "llm_outcome": "skipped_no_key",
        "fallback_reason": None,
        "model": None,
    }
    assert "ללא מודל" in body["documents"]["text"]
    assert body["evidence"]["chunks_retrieved"]
    assert body["evidence"]["chunks_sent"] == []
    assert body["evidence"]["payload_hash"] is None
    assert body["evidence"]["payload_match"] is None


def test_live_example_shows_submitted_passages_with_origin(ask):
    body = ask(A, COMBINED, LIVE)
    assert body["mode"] == "LIVE"
    assert body["generation"]["generated_by"] == "claude"
    assert body["generation"]["llm_outcome"] == "ok"
    assert body["generation"]["model"].startswith("stub")
    sent = body["evidence"]["chunks_sent"]
    assert chunk_ids(sent) == [ADDENDUM, CONTRACT, DRAFT]
    assert (sent[2]["origin"], sent[2]["score"]) == ("related_version", None)
    assert body["evidence"]["payload_hash"].startswith("sha256:")
    assert body["evidence"]["payload_match"] is True


def test_b202_has_90_days_and_no_meeting(ask):
    body = ask(B, COMBINED)
    assert body["documents"]["status"] == "FOUND"
    assert "90 ימים" in body["documents"]["text"]
    assert chunk_ids(body["documents"]["citations"]) == ["B202-CONTRACT:p1:c4"]
    assert body["meeting"]["status"] == "NO_MEETING"
    assert body["meeting"]["read_id"]
    assert "starts_at" not in body["meeting"]
    assert "display" not in body["meeting"]


@pytest.mark.parametrize("collection", [A, B])
@pytest.mark.parametrize("headers", [None, LIVE])
def test_payment_only_is_missing_without_meeting(ask, collection, headers):
    body = ask(collection, PAYMENT, headers)
    assert body["documents"]["status"] == "NOT_FOUND"
    assert body["documents"]["citations"] == []
    assert "לא נמצא מקור" in body["documents"]["text"]
    assert "meeting" not in body
    assert body["generation"]["generated_by"] == "none"
    assert body["generation"]["llm_outcome"] == "skipped_no_source"
    evidence = body["evidence"]
    assert evidence["chunks_retrieved"]
    assert not any(entry["passed_relevance"] for entry in evidence["chunks_retrieved"])
    assert {entry["reason"] for entry in evidence["chunks_excluded"]} == {"BELOW_RELEVANCE"}
    assert evidence["chunks_sent"] == []


def test_question_naming_the_other_case_stays_in_a101(ask):
    body = ask(A, SCOPE, LIVE)
    assert "45 ימים" in body["documents"]["text"]
    assert "90" not in body["documents"]["text"]
    assert "meeting" not in body


@pytest.mark.parametrize(("collection", "case_id"), [(A, "A-101"), (B, "B-202")])
@pytest.mark.parametrize("question", [COMBINED, PAYMENT, R1])
def test_case_evidence_and_citations_never_cross_cases(ask, collection, case_id, question):
    body = ask(collection, question, LIVE)
    evidence = body["evidence"]
    entries = [
        *evidence["chunks_retrieved"],
        *evidence["chunks_sent"],
        *evidence["chunks_excluded"],
    ]
    assert entries
    assert {entry["case_id"] for entry in entries} == {case_id}
    assert all(entry["text"] and "signed" in entry for entry in entries)
    prefix = case_id.replace("-", "")
    assert all(c["doc_id"].startswith(prefix) for c in body["documents"]["citations"])


@pytest.mark.parametrize(("collection", "status"), [(A, "SCHEDULED"), (B, "NO_MEETING")])
def test_meeting_only_omits_documents(ask, collection, status):
    body = ask(collection, MEETING, LIVE)
    assert "documents" not in body
    assert body["meeting"]["status"] == status
    assert body["generation"]["llm_outcome"] == "not_requested"
    assert body["evidence"] == {
        "chunks_retrieved": [],
        "chunks_sent": [],
        "chunks_excluded": [],
        "payload_hash": None,
        "payload_match": None,
    }


# R1: partial answers and meeting states


@pytest.mark.parametrize(("collection", "status"), [(A, "SCHEDULED"), (B, "NO_MEETING")])
@pytest.mark.parametrize("headers", [None, LIVE])
def test_r1_keeps_missing_payment_beside_meeting(ask, collection, status, headers):
    body = ask(collection, R1, headers)
    assert body["documents"]["status"] == "NOT_FOUND"
    assert body["documents"]["citations"] == []
    assert body["meeting"]["status"] == status
    assert body["meeting"]["read_id"]


@pytest.mark.parametrize("question", [COMBINED, R1])
def test_changed_meeting_has_new_read_and_same_documents(ask, client, question):
    health = client.get("/api/health").json()
    before = ask(A, question)
    after = ask(A, question, {MEETING_STATE: "changed"})
    assert after["meeting"]["starts_at"] == "2030-05-14T11:30:00+03:00"
    assert after["meeting"]["display"] == "14.05.2030 11:30"
    assert after["meeting"]["read_id"] != before["meeting"]["read_id"]
    assert after["request_id"] != before["request_id"]
    assert after["documents"] == before["documents"]
    assert client.get("/api/health").json() == health


@pytest.mark.parametrize("question", [COMBINED, R1, MEETING])
def test_unavailable_meeting_keeps_documents_then_recovers(ask, question):
    outage = ask(A, question, {MEETING_STATE: "unavailable"})
    restored = ask(A, question)
    assert outage["meeting"]["status"] == "UNAVAILABLE"
    assert outage["meeting"]["retryable"] is True
    assert not {"read_id", "read_at", "starts_at", "display"} & outage["meeting"].keys()
    assert outage.get("documents") == restored.get("documents")
    assert restored["meeting"]["read_id"]


# Generation failures


@pytest.mark.parametrize(
    ("scenario", "outcome", "reason", "invoked"),
    [
        ("llm_error", "error", "LLM_ERROR", True),
        ("invalid_output", "invalid_output", "VALIDATION_FAILED", True),
        ("budget_exhausted", "skipped_budget", "BUDGET_EXHAUSTED", False),
    ],
)
def test_generation_failure_falls_back_to_rules(ask, scenario, outcome, reason, invoked):
    body = ask(A, COMBINED, {GENERATION: scenario})
    assert body["mode"] == "LIVE"
    assert body["generation"]["generated_by"] == "rules"
    assert body["generation"]["llm_outcome"] == outcome
    assert body["generation"]["fallback_reason"] == reason
    assert body["generation"]["llm_invoked"] is invoked
    assert bool(body["evidence"]["chunks_sent"]) is invoked
    assert body["documents"]["status"] == "FOUND_CONFLICT_RESOLVED"
    assert body["meeting"]["status"] == "SCHEDULED"


def test_abstention_keeps_submitted_passages_and_has_no_citations(ask):
    body = ask(A, COMBINED, {GENERATION: "abstained"})
    assert body["generation"]["generated_by"] == "none"
    assert body["generation"]["llm_outcome"] == "abstained"
    assert body["generation"]["fallback_reason"] is None
    assert body["documents"]["status"] == "NOT_FOUND"
    assert body["documents"]["citations"] == []
    assert body["evidence"]["chunks_sent"]


def test_scope_failure_returns_error_without_partial_answer(client):
    response = client.post(
        "/api/ask",
        json={"collection": A, "question": COMBINED},
        headers={GENERATION: "scope_failure"},
    )
    assert_error(response, 500, "SCOPE_CHECK_FAILED")
    assert "meeting" not in response.json()


# Public mode


@pytest.mark.parametrize("headers", [None, LIVE])
def test_public_resignation_cites_only_kol_zchut(ask, headers):
    body = ask(PUBLIC, RESIGNATION, headers)
    assert body["documents"]["status"] == "FOUND"
    assert "בכתב" in body["documents"]["text"]
    assert "מראש" in body["documents"]["text"]
    (citation,) = body["documents"]["citations"]
    assert citation["chunk_id"] == "PUB-KZ-RESIGN:realize:b1"
    assert citation["url"].startswith("https://www.kolzchut.org.il/")
    assert citation["access_date"] == "2026-12-20"
    assert not {"doc_id", "case_id", "clause", "version"} & citation.keys()
    assert "meeting" not in body
    assert all("case_id" not in e for e in body["evidence"]["chunks_retrieved"])


@pytest.mark.parametrize(("state", "retrieved"), [("partial", 1), ("complete", 2)])
@pytest.mark.parametrize("question", [PARKING, MEETING])
def test_public_unanswered_question_never_shows_a_meeting(ask, state, retrieved, question):
    body = ask(PUBLIC, question, {PUBLIC_STATE: state})
    assert body["documents"]["status"] == "NOT_ENOUGH_INFO"
    assert body["documents"]["citations"] == []
    assert body["documents"]["text"]
    assert "meeting" not in body
    assert len(body["evidence"]["chunks_retrieved"]) == retrieved


# Documents


@pytest.mark.parametrize(
    ("collection", "doc_id", "chunk_id", "days"),
    [
        (A, "A101-ADDENDUM", ADDENDUM, "45"),
        (A, "A101-CONTRACT", CONTRACT, "30"),
        (A, "A101-DRAFT-OLD", DRAFT, "60"),
        (B, "B202-CONTRACT", "B202-CONTRACT:p1:c4", "90"),
    ],
)
def test_document_opens_in_its_collection(client, collection, doc_id, chunk_id, days):
    response = client.get(f"/api/documents/{doc_id}", params={"collection": collection})
    assert response.status_code == 200
    body = response.json()
    assert body["is_stub"] is True
    assert body["doc_id"] == doc_id
    assert chunk_ids(body["passages"]) == [chunk_id]
    assert days in body["passages"][0]["text"]


def test_foreign_and_unknown_documents_are_indistinguishable(client):
    errors = []
    for collection, doc_id in [(A, "B202-CONTRACT"), (A, "NOPE"), (PUBLIC, "A101-CONTRACT")]:
        response = client.get(f"/api/documents/{doc_id}", params={"collection": collection})
        assert_error(response, 404, "DOCUMENT_NOT_FOUND")
        errors.append(response.json()["error"])
    assert errors[0] == errors[1] == errors[2]


def test_document_requires_a_known_collection(client):
    assert_error(client.get("/api/documents/A101-CONTRACT"), 422, "INVALID_COLLECTION")
    response = client.get("/api/documents/A101-CONTRACT", params={"collection": "case:X"})
    assert_error(response, 422, "INVALID_COLLECTION")


# Request errors


@pytest.mark.parametrize(
    ("payload", "code"),
    [
        ({"collection": A, "question": ""}, "INVALID_QUESTION"),
        ({"collection": A, "question": "  \n "}, "INVALID_QUESTION"),
        ({"collection": A, "question": "א" * 501}, "INVALID_QUESTION"),
        ({"collection": A}, "INVALID_QUESTION"),
        ({"collection": "case:C-303", "question": PAYMENT}, "INVALID_COLLECTION"),
        ({"question": PAYMENT}, "INVALID_COLLECTION"),
        ({"collection": A, "question": PAYMENT, "case_id": "B-202"}, "INVALID_REQUEST"),
    ],
)
def test_invalid_request_uses_error_envelope(client, payload, code):
    assert_error(client.post("/api/ask", json=payload), 422, code)


def test_validation_error_never_echoes_input(client):
    response = client.post("/api/ask", json={"collection": "private-text", "question": PAYMENT})
    assert "private-text" not in response.text


def test_500_character_question_is_valid_but_has_no_example(client):
    response = client.post("/api/ask", json={"collection": A, "question": "א" * 500})
    assert_error(response, 501, "STUB_NO_EXAMPLE")


def test_question_outside_its_collection_has_no_example(client):
    response = client.post("/api/ask", json={"collection": A, "question": RESIGNATION})
    assert_error(response, 501, "STUB_NO_EXAMPLE")


def test_unknown_stub_scenario_is_rejected(client):
    response = client.post(
        "/api/ask", json={"collection": A, "question": PAYMENT}, headers={GENERATION: "nope"}
    )
    assert_error(response, 422, "INVALID_REQUEST")


def test_unknown_route_and_method_use_error_envelope(client):
    assert_error(client.get("/api/nope"), 404, "NOT_FOUND")
    response = client.get("/api/ask")
    assert_error(response, 405, "METHOD_NOT_ALLOWED")
    assert response.headers["Allow"] == "POST"


def test_unexpected_failure_is_generic_and_labelled(monkeypatch):
    def explode(*args, **kwargs):
        raise RuntimeError("internal detail")

    monkeypatch.setattr(main, "build_answer", explode)
    client = TestClient(app, raise_server_exceptions=False)
    response = client.post("/api/ask", json={"collection": A, "question": PAYMENT})
    assert_error(response, 500, "INTERNAL_ERROR")
    assert "internal detail" not in response.text
    assert response.headers["X-Legal-Desk-Stub"] == "true"


# Published contract


def response_examples(spec, method, path, status="200"):
    content = spec["paths"][path][method]["responses"][status]["content"]
    return {key: item["value"] for key, item in content["application/json"]["examples"].items()}


def test_openapi_is_labelled_and_lists_exactly_four_endpoints(client):
    spec = client.get("/openapi.json").json()
    assert "stub" in spec["info"]["title"].lower()
    assert set(spec["paths"]) == {
        "/api/health",
        "/api/collections",
        "/api/ask",
        "/api/documents/{doc_id}",
    }
    assert "HTTPValidationError" not in spec["components"]["schemas"]


def test_openapi_ask_examples_cover_the_handoff_states_and_match_schema(client):
    examples = response_examples(client.get("/openapi.json").json(), "post", "/api/ask")
    assert set(examples) == {
        "at1_live",
        "at1_keyless",
        "at2_changed_meeting",
        "at3_no_meeting",
        "at4_not_found",
        "at5_scope_live",
        "at6_public_found",
        "at7_public_not_enough_info",
        "meeting_only",
        "meeting_only_no_meeting",
        "meeting_unavailable",
        "r1a_partial",
        "r1b_partial_no_meeting",
        "r1c_changed_meeting",
        "r1d_unavailable",
        "abstained",
        "llm_error",
        "invalid_output",
        "budget_exhausted",
    }
    for value in examples.values():
        AskResponse.model_validate(value)
        assert value["is_stub"] is True
    assert "documents" not in examples["meeting_only"]
    assert "meeting" not in examples["at4_not_found"]
    assert examples["at1_live"]["generation"]["fallback_reason"] is None


def test_openapi_publishes_a_typed_ask_response_with_optional_parts(client):
    schema = client.get("/openapi.json").json()["components"]["schemas"]["AskResponse"]
    assert set(schema["properties"]) == set(AskResponse.model_fields)
    assert set(schema["properties"]) - set(schema["required"]) == {"documents", "meeting"}
    for part in ("documents", "meeting"):
        assert '"null"' not in json.dumps(schema["properties"][part])
        assert "default" not in schema["properties"][part]


def test_openapi_examples_match_other_schemas(client):
    spec = client.get("/openapi.json").json()
    for value in response_examples(spec, "get", "/api/health").values():
        HealthResponse.model_validate(value)
    collections = response_examples(spec, "get", "/api/collections")
    assert set(collections) == {"partial", "complete"}
    for value in collections.values():
        CollectionsResponse.model_validate(value)
    for status in ("422", "500", "501"):
        for value in response_examples(spec, "post", "/api/ask", status).values():
            ErrorResponse.model_validate(value)


def test_openapi_requests_are_runnable(client):
    spec = client.get("/openapi.json").json()
    body = spec["paths"]["/api/ask"]["post"]["requestBody"]["content"]["application/json"]
    assert body["examples"]
    for example in body["examples"].values():
        assert client.post("/api/ask", json=example["value"]).status_code == 200


def test_schema_rejects_citations_on_a_missing_answer(ask):
    body = ask(A, COMBINED)
    body["documents"]["status"] = "NOT_FOUND"
    with pytest.raises(ValidationError):
        AskResponse.model_validate(body)


def test_schema_rejects_meeting_in_public_mode(ask):
    body = ask(PUBLIC, PARKING)
    body["meeting"] = ask(B, MEETING)["meeting"]
    with pytest.raises(ValidationError):
        AskResponse.model_validate(body)
