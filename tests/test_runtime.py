"""Offline integration with a deterministic encoder. Actual models run in acceptance."""

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app, split_question
from evals.fixture_app import FixtureEncoder
from evals.harness import COMBINED, PARTIAL, PAYMENT


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with TestClient(create_app(FixtureEncoder())) as client:
        yield client


def test_scoped_document_inventory(client):
    for key, n in (("A-101", 3), ("B-202", 1)):
        params = {"collection": "case:" + key}
        data = client.get("/api/documents", params=params).json()
        assert data["is_stub"] is False
        assert len(data["documents"]) == n
        for item in data["documents"]:
            assert set(item) == {"doc_id", "doc_name", "version", "signed", "doc_type"}
            doc = client.get("/api/documents/" + item["doc_id"], params=params).json()
            assert doc["collection"] == params["collection"] and doc["passages"]
    for params in ({}, {"collection": "public"}, {"collection": "case:Z-999"}):
        assert client.get("/api/documents", params=params).status_code == 422
    assert client.get("/api/documents/A101-CONTRACT?collection=case:B-202").status_code == 404


@pytest.mark.parametrize(
    ("q", "doc", "meeting"),
    [
        ("מתי הפגישה הבאה?", None, True),
        ("מתי הפגישה הבאה עם הלקוח?", None, True),
        (PARTIAL, PAYMENT, True),
        (PAYMENT, PAYMENT, False),
        (COMBINED, "מה תקופת ההודעה המוקדמת לפי ההסכם בתיק?", True),
    ],
)
def test_split(q, doc, meeting):
    assert split_question(q) == (doc, meeting)


def test_real_contract_no_model_no_meeting(client, monkeypatch):
    async def unexpected(*args):
        pytest.fail("meeting should not be requested")

    monkeypatch.setattr("backend.main.mcp_client.get_next_meeting", unexpected)
    for scope, q, status in (
        ("case:A-101", "מהי תקופת ההודעה המוקדמת?", "FOUND_CONFLICT_RESOLVED"),
        ("case:B-202", PAYMENT, "NOT_FOUND"),
        ("public", "האם יש למסור הודעת התפטרות בכתב ומראש?", "FOUND"),
        ("public", "מתי הפגישה הבאה?", "NOT_ENOUGH_INFO"),
    ):
        r = client.post("/api/ask", json={"collection": scope, "question": q}).json()
        assert r["documents"]["status"] == status
        assert "meeting" not in r and not r["is_stub"] and not r["generation"]["llm_invoked"]
        assert not r["evidence"]["chunks_sent"]
        assert all(
            (p.get("case_id") is None) == (scope == "public")
            for p in r["evidence"]["chunks_retrieved"]
        )


def test_keyless_integration_with_fixture_encoder():
    from evals.harness import cases, isolated

    with isolated(stub=False, application="evals.fixture_app:app") as (client, change):
        cases(client, change, stub=False)


def test_at5_captured_wire_order_with_simulated_claude(tmp_path, monkeypatch):
    import json

    import httpx

    from backend.rag import answer
    from backend.rag.client import generate
    from evals.harness import CROSS

    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-only")
    monkeypatch.setenv("LEGAL_DESK_STATE_DIR", str(tmp_path))
    monkeypatch.delenv("LEGAL_DESK_MODEL", raising=False)
    wire = []

    def post(url, **kw):
        data = json.loads(json.loads(kw["content"])["messages"][0]["content"])
        wire.extend(data["passages"])
        choice = {
            "abstain": False,
            "reason": "SUPPORTED",
            "claims": [{"kind": "quote", "chunk_id": "A101-ADDENDUM:p1:c2", "sentence_index": 0}],
        }
        return httpx.Response(
            200,
            request=httpx.Request("POST", url),
            json={
                "stop_reason": "end_turn",
                "content": [{"type": "text", "text": json.dumps(choice)}],
            },
        )

    monkeypatch.setattr(answer, "generate", lambda *a, **kw: generate(*a, post=post, **kw))
    with TestClient(create_app(FixtureEncoder())) as app:
        result = app.post("/api/ask", json={"collection": "case:A-101", "question": CROSS}).json()
    assert wire and wire == result["evidence"]["chunks_sent"]
    assert all(p["case_id"] == "A-101" for p in wire)
    assert result["generation"]["llm_outcome"] == "ok"
    assert "45" in result["documents"]["text"] and "90" not in result["documents"]["text"]
