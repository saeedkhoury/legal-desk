"""Local semantic routing with no network access or model download."""

import json
from unittest.mock import Mock

import httpx
import pytest

from backend.kb import semantic as sem
from backend.kb.resolver import resolve
from evals.fixture_app import FixtureEncoder
from tools import retrieval_eval as ev


def client(monkeypatch, label, *, digest=None, done=True):
    requests = []

    def respond(request):
        assert request.url.host == "127.0.0.1" and request.url.port == 11434
        requests.append(request)
        if request.url.path == "/api/tags":
            return httpx.Response(
                200, json={"models": [{"name": sem.MODEL, "digest": digest or sem.DIGEST}]}
            )
        assert request.url.path == "/api/chat"
        return httpx.Response(
            200,
            json={
                "done": done,
                "done_reason": "stop",
                "model": sem.MODEL,
                "message": {"content": json.dumps(label)},
            },
        )

    original = httpx.Client

    def build(**kwargs):
        assert kwargs["trust_env"] is False
        return original(transport=httpx.MockTransport(respond), **kwargs)

    monkeypatch.setattr(sem.httpx, "Client", build)
    return requests


@pytest.fixture
def index():
    return ev.build(FixtureEncoder(), False)


def scorer():
    return Mock(scores=lambda query, texts: [7.0 if "90" in t or "45" in t else 2.0 for t in texts])


@pytest.mark.parametrize("case", ["case:A-101", "case:B-202"])
def test_topics_and_isolation(index, case, monkeypatch):
    docs = [c for c, _ in index.rows(case)]
    ids = [i for topic in sem.CATALOG[case].values() for i in topic.chunks]
    assert sorted(ids) == sorted(c.chunk_id for c in docs)
    monkeypatch.setattr(sem.facets, "supports", lambda *_: False)
    requests = client(monkeypatch, "PERIOD")
    hits, selected, _ = sem.retrieve_semantic(index, case, "מה אורך ההודעה המוקדמת?", scorer())
    assert len(hits) == 3
    assert all(s.chunk.collection == case for s in selected)
    governing = resolve(case, [s.chunk for s in selected], docs).leading.governing
    assert ("45" if case == "case:A-101" else "90") in governing.text
    body = json.loads(requests[1].content)
    assert body["stream"] is False and body["think"] is False
    assert all(c.text not in str(body) for c in docs)
    assert set(body["format"]["enum"]) <= {sem.NONE, *sem.CATALOG[case]}
    assert body["messages"][-1]["role"] == "user"


def test_reject_strong_irrelevant_hits(index, monkeypatch):
    client(monkeypatch, sem.NONE)
    hits, selected, excluded = sem.retrieve_semantic(
        index, "case:B-202", "מה כתוב על נסיעות?", scorer()
    )
    assert not selected and len(excluded) == len(hits) == 3


@pytest.mark.parametrize("label", ["ACCESS", "arbitrary", None, {"label": "PERIOD"}])
def test_bad_classification_is_a_service_failure(monkeypatch, label):
    client(monkeypatch, label)
    with pytest.raises(ValueError):
        sem.classify("case:A-101", "test")


def test_model_mismatch_prevents_transmission(monkeypatch):
    requests = client(monkeypatch, "PERIOD", digest="other")
    with pytest.raises(RuntimeError):
        sem.classify("case:A-101", "test")
    assert len(requests) == 1


def test_incomplete_response(monkeypatch):
    client(monkeypatch, sem.NONE, done=False)
    with pytest.raises(ValueError):
        sem.classify("case:A-101", "test")


def test_no_evidence_means_no_generation(monkeypatch):
    from backend import main

    monkeypatch.setenv("LEGAL_DESK_BGE", "semantic")
    client(monkeypatch, sem.NONE)
    monkeypatch.delenv("LEGAL_DESK_EXPERIMENTAL_RETRIEVAL", raising=False)
    monkeypatch.setattr(main, "verified_folder", lambda: None)
    scorer = Mock(scores=lambda q, texts: [7] * (len(texts) - 1) + [-8])
    monkeypatch.setattr(main, "BGEReranker", lambda _: scorer)
    generate = Mock(side_effect=AssertionError("Unexpected generation"))
    monkeypatch.setattr("backend.rag.answer.generate", generate)
    service = main.Service(FixtureEncoder())
    part = service.documents("case:B-202", "מי משלם את הוצאות הדואר הרשום?", "LIVE")
    assert part.documents.status == "NOT_FOUND"
    assert not part.documents.citations and not part.evidence.chunks_sent
    generate.assert_not_called()


def test_agreement_skips_classifier(index, monkeypatch):
    requests = client(monkeypatch, sem.NONE)
    _, selected, _ = sem.retrieve_semantic(
        index, "case:B-202", "מהי תקופת ההודעה המוקדמת?", scorer()
    )
    assert selected and not requests
