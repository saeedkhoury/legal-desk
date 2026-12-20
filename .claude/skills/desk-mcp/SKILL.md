---
name: desk-mcp
description: "Review the Legal Desk MCP server and meeting flow: one read-only get_next_meeting tool, no cache, Israel-time output, failure handling and the AT-2 date-change freshness test."
---

Read HANDOFF.md first, then AGENTS.md and the assigned member's file under docs/handoffs/. Use the confirmed owner and requested scope from the conversation or this input — $ARGUMENTS
Ask if ownership is unclear. Follow the repository session checks. This review returns findings in chat. Do not edit files, change Git state, send messages or assign commitments.

Read docs/company/02-architecture.md sections 4.3, 5.2 and 6, docs/company/01-traceability.md and the latest spec.md on main when it exists. If the course brief is present locally, read only its page 2 and 3 passages on the meeting tool, and never copy any contact detail from it. Inspect existing code and logs. Do not start a server, edit the meetings file or call a paid service unless the user asks.

Check each rule and mark it verified, contradicted or untested, with the file and line or the log that shows it:
- **One tool, read only.** Exactly one tool, `get_next_meeting(case_id)`, is registered, and a test lists the tools and asserts a count of one. No tool writes, deletes or edits a meeting. Input is validated.
- **Result shapes.** A scheduled meeting returns an ISO 8601 time with its offset and the Asia/Jerusalem zone. A case without one returns NO_MEETING with no date. An unknown case id is an `UNKNOWN_CASE` error and never NO_MEETING.
- **Israel time.** 12 May 2030 and 14 May 2030 are summer time, +03:00. The display and the stored value agree.
- **Fresh on every call.** The server re-reads the meetings file and validates it on each call and holds no cache. The meeting is never part of the documents or the index. The backend never caches a meeting either.
- **Change in the data, not the tool.** The AT-2 date change (12.05.2030 10:00 to 14.05.2030 11:30) is made in the mock file by an external helper, then reset. The tool cannot make it. After the change, the same question gives the new time with a new call log, an unchanged notice period and citation, an unchanged index fingerprint and build counter, and zero ingestion calls recorded separately.
- **Failure is not absence.** The backend calls with a 3 second timeout and retries once on timeout or connection error, then reports UNAVAILABLE. The interface offers retry for UNAVAILABLE and shows NO_MEETING as a normal answer with no retry. Each call logs case id, duration and outcome.
- **Separation.** The meeting is shown apart from the document answer, with tool attribution and call time. Code formats it; the model never writes or rephrases a date. Public mode never calls the tool. Evidence-Only still makes the live call.
- **Local only.** The server binds to 127.0.0.1 and exposes nothing else.

Report per rule: expected, observed, evidence location, status and next owner. A screenshot cannot prove freshness; require the call log or trace. Name every check you could not run.
