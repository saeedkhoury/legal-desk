# ADR-007: Claude usage, keys and budget

**Status:** Proposed. **Date:** 2026-12-18.

## Context
The total Claude spend must stay within about $10. The answer must be reproducible across three consecutive runs. The key must never reach Git. The model IDs in use are the current Claude 5 family.

## Decision
- **Models:** `claude-haiku-5-5` for development runs, `claude-sonnet-5-5` for the final acceptance runs, rehearsals and the demo. The model is read from `LEGAL_DESK_MODEL`, so a run records which model produced it in `test-results.md`.
- **Determinism:** temperature 0, forced structured output, a stable prompt, input chunks in a stable order.
- **Key:** only `ANTHROPIC_API_KEY` from the environment. No key means Evidence-Only mode. The key is never logged, never written to a file by our code, and `.env*` files are ignored.
- **Cost guard in code:** an output token cap per answer (default 700); an input cap by **characters** as well as by chunk count (Hebrew costs more tokens per character); a conservative token-based **pre-call cost estimate** from verified prices; and a **persistent spend ledger** in a stable per-user location outside the checkout (`LEGAL_DESK_STATE_DIR`, default `~/.legal-desk/spend.json`), so a restart, a fresh clone or a second checkout cannot reset it. The guard **reserves** the estimated cost under a file lock before each outbound attempt, including retries, and reconciles it with actual usage afterwards. A call that would exceed the machine's allowance is refused and the question falls back to Evidence-Only with a banner. Retries are counted.
- **The $10 is divided, not shared by hope:** each teammate gets a small development allowance on their own machine, and one machine holds the reserve for the final acceptance runs, the rehearsals and the demo. The split is recorded in the team plan.
- **Pricing:** not assumed here. F3 checks current prices before the first live run and records the estimate in `02-architecture.md` section 11.
- **Disclosure:** the README states that in live mode the question and the selected chunks are sent to the Claude API.

## Alternatives considered
- Always the larger model: simpler, but it spends the budget faster during development.
- A local model via Ollama: no key, but weaker Hebrew answers and a heavy setup; keyless mode already covers graders without a key.

## Consequences
- Final results must be produced on the final tier. Results from the cheaper tier are labelled as such and never counted toward the 7/7.
- A cap can degrade a long rehearsal to Evidence-Only; the banner makes that visible, and the cap is configurable for the demo.
