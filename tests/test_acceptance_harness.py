import pytest

from evals.harness import CHANGED, INITIAL, cases, isolated, scheduled


def test_stub_contract_only():
    with isolated() as (client, change):
        cases(client, change, stub=True)


def test_wrong_date_fails():
    with pytest.raises(AssertionError):
        scheduled(
            {
                "meeting": {
                    "status": "SCHEDULED",
                    "read_id": "test",
                    "starts_at": INITIAL + ":00+03:00",
                }
            },
            CHANGED,
        )


def test_interrupt_preserves_other_server(tmp_path):
    import json
    import os

    import anyio

    from backend.mcp_client import get_next_meeting
    from evals.harness import PROBE, port, process
    from mcp_server.meetings import israel_time, set_meeting

    path = tmp_path / "unrelated.json"
    path.write_text(json.dumps({"A-101": None, "B-202": None}), encoding="utf-8")
    set_meeting(path, "A-101", israel_time(PROBE))
    before = path.read_bytes()
    number = port()
    env = dict(os.environ, LEGAL_DESK_MEETINGS_FILE=str(path), LEGAL_DESK_MCP_PORT=str(number))
    url = f"http://127.0.0.1:{number}/mcp"
    with process(["mcp_server.server"], env, number):
        with pytest.raises(InterruptedError), isolated() as (_, change):
            change(CHANGED)
            raise InterruptedError
        for _ in range(2):
            with isolated() as (client, change):
                cases(client, change, stub=True)
        assert anyio.run(lambda: get_next_meeting("A-101", url=url)).starts_at == israel_time(PROBE)
        assert path.read_bytes() == before
