# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Decided before design (ADR-001 in `docs/company/adr/`): React + TypeScript + Vite for the interface, a Python (FastAPI) backend, a separate MCP server. Hebrew, right-to-left. Runs locally in a desktop browser from README steps; no hosting. The interface is built against the OpenAPI contract of the backend.

## Users

- **Lawyer (primary, simulated):** an attorney preparing for a meeting with a client. Wants the contract's notice period and the date of the next meeting in one answer instead of reading every document. Distrusts any answer that has no source.
- **Grader (decisive in practice):** course staff evaluating the repository. Checks that the spec matches the implementation, that citations are exact, that the MCP call is real, that missing data is handled honestly, and that the project runs from a clean clone per the README.
- **Presenter (team):** one of three teammates in a 5-minute live demo. Needs a flow that is scripted, resettable and cannot fail on stage.

## Product Purpose

Legal Desk is a Hebrew, right-to-left assistant for a lawyer about to meet a client. The lawyer picks a case and asks a question. The answer is built from two sources that never blur: what the case documents say (retrieved from the documents, cited to document, page and clause) and when the next meeting is (read live from an MCP tool). Every claim is traceable and the lawyer can inspect exactly which passages the model was given. It is a college final project (Kinneret College, AI-assisted software development), treated as a real legal-technology product inside its limits: two mock cases, one MCP tool, mock data only. Success: all seven acceptance tests pass in live mode and the project is submitted on time (5.1.2027).

## Positioning

Sources or silence. Where a generic assistant answers fluently from memory, Legal Desk shows the exact passage behind every statement, explains which of two conflicting documents governs and why (a signed addendum over the original contract, an unsigned draft excluded), shows the real passages sent to the model, and tells "nothing found" apart from "the service failed". Without an API key it still works in a labelled Evidence-Only mode with real retrieval, citations and live MCP data, and no generated prose.

## Operating Context

- A desktop browser on a lawyer's or presenter's laptop, in Hebrew, right to left, in Israel time.
- Two mock cases: A-101 (contract 30 days, signed addendum 45 days that governs, unsigned old draft 60 days; next meeting 12.05.2030 10:00, changed live in the demo to 14.05.2030 11:30) and B-202 (90 days, no meeting scheduled). A separate, clearly labelled public-guidance mode on employment notice periods, never mixed with case documents.
- The demo changes the meeting date in the mock data from outside the tool, then asks again. The answer must change without rebuilding any index.
- Documents are Markdown with front-matter (signed status, version, amendments) and clause-level chunks.

## Capabilities and Constraints

- Answer states (exact vocabulary): FOUND, FOUND_CONFLICT_RESOLVED, NOT_FOUND, SCHEDULED, NO_MEETING, UNAVAILABLE, NOT_ENOUGH_INFO, plus the mode badges LIVE and EVIDENCE_ONLY and the banner LLM_UNAVAILABLE.
- Surfaces required by the PRD: ask screen with the answer card (document part and meeting part), interactive citations that open the source with the passage highlighted, an Evidence Inspector listing the exact chunks supplied to the model, a version comparison for conflicting documents, live MCP status and timings, and designed loading, empty and error states.
- The model writes no free prose. The answer text is assembled by code from a governing-fact line, whole-sentence quotes and templated relation sentences, so the interface renders structured parts, not a chat transcript.
- Case isolation is visible: the selected case is always shown, and passages from another case never appear.
- Stretch only after the core is stable (not designed now): seeded lawyer login, SQLite persistence, case-isolated multi-turn conversations.
- Out of scope: office management, real client data, payments, accounts in v1, mobile layouts.

## Brand Commitments

**Legal Desk** · Follow the [original white and blue RTL screens](docs/company/03-design/handoff.md). Saeed leads styling and Tamer leads interaction. Both review UI/UX.

## Evidence on Hand

Mock case documents are written by the team (the four passages prescribed by the teacher are used verbatim). No real clients, testimonials, case studies, customer counts or benchmarks exist, and none may be invented. The public sources (government or public-authority guidance on notice periods) have not been chosen or verified yet. Screens must be designed on the mock data above.

## Product Principles

1. **Sources or silence.** No source, no answer. Never from model memory.
2. **Show the evidence.** The lawyer can see and open the exact passages behind every claim.
3. **Two sources never blur.** Documents define the contract; the tool defines the meeting. They look and read differently.
4. **Missing is not broken.** "Nothing found" and "the service failed" look and read differently.
5. **Calm and professional.** Hebrew first, restrained, simple to use; quality of the Hebrew RTL interface is not traded away for optional features.

## Accessibility & Inclusion

WCAG 2.2 AA: contrast, full keyboard use, visible focus, `lang="he"` and `dir="rtl"`, labelled citations, reduced motion respected. Lighthouse accessibility target 95 or more on the main screens.
