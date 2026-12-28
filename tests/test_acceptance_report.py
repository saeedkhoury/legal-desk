import sys

import pytest

from evals import acceptance as suite


def test_partial_collection_blocks_at7_without_call():
    run = suite.Run.__new__(suite.Run)
    run.public = {"status": "PARTIAL"}
    assert run.check("AT-7", suite.P, suite.PARK)[0] == "BLOCKED"


@pytest.mark.parametrize(("status", "exit_code"), [("FAIL", 1), ("BLOCKED", 2), ("PASS", 0)])
def test_report_returns_status_and_separates_live(tmp_path, monkeypatch, status, exit_code):
    target = tmp_path / "report.md"
    monkeypatch.setattr(sys, "argv", ["acceptance", "--output", str(target)])
    monkeypatch.setattr(
        suite, "run", lambda live: [(k, q, e, "test", status) for k, _, q, e in suite.SCENARIOS]
    )
    assert suite.main() == exit_code
    report = target.read_text(encoding="utf8")
    assert report.count("| AT-") == 7 and report.count("| R1") == 4
    assert "Live Claude acceptance has not been run" in report


def test_setup_failure_does_not_leak_transport_details(monkeypatch):
    def fail(**kwargs):
        raise RuntimeError("private error text")

    monkeypatch.setattr(suite, "isolated", fail)
    rows = suite.run()
    assert len(rows) == 11 and all(r[-1] == "FAIL" for r in rows)
    assert "private error text" not in str(rows)
