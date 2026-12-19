---
name: desk-checks
description: Audit Legal Desk acceptance scenarios AT-1 through AT-7, RAG evidence, MCP freshness or test results against project requirements.
---

Read HANDOFF.md first, then AGENTS.md and the assigned member's file under docs/handoffs/. Use the confirmed owner and requested scope from the conversation or this input — $ARGUMENTS
Ask if ownership is unclear. Follow the repository session checks. This review returns findings in chat. Do not edit files, change Git state, send messages or assign commitments.

Use docs/company/01-traceability.md, docs/company/02-architecture.md and the latest spec.md on main when available. Label draft-only expectations. Review the requested scenarios, defaulting to all seven. Inspect existing evidence without changing fixtures or calling paid services.

- AT-1 requires 45 days from the signed amendment. Explain the 30-day contract and excluded 60-day draft with separate sources. Check the independent MCP meeting.
- AT-2 requires the external mock change from 12 May 2030 10:00 to 14 May 2030 11:30 Israel time, a fresh call, unchanged index fingerprint and index_builds, and separate evidence of zero ingestion calls.
- AT-3 requires B-202 at 90 days and NO_MEETING. Distinguish tool failure.
- AT-4 requires NOT_FOUND and zero payment citations.
- AT-5 requires a nonempty actual model payload containing only A-101 passages. A correct answer alone cannot prove isolation.
- AT-6 and AT-7 require verified public evidence or explicit abstention respectively. No case data or MCP. AT-7 has zero citations.

For each scenario report input, expected, observed, mode, evidence location, pass/fail/untested, and next owner. Separate live results, Evidence-Only and simulated previews. Never count a draft, missing trace or replay as a live pass.
