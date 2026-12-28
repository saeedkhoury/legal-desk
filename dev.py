"""Local launcher. Only setup requires uv on PATH."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PYTHON = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
HOOK = """#!/bin/sh
# Legal Desk pre-push
set -eu
cd "$(git rev-parse --show-toplevel)"
if test -x .venv/bin/python; then
    exec .venv/bin/python dev.py scan-secrets --hook "$1"
fi
exec .venv/Scripts/python.exe dev.py scan-secrets --hook "$1"
"""


def setup():
    hook = Path(
        subprocess.check_output(
            ["git", "rev-parse", "--git-path", "hooks/pre-push"], text=True
        ).strip()
    )
    if (
        subprocess.run(
            ["git", "config", "--get", "core.hooksPath"], check=False, capture_output=True
        ).returncode
        != 1
    ):
        raise SystemExit("Custom hooks path detected. Integrate the pre-push check manually.")
    if hook.is_symlink() or (hook.exists() and hook.read_text() != HOOK):
        raise SystemExit("Existing pre-push hook preserved. Review before installing.")
    subprocess.run(["uv", "sync", "--locked", "--python", "3.12"], check=True)
    hook.parent.mkdir(parents=True, exist_ok=True)
    if not hook.exists():
        with hook.open("x", newline="\n") as stream:
            stream.write(HOOK)
    hook.chmod(0o755)
    print("Dependencies and pre-push check ready.")


def start():
    """Run the meeting server and the API together. Ctrl+C stops both."""
    mcp = subprocess.Popen([PYTHON, "-m", "mcp_server.server"])
    try:
        return subprocess.call(
            [PYTHON, "-m", "uvicorn", "backend.main:app", "--host", "127.0.0.1", "--port", "8000"]
        )
    except KeyboardInterrupt:
        return 0
    finally:
        mcp.terminate()
        try:
            mcp.wait(timeout=5)
        except subprocess.TimeoutExpired:
            mcp.kill()


def main():
    os.chdir(ROOT)
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "command",
        choices=[
            "setup",
            "start",
            "test",
            "scan-secrets",
            "mcp",
            "set-meeting",
            "reset-demo",
            "sources",
            "acceptance",
        ],
    )
    args, options = parser.parse_known_args()
    if args.command == "scan-secrets":
        from tools.scan import scan

        return scan(options)
    if args.command in ("set-meeting", "reset-demo") and PYTHON.exists():
        return subprocess.call([PYTHON, "-m", "mcp_server.meetings", args.command, *options])
    if args.command == "sources" and PYTHON.exists():
        return subprocess.call([PYTHON, "-m", "backend.kb.public", *options])
    if args.command == "acceptance" and PYTHON.exists():
        return subprocess.call([PYTHON, "-m", "evals.acceptance", *options])
    if options:
        parser.error("unexpected arguments")
    if args.command == "setup":
        setup()
        return 0
    if not PYTHON.exists():
        raise SystemExit("Run python dev.py setup first.")
    if args.command == "test":
        for cmd in (
            ["ruff", "check", "dev.py", "tools", "backend", "mcp_server", "tests"],
            ["pytest", "-q"],
        ):
            if subprocess.call([PYTHON, "-m", *cmd]):
                return 1
        return 0
    if args.command == "mcp":
        return subprocess.call([PYTHON, "-m", "mcp_server.server"])
    return start()


if __name__ == "__main__":
    sys.exit(main())
