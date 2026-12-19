# ADR-005: Evidence-first answering and Evidence-Only mode

**Status:** Proposed. **Date:** 2026-12-18.

## Context
The product must never answer from model memory (M-14), must keep two sources separate (M-13), must resolve conflicts by signature and explicit amendment and not by date (M-09), and must not pretend a model wrote text when none did (user decision, Stage 1).

## Decision
1. **Code decides the facts; Claude narrates them.** Retrieval, filtering, lineage expansion, conflict resolution (governing, overridden, excluded) and meeting formatting are deterministic code.
2. **One payload object** is built per question, hashed (SHA-256), asserted case-pure, logged, sent to Claude and rendered in the Evidence Inspector.
3. **Live mode:** the governing fact is rendered by code from the resolver's governing chunk. Then a single Claude call, temperature 0, with a forced schema in which the model writes **no prose**: `abstain`, or `claims[]` of `quote` (a chunk id and the index of a **whole sentence**; the model never supplies text, so truncated numbers and dropped negations are inexpressible) or `relation` (GOVERNS, OVERRIDDEN_BY, EXCLUDED_UNSIGNED, CONTEXT_ONLY, which must equal the resolver's result). The displayed answer is assembled by code from the governing-fact line, the whole-sentence quotes and code-templated Hebrew relation sentences, so no model-written sentence reaches the user and an unsupported non-numeric statement has no path in (M-14). Document text is passed as delimited data. Architecture 5.1 holds the generation-state table (abstained, skipped, error, invalid output, budget, keyless).
4. **Meeting part:** formatted by code from the MCP result. Claude never writes it.
5. **Evidence-Only mode** (no key, a Claude error, or an invalid output): the document part is a rule-based digest (verbatim governing passage plus a templated Hebrew explanation from reason codes), labelled as rule-based. A banner explains why.
6. **No relevant chunk:** `NOT_FOUND` or `NOT_ENOUGH_INFO` without calling Claude.
7. **Mode versus outcome.** The response carries the configured mode and, separately, a per-question generation record (`generated_by`, whether Claude was invoked, its outcome, any fallback reason). A deliberate no-call `NOT_FOUND` is valid in a live run. For the acceptance tests that require a generated answer, an unexpected fallback is a failure and is never counted as live evidence.

## Alternatives considered
- Let Claude decide which document governs: not provable, flaky tests, and it breaks M-09.
- Replay recorded answers when keyless: rejected by the team at Stage 1 (it would pretend live functionality).
- Let Claude write the meeting sentence: risks a changed date; the date is the point of AT-2.

## Consequences
- Tests can assert the payload and the status without trusting model prose.
- Evidence-Only mode doubles as the failure fallback, so a demo failure degrades gracefully.
- The prose is less fluent in Evidence-Only mode; the mode badge is always visible so this is honest.
