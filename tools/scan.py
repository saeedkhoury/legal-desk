"""Inspect outgoing Git objects without writing patches or echoing matched data."""

import os
import re
import subprocess
import sys

SECRET = re.compile(
    rb"sk-ant-[A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    rb"""|(?i:(?:api_key|secret|token|password)[a-z_]*["']?\s*[:=]\s*["']?[a-z0-9/_+=.-]{16,})"""
)
ZERO = "0" * 40


def git(*args):
    return subprocess.run(
        ["git", "--no-replace-objects", *args],
        check=True,
        capture_output=True,
        stdin=subprocess.DEVNULL,
        timeout=60,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
    ).stdout


def oid(value):
    if not re.fullmatch("[0-9a-f]{40}", value):
        raise ValueError
    return value


def ranges(args):
    if len(args) == 3 and args[0] == "--range":
        return [(oid(args[1]), oid(args[2]))]
    if args not in ([], ["--hook", "origin"]):
        raise ValueError
    git("fetch", "--quiet", "--no-tags", "origin", "refs/heads/main:refs/remotes/origin/main")
    base = oid(git("rev-parse", "--verify", "refs/remotes/origin/main").decode().strip())
    if not args:
        return [(base, oid(git("rev-parse", "HEAD").decode().strip()))]
    updates = []
    for line in sys.stdin:
        _, local, ref, remote = line.split()
        if not ref.startswith("refs/heads/") or oid(local) == ZERO:
            raise ValueError
        updates.append((base if oid(remote) == ZERO else remote, local))
    return updates


def scan(args):
    try:
        if git("rev-parse", "--is-shallow-repository").strip() != b"false":
            raise ValueError
        objects = set()
        for base, head in ranges(args):
            for commit in (base, head):
                if git("cat-file", "-t", commit).strip() != b"commit":
                    raise ValueError
            outgoing = git(
                "rev-list", "--objects", "--no-object-names", f"{base}..{head}"
            ).splitlines()
            if not outgoing:
                raise ValueError
            objects.update(outgoing)
        if not objects:
            raise ValueError
        for obj in objects:
            # Include commit messages and tree names as well as new blobs.
            if SECRET.search(git("cat-file", "-p", oid(obj.decode()))):
                print("Possible credential detected. Push blocked.", file=sys.stderr)
                return 1
    except (OSError, ValueError, subprocess.SubprocessError):
        print("Cannot verify outgoing history. Push blocked.", file=sys.stderr)
        return 1
    print("scan clean")
    return 0
