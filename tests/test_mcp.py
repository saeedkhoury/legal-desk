"""T-20, T-21, T-22: meeting server, backend client and the external date-change helper.

Every test works on its own copy of the meetings file and its own server port, so the demo
file is never touched.
"""

import json
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import anyio
import httpx2
import pytest
from fastapi.testclient import TestClient
from mcp import Client

from backend import mcp_client
from backend.stub.app import app
from mcp_server import meetings, server

ROOT = Path(__file__).resolve().parent.parent
DEMO = ROOT / "data" / "mock" / "meetings.json"
# The starting state from spec.md, written here so the tests never depend on the demo file.
STARTING = {
    "A-101": {"starts_at": "2030-05-12T10:00:00+03:00", "timezone": "Asia/Jerusalem"},
    "B-202": None,
}


@pytest.fixture
def initial_file(tmp_path):
    path = tmp_path / "meetings.initial.json"
    path.write_text(json.dumps(STARTING, indent=2) + "\n", encoding="utf-8")
    return path


@pytest.fixture
def fixture_file(tmp_path, initial_file, monkeypatch):
    path = tmp_path / "meetings.json"
    shutil.copyfile(initial_file, path)
    monkeypatch.setenv("LEGAL_DESK_MEETINGS_FILE", str(path))
    return path


def call(case_id):
    async def run():
        async with Client(server.server) as client:
            return await client.call_tool(server.TOOL, {"case_id": case_id})

    return anyio.run(run)


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture
def live_server(fixture_file):
    """A real server process on a free port, reading the test's own fixture copy."""
    port = free_port()
    env = {
        **os.environ,
        "LEGAL_DESK_MEETINGS_FILE": str(fixture_file),
        "LEGAL_DESK_MCP_PORT": str(port),
    }
    process = subprocess.Popen(
        [sys.executable, "-m", "mcp_server.server"],
        cwd=ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        with socket.socket() as sock:
            if sock.connect_ex(("127.0.0.1", port)) == 0:
                break
        time.sleep(0.1)
    else:
        process.kill()
        pytest.fail("meeting server did not start")
    yield {"url": f"http://127.0.0.1:{port}/mcp", "file": fixture_file, "process": process}
    process.terminate()
    process.wait(timeout=10)


def ask(url, case_id="A-101", timeout=3.0):
    return anyio.run(lambda: mcp_client.get_next_meeting(case_id, url=url, timeout=timeout))


# T-20 · server


def test_exactly_one_read_only_tool():
    async def run():
        async with Client(server.server) as client:
            return (await client.list_tools()).tools

    tools = anyio.run(run)
    assert [tool.name for tool in tools] == ["get_next_meeting"]
    hints = tools[0].annotations
    assert hints.read_only_hint is True and hints.destructive_hint is False


def test_scheduled_meeting_in_israel_summer_time(fixture_file):
    result = call("A-101")
    data = result.structured_content
    assert not result.is_error
    assert data["status"] == "SCHEDULED" and data["case_id"] == "A-101"
    assert data["starts_at"] == "2030-05-12T10:00:00+03:00"
    assert data["timezone"] == "Asia/Jerusalem"
    assert data["read_id"] and data["read_at"]


def test_no_meeting_has_no_date(fixture_file):
    data = call("B-202").structured_content
    assert data["status"] == "NO_MEETING" and data["read_id"]
    assert "starts_at" not in data


def test_every_read_gets_a_new_read_id(fixture_file):
    ids = {call("A-101").structured_content["read_id"] for _ in range(3)}
    assert len(ids) == 3


@pytest.mark.parametrize("case_id", ["C-303", "a-101", "", "../A-101"])
def test_unknown_case_is_an_error_not_no_meeting(fixture_file, case_id):
    result = call(case_id)
    assert result.is_error
    assert result.structured_content == {"status": "ERROR", "code": "UNKNOWN_CASE"}


def test_file_is_read_again_on_every_call(fixture_file):
    assert call("A-101").structured_content["starts_at"].startswith("2030-05-12T10:00")
    meetings.set_meeting(fixture_file, *_at2())
    assert call("A-101").structured_content["starts_at"] == "2030-05-14T11:30:00+03:00"


@pytest.mark.parametrize(
    "content",
    [
        "{not json",
        json.dumps({"A-101": None}),
        json.dumps({"A-101": None, "B-202": None, "C-303": None}),
        json.dumps(
            {
                "A-101": {"starts_at": "2030-05-12T10:00:00", "timezone": "Asia/Jerusalem"},
                "B-202": None,
            }
        ),
        json.dumps(
            {
                "A-101": {"starts_at": "2030-05-12T10:00:00+02:00", "timezone": "Asia/Jerusalem"},
                "B-202": None,
            }
        ),
    ],
)
def test_damaged_file_is_an_error_never_no_meeting(fixture_file, content):
    fixture_file.write_text(content, encoding="utf-8")
    for case_id in ("A-101", "B-202"):
        result = call(case_id)
        assert result.is_error
        assert result.structured_content["code"] == "INVALID_MEETINGS_FILE"


def test_missing_file_is_an_error(fixture_file):
    fixture_file.unlink()
    assert call("A-101").structured_content["code"] == "INVALID_MEETINGS_FILE"


def test_server_binds_to_loopback_only():
    assert server.HOST == "127.0.0.1"


# T-22 · external helper


def _at2():
    case_id, local = meetings.AT2_CHANGE
    return case_id, meetings.israel_time(local)


def test_set_meeting_and_reset_change_only_the_given_file(fixture_file, initial_file):
    demo_before = DEMO.read_bytes() if DEMO.exists() else None
    meetings.set_meeting(fixture_file, *_at2())
    data = json.loads(fixture_file.read_text(encoding="utf-8"))
    assert data["A-101"]["starts_at"] == "2030-05-14T11:30:00+03:00"
    assert data["B-202"] is None
    meetings.reset(fixture_file, initial_file)
    assert fixture_file.read_bytes() == initial_file.read_bytes()
    assert (DEMO.read_bytes() if DEMO.exists() else None) == demo_before
    assert not list(fixture_file.parent.glob(".meetings-*"))


def test_offset_comes_from_the_time_zone():
    assert str(meetings.israel_time("2030-05-14 11:30").utcoffset()) == "3:00:00"
    assert str(meetings.israel_time("2030-01-14 11:30").utcoffset()) == "2:00:00"
    with pytest.raises(ValueError):
        meetings.israel_time("2030-03-29 02:30")  # skipped when clocks go forward


def test_helper_rejects_bad_input(fixture_file, initial_file):
    with pytest.raises(ValueError):
        meetings.set_meeting(fixture_file, "C-303", None)
    fixture_file.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError):
        meetings.set_meeting(fixture_file, *_at2())
    with pytest.raises(ValueError):
        meetings.reset(initial_file, initial_file)


def test_helper_cli_uses_the_file_option(fixture_file, initial_file):
    assert (
        meetings.main(
            [
                "set-meeting",
                "--file",
                str(fixture_file),
                "--case",
                "B-202",
                "--at",
                "2030-06-01 09:15",
            ]
        )
        == 0
    )
    assert json.loads(fixture_file.read_text())["B-202"]["starts_at"] == "2030-06-01T09:15:00+03:00"
    args = ["reset-demo", "--file", str(fixture_file), "--initial", str(initial_file)]
    assert meetings.main(args) == 0
    assert fixture_file.read_bytes() == initial_file.read_bytes()


def test_meeting_change_leaves_the_index_alone(fixture_file):
    api = TestClient(app)
    before = api.get("/api/health").json()
    meetings.set_meeting(fixture_file, *_at2())
    after = api.get("/api/health").json()
    keys = ("index_fingerprint", "index_builds")
    assert {k: before[k] for k in keys} == {k: after[k] for k in keys}


# T-21 · client over streamable HTTP


def test_client_reads_through_a_real_session(live_server):
    first = ask(live_server["url"])
    assert first.status == "SCHEDULED" and first.display == "12.05.2030 10:00"
    assert first.source == "mcp:get_next_meeting"
    none = ask(live_server["url"], "B-202")
    assert none.status == "NO_MEETING" and none.read_id != first.read_id


def test_at2_change_without_restarting_anything(live_server):
    pid = live_server["process"].pid
    first = ask(live_server["url"])
    meetings.set_meeting(live_server["file"], *_at2())
    second = ask(live_server["url"])
    assert second.display == "14.05.2030 11:30"
    assert second.read_id != first.read_id
    assert live_server["process"].pid == pid and live_server["process"].poll() is None


def test_stopped_server_is_unavailable_after_one_retry(live_server):
    live_server["process"].terminate()
    live_server["process"].wait(timeout=10)
    mcp_client.CALL_LOG.clear()
    result = ask(live_server["url"])
    assert result.status == "UNAVAILABLE" and result.retryable is True
    assert not hasattr(result, "read_id") and not hasattr(result, "starts_at")
    log = list(mcp_client.CALL_LOG)
    assert [c.attempt for c in log] == [1, 2]
    assert all(c.outcome == "UNAVAILABLE_RETRYABLE" and c.read_id is None for c in log)


def test_server_that_never_answers_times_out_and_retries():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        sock.listen()
        url = f"http://127.0.0.1:{sock.getsockname()[1]}/mcp"
        mcp_client.CALL_LOG.clear()
        started = time.monotonic()
        result = ask(url, timeout=0.5)
        elapsed = time.monotonic() - started
    assert result.status == "UNAVAILABLE"
    assert len(mcp_client.CALL_LOG) == 2 and elapsed < 5


def test_damaged_file_is_unavailable_without_retry(live_server):
    live_server["file"].write_text("{not json", encoding="utf-8")
    mcp_client.CALL_LOG.clear()
    assert ask(live_server["url"]).status == "UNAVAILABLE"
    assert [c.outcome for c in mcp_client.CALL_LOG] == ["INVALID_MEETINGS_FILE"]


def test_programming_errors_are_not_hidden(live_server, monkeypatch):
    async def broken(*args, **kwargs):
        raise KeyError("bug")

    monkeypatch.setattr(mcp_client, "_call_once", broken)
    with pytest.raises(KeyError):
        ask(live_server["url"])


def test_mixed_exception_group_is_not_retried():
    group = ExceptionGroup("x", [ConnectionRefusedError(), ValueError("bug")])
    assert mcp_client._is_retryable(ExceptionGroup("x", [ConnectionRefusedError()]))
    assert not mcp_client._is_retryable(group)


def test_unknown_case_reaches_the_backend_as_a_distinct_error(live_server):
    with pytest.raises(mcp_client.UnknownCaseError):
        ask(live_server["url"], "C-303")


def test_url_comes_from_the_environment(monkeypatch):
    monkeypatch.delenv("LEGAL_DESK_MCP_URL", raising=False)
    assert mcp_client.server_url() == "http://127.0.0.1:8765/mcp"
    monkeypatch.setenv("LEGAL_DESK_MCP_URL", "http://127.0.0.1:9999/mcp")
    assert mcp_client.server_url() == "http://127.0.0.1:9999/mcp"


# Review of PR #5 · retry classification and one accurate log entry per attempt


READ = {"read_id": "r1", "read_at": "2026-12-26T09:00:00+00:00"}


@pytest.mark.parametrize(
    "error",
    [
        TimeoutError(),
        ConnectionRefusedError(),
        ConnectionResetError(),
        BrokenPipeError(),
        httpx2.ConnectError("x"),
        httpx2.ReadError("x"),
        httpx2.ReadTimeout("x"),
        ExceptionGroup("g", [ConnectionRefusedError(), httpx2.ConnectError("x")]),
    ],
)
def test_timeouts_and_connection_failures_are_retryable(error):
    assert mcp_client._is_retryable(error)


@pytest.mark.parametrize(
    "error",
    [
        PermissionError(),
        FileNotFoundError(),
        OSError(),
        httpx2.LocalProtocolError("x"),
        httpx2.RemoteProtocolError("x"),
        ValueError(),
        ExceptionGroup("g", [ConnectionRefusedError(), FileNotFoundError()]),
        ExceptionGroup("g", [ExceptionGroup("h", [TimeoutError(), PermissionError()])]),
    ],
)
def test_other_errors_are_not_retryable(error):
    assert not mcp_client._is_retryable(error)


def run_with_reply(monkeypatch, reply=None, error=None, case_id="A-101"):
    """Call the client with a fixed reply or error, and return the log entries it made."""
    calls = []

    async def fake(url, case, timeout):
        calls.append(case)
        if error is not None:
            raise error
        return reply

    monkeypatch.setattr(mcp_client, "_call_once", fake)
    mcp_client.CALL_LOG.clear()
    try:
        result = anyio.run(lambda: mcp_client.get_next_meeting(case_id, url="http://unused"))
        raised = None
    except BaseException as exc:  # noqa: BLE001 - the test inspects what propagated
        result, raised = None, exc
    return result, raised, list(mcp_client.CALL_LOG), calls


def assert_one_failed_entry(log, calls):
    assert len(calls) == 1 and len(log) == 1
    assert log[0].outcome == "ERROR" and log[0].read_id is None and log[0].error


@pytest.mark.parametrize(
    "data, expected",
    [
        ({"status": "ERROR", "code": "UNKNOWN_CASE"}, mcp_client.UnknownCaseError),
        ({"status": "ERROR", "code": "SOMETHING_NEW"}, mcp_client.UnexpectedToolReply),
    ],
)
def test_tool_errors_are_logged_once_and_propagate(monkeypatch, data, expected):
    _result, raised, log, calls = run_with_reply(monkeypatch, {"is_error": True, "data": data})
    assert isinstance(raised, expected)
    assert_one_failed_entry(log, calls)


@pytest.mark.parametrize(
    "data",
    [
        {"status": "SCHEDULED", "case_id": "A-101", **READ},  # no time
        {
            "status": "SCHEDULED",
            "case_id": "A-101",
            **READ,
            "starts_at": "2030-05-12T10:00:00+03:00",
        },
        {
            "status": "NO_MEETING",
            "case_id": "A-101",
            **READ,
            "starts_at": "2030-05-12T10:00:00+03:00",
            "timezone": "Asia/Jerusalem",
        },
        {
            "status": "SCHEDULED",
            "case_id": "B-202",
            **READ,
            "starts_at": "2030-05-12T10:00:00+03:00",
            "timezone": "Asia/Jerusalem",
        },  # wrong case
        {"status": "NO_MEETING", "case_id": "A-101", "read_at": READ["read_at"]},  # no read_id
        {"status": "MAYBE", "case_id": "A-101", **READ},
    ],
)
def test_invalid_replies_are_never_logged_as_success(monkeypatch, data):
    result, raised, log, calls = run_with_reply(monkeypatch, {"is_error": False, "data": data})
    assert raised is not None and result is None
    assert_one_failed_entry(log, calls)


def test_programming_error_is_logged_once_and_propagates(monkeypatch):
    _result, raised, log, calls = run_with_reply(monkeypatch, error=KeyError("bug"))
    assert isinstance(raised, KeyError)
    assert_one_failed_entry(log, calls)
    assert log[0].error == "KeyError"


@pytest.mark.parametrize(
    "error",
    [
        PermissionError(),
        httpx2.LocalProtocolError("x"),
        ExceptionGroup("g", [ConnectionRefusedError(), FileNotFoundError()]),
    ],
)
def test_non_retryable_failures_are_not_retried(monkeypatch, error):
    _result, raised, log, calls = run_with_reply(monkeypatch, error=error)
    assert raised is error
    assert_one_failed_entry(log, calls)


def test_retryable_failures_are_logged_per_attempt(monkeypatch):
    result, raised, log, calls = run_with_reply(monkeypatch, error=ConnectionRefusedError())
    assert raised is None and result.status == "UNAVAILABLE"
    assert len(calls) == 2 and [c.attempt for c in log] == [1, 2]
    assert all(c.outcome == "UNAVAILABLE_RETRYABLE" and c.read_id is None for c in log)


def test_success_is_logged_once_with_its_read_id(monkeypatch):
    data = {
        "status": "SCHEDULED",
        "case_id": "A-101",
        **READ,
        "starts_at": "2030-05-12T10:00:00+03:00",
        "timezone": "Asia/Jerusalem",
    }
    result, raised, log, _calls = run_with_reply(monkeypatch, {"is_error": False, "data": data})
    assert raised is None and result.display == "12.05.2030 10:00"
    assert len(log) == 1 and log[0].outcome == "SCHEDULED" and log[0].read_id == "r1"
    assert log[0].error is None


def test_damaged_file_is_logged_once_without_read_id(monkeypatch):
    reply = {"is_error": True, "data": {"status": "ERROR", "code": "INVALID_MEETINGS_FILE"}}
    result, raised, log, calls = run_with_reply(monkeypatch, reply)
    assert raised is None and result.status == "UNAVAILABLE"
    assert len(calls) == 1 and len(log) == 1
    assert log[0].outcome == "INVALID_MEETINGS_FILE" and log[0].read_id is None
