# ADR-006: Clean-clone packaging and the launcher

**Status:** Proposed. **Date:** 2026-12-18.

## Context
Graders get only a repository link and the README. The PRD target is at most three README steps and a first answer within 10 minutes on a machine without our environment. The lead's Python is 3.14 and the stack needs Node for the UI build.

## Decision
- **Python:** `requires-python = ">=3.11,<3.14"`; `.python-version` pins 3.12. `uv` is the recommended installer because it provisions the right Python by itself; a plain `venv` + `pip` path is documented.
- **One stdlib-only launcher `dev.py`** (no dependencies, works on macOS, Linux and Windows): `setup`, `start`, `test`, `acceptance`, `set-meeting`, `reset-demo`, `sources`.
- **UI:** `setup` runs `npm ci && npm run build` when Node 20+ exists. A prebuilt bundle is committed **on the release-candidate revision, before the clean-clone test**, and is used when Node is absent. The clean-clone test then runs on that exact revision, once without Node and once with it, and the tag is placed on the commit that was tested. Any change to release contents repeats the test. Mid-development, no build artifacts are committed.
- **Dependencies pinned** (lock file). The `tzdata` package is a dependency so time zones work on Windows.
- **README flow:** (1) `python dev.py setup`, (2) optional `export ANTHROPIC_API_KEY=…`, (3) `python dev.py start`.
- **CI** runs lint, unit tests, keyless acceptance and a secret scan on every pull request and on every push to `main`. Live acceptance runs locally and is committed as `test-results.md`.

## Alternatives considered
- Docker: heavier for a grader and unnecessary here.
- Poetry or conda: more install steps.
- Make: not available on Windows by default.

## Consequences
- A second-machine clean-clone test (by a non-author) is a hard gate before the release candidate.
- The committed bundle is a deliberate, documented exception that exists only at the tag.
