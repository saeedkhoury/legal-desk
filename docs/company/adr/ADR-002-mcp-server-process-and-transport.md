# ADR-002: MCP server as a separate process over streamable HTTP

**Status:** Proposed. **Date:** 2026-12-18.

## Context
M-10 to M-12 require a real MCP client talking to the team's own MCP server, with the meeting read at question time. D-06 and the demo need a visible difference between "no meeting" and "the tool is down". M-03 allows exactly one tool.

## Decision
- Build the server with the official Python MCP SDK and expose **one read-only tool** `get_next_meeting(case_id)`.
- Run it as its own process on `127.0.0.1:8765` over **streamable HTTP**. The backend uses a real MCP client session against it.
- The server re-reads `data/mock/meetings.json` on every call and caches nothing.
- `dev.py start` starts both processes; stopping the MCP process makes the meeting part `UNAVAILABLE` while the document part still answers.
- **Fallback:** if the installed SDK version does not support this transport reliably, use stdio with the backend spawning the server, and keep the same tool contract. F2's first task decides, and records the SDK version.

## Alternatives considered
- Function call inside the backend: fails M-11 ("real MCP client").
- stdio spawned per call: no port, but start-up time risks the 500 ms p95 target and "stopping the server" has no meaning in the demo.
- SSE transport: older and being replaced by streamable HTTP in the SDK.

## Consequences
- A second process and a port to manage; the launcher hides it.
- The MCP call log (timing, case id, outcome) is a first-class piece of evidence for the "real MCP use" criterion.
- Binding to localhost only; the tool is read-only and validates its input.
