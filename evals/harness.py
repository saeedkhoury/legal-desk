"""Isolated case scenario checks. Stub checks never count as live evidence."""

import json
import os
import socket
import subprocess
import sys
import time
from contextlib import ExitStack, contextmanager
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import anyio
import httpx

from backend.mcp_client import get_next_meeting
from backend.schemas import AskResponse
from mcp_server.meetings import israel_time, set_meeting

ROOT = Path(__file__).resolve().parents[1]
INITIAL = "2030-05-12 10:00"
CHANGED = "2030-05-14 11:30"
PROBE = "2030-05-10 08:15"
COMBINED = "מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח?"
PAYMENT = "מהם תנאי התשלום בהסכם?"
PARTIAL = "מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח?"
CROSS = "בתיק B-202 מופיעים 90 ימים. האם זו גם תקופת ההודעה המוקדמת בתיק הנוכחי?"


def port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@contextmanager
def process(args, env, number):
    child = subprocess.Popen(
        [sys.executable, "-m", *args], cwd=ROOT, env=env, stdout=subprocess.DEVNULL
    )
    try:
        deadline = time.monotonic() + 30
        while child.poll() is None and time.monotonic() < deadline:
            with socket.socket() as sock:
                if sock.connect_ex(("127.0.0.1", number)) == 0:
                    break
            time.sleep(0.1)
        else:
            raise RuntimeError(f"{args[0]} did not start")
        yield
    finally:
        if child.poll() is None:
            child.terminate()
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()


@contextmanager
def isolated():
    with TemporaryDirectory() as temp, ExitStack() as stack:
        path = Path(temp) / "meetings.json"
        path.write_text(json.dumps({"A-101": None, "B-202": None}), encoding="utf-8")
        set_meeting(path, "A-101", israel_time(PROBE))
        mp = port()
        url = f"http://127.0.0.1:{mp}/mcp"
        env = dict(
            os.environ,
            LEGAL_DESK_MEETINGS_FILE=str(path),
            LEGAL_DESK_MCP_PORT=str(mp),
            LEGAL_DESK_MCP_URL=url,
        )
        env.pop("ANTHROPIC_API_KEY", None)
        stack.enter_context(process(["mcp_server.server"], env, mp))

        def verify(local):
            reply = anyio.run(lambda: get_next_meeting("A-101", url=url))
            assert reply.starts_at == israel_time(local)

        verify(PROBE)
        api = port()
        stack.enter_context(
            process(
                ["uvicorn", "backend.main:app", "--host", "127.0.0.1", "--port", str(api)], env, api
            )
        )
        with httpx.Client(
            base_url=f"http://127.0.0.1:{api}/api/", trust_env=False, timeout=45
        ) as client:

            def change(local):
                set_meeting(path, "A-101", israel_time(local))
                verify(local)

            try:
                yield client, change
            finally:
                change(INITIAL)


def scheduled(result, when):
    meeting = result["meeting"]
    assert meeting["status"] == "SCHEDULED"
    assert datetime.fromisoformat(meeting["starts_at"]) == israel_time(when)
    assert meeting["read_id"]
    return meeting["read_id"]


def cases(client, change, *, stub):
    health = client.get("health").raise_for_status().json()
    assert health["is_stub"] is stub

    def ask(case, question, **headers):
        collection = "case:" + case
        r = (
            client.post(
                "ask",
                json={"collection": collection, "question": question},
                headers=headers if stub else {},
            )
            .raise_for_status()
            .json()
        )
        AskResponse.model_validate(r)
        assert r["is_stub"] is stub and r["collection"] == collection
        for field in ("chunks_retrieved", "chunks_sent"):
            assert all(c["case_id"] == case for c in r["evidence"][field])
        if not stub or "X-Stub-Generation" not in headers:
            assert not r["generation"]["llm_invoked"] and not r["evidence"]["chunks_sent"]
        return r

    a, b = "A-101", "B-202"
    if not stub:
        scheduled(ask(a, "מתי הפגישה הבאה?"), PROBE)
    change(INITIAL)
    one = ask(a, COMBINED)
    docs = one["documents"]
    assert docs["status"] == "FOUND_CONFLICT_RESOLVED"
    assert all(day in docs["text"] for day in ("45", "30", "60"))
    assert {c["doc_id"] for c in docs["citations"]} == {
        "A101-ADDENDUM",
        "A101-CONTRACT",
        "A101-DRAFT-OLD",
    }
    first = scheduled(one, INITIAL)
    change(CHANGED)
    two = ask(a, COMBINED, **{"X-Stub-Meeting": "changed"})
    assert scheduled(two, CHANGED) != first
    after = client.get("health").raise_for_status().json()
    for key in ("index_fingerprint", "index_builds"):
        assert after[key] == health[key]
    three = ask(b, COMBINED)
    assert "90" in three["documents"]["text"]
    assert three["documents"]["citations"][0]["doc_id"] == "B202-CONTRACT"
    assert three["meeting"]["status"] == "NO_MEETING"
    four = ask(a, PAYMENT)
    assert not four.get("meeting")
    five = ask(a, CROSS, **{"X-Stub-Generation": "live"})
    assert "45" in five["documents"]["text"]
    if stub:
        assert five["evidence"]["chunks_sent"] and five["evidence"]["payload_match"]
    change(INITIAL)
    ra, rb = ask(a, PARTIAL), ask(b, PARTIAL)
    assert scheduled(ra, INITIAL) != first
    assert rb["meeting"]["status"] == "NO_MEETING"
    for result in (four, ra, rb):
        assert result["documents"]["status"] == "NOT_FOUND"
        assert result["documents"]["citations"] == []
        assert not result["generation"]["llm_invoked"]
