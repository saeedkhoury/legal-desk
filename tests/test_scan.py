import io
import subprocess
import sys
from pathlib import Path

import pytest

from tools import scan

FAKE = "sk-" + "ant-" + "X" * 25


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def commit(content):
    Path("sample").write_text(content)
    git("add", "sample")
    git("commit", "-qm", "test")
    return git("rev-parse", "HEAD")


@pytest.fixture
def history(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    git("init", "-q", "-b", "main")
    git("config", "user.name", "Fixture")
    git("config", "user.email", "fixture@example.invalid")
    git("config", "commit.gpgsign", "false")
    base = commit("base")
    git("remote", "add", "origin", str(tmp_path))
    git("switch", "-qc", "work")
    return base


def test_intermediate_commit_blocks_hook(history, monkeypatch, capsys):
    commit(FAKE)
    head = commit("clean again")
    monkeypatch.setattr(
        sys, "stdin", io.StringIO(f"refs/heads/work {head} refs/heads/work {scan.ZERO}\n")
    )
    before = set(Path.cwd().iterdir())
    assert scan.scan(["--hook", "origin"]) == 1
    out, err = capsys.readouterr()
    assert "Possible credential" in err and "clean" not in out
    assert FAKE not in out + err
    assert set(Path.cwd().iterdir()) == before


def test_merge_only_secret(history):
    commit("work")
    git("switch", "-qc", "other", history)
    Path("other").write_text("other")
    git("add", "other")
    git("commit", "-qm", "other")
    git("switch", "-q", "work")
    git("merge", "--no-commit", "other")
    commit(FAKE)
    head = commit("clean again")
    assert scan.scan(["--range", history, head]) == 1


def test_clean_and_empty(history):
    assert scan.scan([]) == 1
    commit("ANTHROPIC_API_KEY=\napi key\nPASSWORD=\n")
    assert scan.scan([]) == 0


def test_unreachable(history, capsys):
    commit("safe")
    git("remote", "set-url", "origin", str(Path.cwd() / "missing"))
    assert scan.scan([]) == 1
    assert "clean" not in capsys.readouterr().out


@pytest.mark.parametrize("error", [PermissionError(), subprocess.CalledProcessError(2, "git")])
def test_unreadable_object(history, monkeypatch, capsys, error):
    head = commit("safe")
    original = scan.git

    def fail_read(*args):
        if args[:2] == ("cat-file", "-p"):
            raise error
        return original(*args)

    monkeypatch.setattr(scan, "git", fail_read)
    assert scan.scan(["--range", history, head]) == 1
    assert "clean" not in capsys.readouterr().out
