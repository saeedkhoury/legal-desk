"""Validate the packaged app independently of an npm build or a model download."""

import re
from pathlib import Path

from fastapi.testclient import TestClient

from backend.main import create_app
from evals.fixture_app import FixtureEncoder

ROOT = Path(__file__).resolve().parents[1]


def test_packaged_assets_are_self_contained():
    release = ROOT / "frontend/release"
    html = (release / "index.html").read_text(encoding="utf8")
    assert 'lang="he" dir="rtl"' in html
    files = re.findall(r'(?:src|href)="(/assets/[^"]+)"', html)
    assert len(files) >= 2
    for path in files:
        assert (release / path.lstrip("/")).is_file()
    assert any((release / "assets").glob("*.woff2"))


def test_browser_entry_and_real_document_api(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with TestClient(create_app(FixtureEncoder())) as client:
        html = client.get("/").text
        assert 'id="root"' in html
        for path in re.findall(r'(?:src|href)="(/assets/[^"]+)"', html):
            assert client.get(path).status_code == 200
        assert client.get("/api/health").json()["is_stub"] is False
        result = client.post(
            "/api/ask", json={"collection": "case:A-101", "question": "מהי תקופת ההודעה המוקדמת?"}
        ).json()
        assert "45" in result["documents"]["text"]
        assert result["generation"]["generated_by"] == "rules"
