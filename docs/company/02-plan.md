# Legal Desk: Implementation Plan

**Status: DRAFT v0.1 for the Stage 2 gate. Not approved.** Date: 2026-12-18. This is the company-level plan. The teacher-facing `plan.md` at the repository root is derived from it (task T-02) and is committed after `spec.md`.

**Package reviewed together:** [00-brief.md](00-brief.md) · [01-prd.md](01-prd.md) · [01-traceability.md](01-traceability.md) · [01-roadmap.md](01-roadmap.md) · [02-architecture.md](02-architecture.md) · ADRs [001](adr/ADR-001-stack-and-shape.md), [002](adr/ADR-002-mcp-server-process-and-transport.md), [003](adr/ADR-003-file-based-kb-and-case-filtered-index.md), [004](adr/ADR-004-hebrew-retrieval-embeddings.md), [005](adr/ADR-005-evidence-first-answering.md), [006](adr/ADR-006-clean-clone-packaging.md), [007](adr/ADR-007-claude-usage-and-budget.md) · who does what: [02-team-plan.md](02-team-plan.md).

## 1. Scope baseline and capacity

The plan has two tiers inside the tasks:

- **Core** = the "smaller release" the roadmap proposes: every mandatory item, the D-01 quality floor, the **full D-03** (relevance scores and payload-hash match, because the approved acceptance criteria and the roadmap's "never cut" list require them), D-06, D-07, D-10, with simple versions of D-02 and D-04.
- **Upgrade** = the richer versions of D-02 (open the document and highlight the passage, +2 h) and D-04 (side-by-side comparison, +3 h). **+5 h** in total. Cut first.

P2 (about 11 h) and stretch (about 20 h) are listed but not scheduled. Hours are rough estimates assuming AI-assisted development; review and decisions are still human time.

### Capacity rebaseline (honest numbers, recomputed after Codex round 2)

**Method.** Every window starts on **Fri 18 Dec 2026** (the day Stage 2 started) and is counted in calendar days, converted to weeks (days divided by 7), times three people, times the weekly hours per person. Windows end at the end of the day before the freeze, or on Sun 3 Jan for the total. These are planning estimates, not commitments; each person's real availability is an open question for the team.

| Window | Days | Weeks | Team hours at 8 to 10 h per person per week | Team hours at 14 h per person per week |
|:--|:--|:--|:--|:--|
| 18 to 27 Dec (freeze Mon 28 Dec) | 10 | 1.43 | about 34 to 43 | about 60 |
| 18 to 30 Dec (freeze Thu 31 Dec) | 13 | 1.86 | about 45 to 56 | about 78 |
| 18 to 29 Dec (freeze Wed 30 Dec) | 12 | 1.71 | about 41 to 51 | about 72 |
| 18 Dec to 3 Jan (total before the submit day) | 17 | 2.43 | about 58 to 73 | about 102 |

| Scope measure | Hours |
|:--|:--|
| Scheduled tasks, including the mandatory rehearsals (T-73) | 86 |
| **Core** (86 minus the 5 h upgrade) | **81** |
| Core work that must land before the freeze (Core minus T-70 to T-73, which happen after it) | **72** |

At 8 to 10 h per person per week with the freeze on Mon 28 Dec, the pre-freeze shortfall is about **29 to 38 h** (72 needed against about 34 to 43), and the total shortfall to 3 Jan is about 8 to 23 h (81 against about 58 to 73).

Options (all numbers are rough, and only the CEO can choose):

| Option | Pre-freeze capacity vs 72 h needed | Total to 3 Jan vs 81 h | Notes |
|:--|:--|:--|:--|
| **A. About 14 h per person per week until the Mon 28 Dec freeze, then 8 to 10 h** | about 60, short by about 12 | about 84 to 90 if the last week is 8 to 10 h, so about 3 to 9 h spare | Still short before the freeze; needs about 17 h per person per week to reach 72 by 27 Dec |
| **B. 14 h per person per week and the freeze on Wed 30 Dec** | about 72, no slack | about 90 or more | Fits Core exactly; a thin hardening window of 30 Dec to 3 Jan plus the Tue 5 Jan buffer |
| **C. 8 to 10 h, freeze Thu 31 Dec** | about 45 to 56, short by about 16 to 27 | about 58 to 73, short by 8 to 23 | Does not fit Core; needs scope cuts as well |
| **D. Cut scope** | Little is left to cut automatically | Depends | Core already excludes the only eligible optional items (D-02 and D-04, the 5 h upgrade), and P2 and stretch are unscheduled. The never-cut list (P0, the D-01 quality floor, D-03, D-06, D-07, D-10) cannot be cut by this plan; reducing any of them is an explicit CEO scope decision that names which acceptance criterion changes |

**Per-owner check (Option B).** The aggregate fits, but hours are not interchangeable. Core work before the freeze is **Saeed 28 h, Lozan 22 h, Tamer 22 h**, against 24 h each at 14 h per person per week over the 12-day window. Saeed is **4 h over** and owns the critical path. Option B therefore holds only with a redistribution such as the following, which is a proposal and **not applied** to the task owners until the team agrees: move T-42 (Evidence-Only digest, 2.5 h) to Lozan and T-43 (API endpoints, 1 h) to Tamer, which gives Saeed 24.5 h, Lozan 24.5 h and Tamer 23 h. Everyone is then within 0.5 h of capacity and there is still no slack. The team plan already notes that Lozan can take T-42 and Tamer can take T-43.

**Recommendation:** B, with the redistribution above and a teammate-hours check on Sun 20 Dec: if the team confirms about 14 h per person per week and a Wed 30 Dec freeze, Core fits with no slack. **If Core then slips, there is no automatic cut:** the choices are more hours, using part of the buffer on Tue 5 Jan, or an explicit scope decision by the CEO that names which never-cut criterion is reduced. 8 to 10 h per person per week with the current freeze does not fit, and the milestone dates below are targets that capacity cannot meet.

## 2. Definition of done (every task)

1. Tests were written first and pass; backend logic coverage stays at or above 80%.
2. CI is green. CI is **phased in**: the scaffold (T-04) starts it with lint, unit tests and the secret scan; the keyless acceptance job joins when the first acceptance harness (T-50a) lands.
3. **One pull request per feature or task group listed in the team plan**, with every task ID in the pull request checklist. It is reviewed by a **different** teammate (the rotation in the team plan) and by the dual review (Claude and Codex).
   **Exceptions:** T-01 and T-02 are direct documentation commits to `main` because they must be separate commits that precede all implementation and no CI exists yet; T-05 and `docs/` only pull requests need no tests.
   **Secret scan before every public push:** T-04 installs a pre-push hook (`dev.py scan-secrets`). Before it exists, whoever pushes runs the fail-closed range scan in the team plan section 3 (it covers every outgoing commit).
4. Docs are updated where behaviour changed (`spec.md`, `plan.md`, README, `sources.md`).
5. Nothing outside the task's scope changed; no key, secret or private data in the diff.
6. Conventional commit messages (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).

## 3. Milestones

| Milestone | Target | Goal | Done when (proof) |
|:--|:--|:--|:--|
| **M0 Documents and setup** | Sat 19 to Tue 22 Dec | Stage 1 to 3 approved. Public sources and the two public test questions are chosen and verified by a human (T-30a, research only). `spec.md` then `plan.md` committed in two separate commits **before any implementation commit**. Scaffold and mock corpus merged | `git log` shows spec commit, plan commit, then the rest; CI green on the scaffold pull request |
| **M1 Pipeline** | Thu 24 Dec (at risk, see the capacity rebaseline) | Retrieval, MCP, conflict resolution, Claude and Evidence-Only answers, public collection, all exercised by the first acceptance harness (T-50a) | AT-1 to AT-5 pass through T-50a in live mode; AT-6 and AT-7 once the public collection exists; retrieval experiment recorded |
| **M2 Product** | Sun 27 Dec | The UI over the pipeline with the P1 items | 7/7 live through the UI; Evidence-Only works without a key; stretch checkpoint |
| **M3 Freeze** | Mon 28 Dec | No new features | Only fixes from here; cut order applied to optional items only |
| **M4 Hardening** | to Sun 3 Jan | Three consecutive green runs, clean-clone test, README, final docs, secret scan, rehearsals | Release candidate tagged, `test-results.md` regenerated |
| **M5 Submit** | Mon 4 Jan | Email sent by a person | Link opened logged out; format checklist ticked |

Tue 5 Jan is the delivery buffer. These dates are **targets at risk** until the team confirms its weekly hours.

## 4. Tasks

Owners are proposed in [02-team-plan.md](02-team-plan.md) and confirmed by each person. Tier: **C** core, **U** has an upgrade part, **P2** polish, **S** stretch. Hours include writing the tests.

### M0: documents and setup

| ID | Task | Owner | h | Tier | Depends on | Covers | Proof |
|:--|:--|:--|:--|:--|:--|:--|:--|
| T-30a | **Research only, before `spec.md`:** choose at least 2 reliable public sources on employment notice periods, open each page, note publisher, link, access date and whether republishing is allowed, and write the two public test questions (one answerable, one not). Hand the result to the author of `spec.md`. No ingestion, no code | Lozan | 2 | C | Stage 1 approved | M-15, M-16 | A human opened every link; the result is pasted into `spec.md` (T-01) and reused by T-30 |
| T-01 | Write root `spec.md`: user, problem, in and out of scope, scenarios (including the two verified public questions), verifiable acceptance results | Saeed | 3 | C | Stages 1 to 3 approved, T-30a | M-02, M-15, M-18, M-19 | Commit #1 touches only `spec.md`; section checklist |
| T-02 | Write root `plan.md`: data flow, document structure, search by case, MCP contract, work order, which test proves each step | Lozan | 3 | C | T-01 | M-18, M-19 | Commit #2 touches only `plan.md` |
| T-03 | Author the mock corpus: four documents with the prescribed passages verbatim, 6 to 8 distractor clauses, front-matter including the lineage fields (`amends`, `draft_of`), `meetings.json` and `meetings.initial.json`; team reviews the Hebrew wording | Tamer, reviewed by Lozan and Saeed | 6 | C | T-02 | M-05, M-06, M-07 | PR approved by both reviewers against the written checklist in PRD section 7 (no payment terms, no other day counts, no meeting dates). The automated lint arrives in T-10, and any finding it raises is fixed there |
| T-04 | Scaffold: `pyproject.toml` and lock, `dev.py`, `.env.example`, FastAPI skeleton and `/api/health`, OpenAPI with example responses, pytest and ruff, **`dev.py scan-secrets` (scans the pushed commit ranges and new blobs, fails closed, tolerates variable names and the words "api key") with a pre-push hook installed by `setup`**, CI workflow (lint, unit tests, secret scan; triggers: pull requests and pushes to `main`, one stable job name `ci`), spec-kit init and constitution | Saeed | 4 | C | T-02 | M-20, M-27 | CI green; scanner tests: a fake `sk-ant-` key in an intermediate commit fails the push although the last commit is clean; a key introduced only in a merge-conflict resolution fails; with `origin` unreachable, an unreadable file or a simulated scanner error the scan fails and never reports clean; the scanner never prints a matched credential (a test checks its output) and leaves no temporary files behind. At scaffold time `dev.py setup` installs the dependencies and `dev.py start` serves `/api/health` and the example responses; the MCP server and the UI join the launcher in their own tasks |
| T-05 | Stage 3 light design: tokens, type scale, three screens in RTL. **Two steps:** the design is drafted and **approved by the user before T-01** (Sat 19 to Sun 20 Dec, not committed); the `03-design/` files are **committed after the planning commits** (Tue 22 Dec) | Tamer | 4 | C | Stage 2 approved (approval step); T-02 (commit step) | D-01 | `03-design/` approved by the user, then committed |

### M1: pipeline

| ID | Task | Owner | h | Tier | Depends on | Covers | Proof |
|:--|:--|:--|:--|:--|:--|:--|:--|
| T-10 | Ingestion: front-matter parser, clause chunker, corpus lint test, **lineage keys** (see `02-architecture.md` section 4.1), **deterministic sentence segmentation per chunk (stored sentence spans, tested on the corpus clauses)** | Saeed | 3 | C | T-03, T-04 | M-05, M-07 | Unit tests; lint fails on a payment term or a stray day count; every chunk gets a lineage key |
| T-11 | Index build with fingerprint, case-filtered hybrid retrieval, lineage expansion | Saeed | 3 | C | T-10 | M-08 | Tests: zero off-case chunks scored; fingerprint stable; **expansion started independently from each of the three notice clauses returns all three; a draft-only distractor returns only itself** |
| T-12 | Retrieval experiment per `02-architecture.md` section 7 (retrieval-level criteria only); calibrate the relevance gate **for the case collections only** (the public gate is calibrated in T-31 once its fixtures exist); ADR-004 becomes Decided | Saeed | 2 | C | T-11, T-51 | M-14, risks R1, R2 | `evals/retrieval-report.md`; hit@3, lineage completeness and negative-gate criteria met or the limit recorded. Governing-document correctness is tested in T-40, not here |
| T-20 | MCP server: one read-only tool, per-call JSON read, time zone; confirm the SDK transport (ADR-002) | Lozan | 2 | C | T-04 | M-03, M-10, M-12 | Contract tests; tool list has exactly one tool |
| T-21 | Backend MCP client: endpoint from `LEGAL_DESK_MCP_URL` (default `http://127.0.0.1:8765/mcp`), 3 s timeout, one retry, status mapping, call log | Lozan | 1.5 | C | T-20 | M-11, M-13 | Failure-injection test: stopped server gives `UNAVAILABLE`, not `NO_MEETING` |
| T-22 | Helper commands `set-meeting` and `reset-demo` (reset restores from `meetings.initial.json`); the MCP server reads its file from `LEGAL_DESK_MEETINGS_FILE`; test that the index fingerprint and `index_builds` do not change | Lozan | 1.5 | C | T-20 | M-06, M-12, AT-2 | Tests pass; the helper edits only the meetings file it is pointed at |
| T-30 | Ingest the verified public sources as a separate collection, generate and check `sources.md` (from the T-30a notes) | Lozan | 1 | C | T-04, T-30a | M-15, M-16 | Each `sources.md` row has name, publisher, link, access date; regeneration steps if a copy cannot be committed |
| T-31 | Public collection (separate index and mode); negative set of at least 10 for the public collection; **calibrate the public relevance gate on it** with the same criteria as T-12 | Lozan | 2 | C | T-11, T-30 | M-15, M-17, AT-6, AT-7 | Tests: public chunks never reach a case answer; 0 of the public negatives pass the gate; the AT-7 question returns `NOT_ENOUGH_INFO` |
| T-40 | Conflict resolver from metadata only: unsigned excluded, a signed amendment that explicitly overrides governs, **unsigned-only evidence yields `NOT_FOUND` for the contractual question**; test with a newer-but-unsigned draft | Saeed | 2.5 | C | T-11 | M-09 | Unit tests; the governing document does not change when dates change; resolver returns the same result from any member of a lineage group; **governing-document correctness 100% on the conflict set** |
| T-41 | Prompt, Claude client, forced quote/relation schema, **quote/relation validator with the abstain path and the generation-state table (architecture 5.1)**, deterministic governing-fact line, **persistent spend ledger and token-based cost guard**; check current prices and update the cost table | Saeed | 4 | C | T-40, T-12 | M-04, M-13, M-14 | Validator tests including the adversarial set: reversed precedence, a sentence index that does not exist, a truncated-number and a dropped-negation attempt (inexpressible by design, asserted), a relation that contradicts the resolver, prose smuggled through the chunk id, the sentence index, an abstain reason or a relation, an injection fixture; **a test asserts every sentence of the answer text is a template, a code-rendered fact or a whole source sentence**; one test per row of the generation-state table; **two checkouts sharing one state directory cannot both spend the allowance**; price recorded |
| T-42 | Evidence-Only digest, mode switching, status taxonomy, per-question generation record (`generated_by`, invocation outcome, fallback reason), fallbacks and banners | Saeed | 2.5 | C | T-40 | D-06, D-10 | Keyless run passes the isolation and conflict checks |
| T-43 | `POST /api/ask`, `GET /api/documents/{id}`, `/api/collections`; response matches the published OpenAPI | Saeed | 1 | C | T-21, T-41, T-42 | M-01, M-04, M-12 | Contract tests against OpenAPI |
| T-50a | **First acceptance harness (before the answering PR closes):** AT-1 to AT-5 through the API against an isolated meeting fixture and its own MCP process, with payload assertions; keyless CI job | Lozan | 2 | C | T-21, T-22, T-51, T-43 stub | M-21, D-07 | Runs AT-1 to AT-5 and fails when an expectation fails. It allocates a free port, starts its own MCP process on it with its own fixture copy, points the backend at it with `LEGAL_DESK_MCP_URL`, and checks a distinguishable fixture value before AT-1. Tested with the demo MCP server running at the same time (different meeting values), by an interrupted run and by two runs in a row; the demo file is never touched |
| T-50b | Extend the runner: AT-6 and AT-7, three-run mode, run-mode classification, `test-results.md` generator, separate keyless report | Lozan | 2 | C | T-50a, T-31, T-43 | M-21, M-26, D-07, D-10 | One command writes `test-results.md` with 7 rows and failures included. Each answer records configured mode, whether Claude was invoked, the outcome and any fallback reason; required generated answers (AT-1, 2, 3, 5, 6) fail if Claude fell back; **AT-4 must return `NOT_FOUND` and AT-7 must return `NOT_ENOUGH_INFO`, each with zero citations**, whether Claude was deliberately not called or abstained through the schema |
| T-51 | Eval sets: at least 20 labelled questions over the cases, at least 10 negatives per case collection, the conflict set (the public negatives and public questions arrive with T-31) | Lozan | 3 | C | T-03 | M-14, success metrics | Labels reviewed by a second person |

**Acyclic order (what must merge before what).** M0: T-30a and the approval step of T-05 first (research and design approval, nothing committed), then T-01, T-02, then T-04 merges first (the scaffold carries the CI workflow and is the only pull request merged before the CI check is required, team plan section 7); T-03 and the commit step of T-05 are prepared in parallel and open their pull requests after it. Then T-51 (needs only T-03) and T-10. Then T-11, then T-12 (needs T-51) and T-20, T-21, T-22 in parallel. T-40 follows T-11; T-41 needs T-40 and T-12; T-42 needs T-40; T-50a needs T-21, T-22, T-51; T-43 needs T-21, T-41 and T-42; the answering pull request closes only when T-50a passes AT-1 to AT-5 against it. T-30, T-31, T-50b come after T-11 and T-43. The UI (T-60 onward) starts from T-04 and T-05 against the OpenAPI examples and joins the real API after T-43.

### M2: product (UI)

| ID | Task | Owner | h | Tier | Depends on | Covers | Proof |
|:--|:--|:--|:--|:--|:--|:--|:--|
| T-60 | Frontend skeleton: Vite app, tokens, RTL shell, self-hosted font, API client generated from OpenAPI, mock mode | Tamer | 3 | C | T-04, T-05 | M-01, D-01 | Renders against the example responses |
| T-61 | Ask screen: case and public-mode selector with a visible label, question box, two-part answer card with source badges, mode badge, MCP status line | Tamer | 4 | C | T-60 | M-01, M-13, M-17, D-10 | Browser test of AT-1 through the UI |
| T-62 | States floor: loading, empty with sample questions, error with retry; distinct looks for `NOT_FOUND`, `NO_MEETING`, `UNAVAILABLE`, `LLM_UNAVAILABLE`; accessibility pass | Tamer | 3 | C | T-61 | D-01, D-06, D-08 | Keyboard-only AT-1; Lighthouse accessibility at least 95 on the main screen |
| T-63 | Citations: chips for every claim and the cited clause text; **U:** open the document and highlight the passage | Lozan | 4 (C 2, U 2) | U | T-61, T-43 | D-02, M-13 | DOM test: every citation in AT-1, AT-3, AT-6 resolves |
| T-64 | Evidence Inspector: every chunk sent to the model with case, document, version, signing status, page, clause and relevance score, and the payload-hash match (all Core, because D-03 is on the roadmap's never-cut list) | Saeed | 3 | C | T-61 | D-03, M-07, M-08 | Test: the displayed object equals the sent payload (hash match) |
| T-65 | Conflict view: textual reason from metadata; **U:** side-by-side contract, addendum, draft | Tamer | 5 (C 2, U 3) | U | T-40, T-61 | D-04, M-09 | Present in AT-1 output |

### M3 to M5: hardening and submission

| ID | Task | Owner | h | Tier | Depends on | Covers | Proof |
|:--|:--|:--|:--|:--|:--|:--|:--|
| T-70 | README: both modes, setup in three steps, key disclosure, troubleshooting | Lozan | 2 | C | M2 | M-25, M-31 | A non-author follows it |
| T-71 | Reconcile `spec.md`, `plan.md` and `sources.md` with the built system; regenerate `test-results.md` (three consecutive runs); map the evaluation criteria to checks | Lozan | 2 | C | M2 | M-18, M-25, M-26, M-30 | Spec-kit analyze and converge clean |
| T-72 | Release checks, in this order: (1) Saeed builds the UI bundle and commits it on the release-candidate revision (ADR-006); (2) clean-clone test of **that exact revision** on a second machine, **without Node** and then with it, by a non-author with a stopwatch; (3) secret scan of the tree and the history; (4) tag the verified commit; (5) repo-public link check from a private window; (6) submission email drafted for the user. Any change to release contents repeats step 2 | Tamer (Saeed for step 1) | 2 | C | T-70, T-71 | M-03, M-23, M-24, M-27 to M-29, M-31 | Checklist in the roadmap section 8; the tag points at the commit that was tested |
| T-73 | Demo kit and two timed rehearsals at 5:00 or less (all three, 1 h each, from hardening-week slack) | all | 3 | C | M2 | M-22, D-09 | Rehearsal log |

### Not scheduled (cut order)

| ID | Item | Owner | h | Tier | Covers |
|:--|:--|:--|:--|:--|:--|
| T-90 | Timing panel: MCP call, retrieval, model time | Lozan | 3 | P2 | D-05 |
| T-91 | Extra loading, empty and offline states | Tamer | 3 | P2 | D-08 |
| T-92 | Demo polish beyond the mandatory scenarios | all | 3 | P2 | D-09 |
| T-93 | Lexical-only fallback with a visible badge when the model cannot download | Saeed | 2 | P2 | risk A2 |
| T-80 | Seeded demo login for two lawyers | Saeed | 6 | S | S-01 |
| T-81 | SQLite persistence for users and history (meetings stay JSON) | Lozan | 6 | S | S-02 |
| T-82 | Case-isolated multi-turn conversations | Tamer | 8 | S | S-03 |

Stretch starts only if, at the Sun 27 Dec checkpoint, 7/7 pass live and all P1 items are done.

## 5. Spec-kit feature flow (stage 5)

Each large feature runs on its own `feat/` branch: specify, clarify, plan, tasks, analyze, implement, converge, then a pull request. Feature documents live in `specs/NNN-name/` and never contradict the PRD or the architecture.

| Order | Feature | Tasks | Branch |
|:--|:--|:--|:--|
| 1 | F1 Knowledge Base and retrieval | T-10, T-11, T-12 | `feat/f1-knowledge-base` |
| 2 | F2 MCP meeting tool and client | T-20, T-21, T-22 | `feat/f2-mcp` |
| 3 | F5 Public collection | T-30, T-31 | `feat/f5-public-kb` |
| 4 | F3 Answer orchestration and Evidence-Only | T-40 to T-43 | `feat/f3-answering` |
| 5 | F4 Hebrew UI | T-60 to T-65 | `feat/f4-ui` (sub-branches per task) |
| 6 | F6 Acceptance harness, eval sets and demo kit | T-50a, T-50b, T-51, T-73 | `feat/f6-acceptance` (T-51 and T-50a merge early as `feat/f6-evals` and `feat/f6-harness`, because F1 and F3 depend on them) |

F1, F2 and F5 can run in parallel after M0, because they touch different folders.

## 6. Test strategy

| Level | What | Tools |
|:--|:--|:--|
| Unit | Parser, chunker, lint, filter, resolver, validator, cost guard, intent lexicon, status mapping | pytest |
| Integration | MCP server and client, API contract against OpenAPI, index fingerprint, helper | pytest, real MCP session |
| Evals | Retrieval hit@3, conflict set, negative set, cross-case leakage across all questions | `evals/` runner |
| End to end | AT-1 to AT-7 through the API in live mode; AT-1 and AT-3 through the browser | acceptance runner, Playwright |
| Accessibility | Keyboard-only AT-1, Lighthouse, RTL screenshots at 1280 and 1440 px | Playwright, Lighthouse |

The runner reports live results and keyless results in separate sections. Results from a cheaper model tier are labelled and never count toward 7/7.

## 7. Requirements traceability (plan view)

Every PRD requirement maps to at least one task, and every task maps back to a requirement.

| Requirement | Tasks |
|:--|:--|
| M-01 | T-04, T-43, T-60, T-61 |
| M-02 | T-01, T-04 |
| M-03 | T-20, T-72 |
| M-04 | T-41, T-42, T-43 |
| M-05 | T-03, T-10 |
| M-06 | T-03, T-22 |
| M-07 | T-03, T-10, T-64 |
| M-08 | T-11, T-41, T-64 |
| M-09 | T-40, T-65 |
| M-10 | T-20 |
| M-11 | T-21 |
| M-12 | T-20, T-22, T-43 |
| M-13 | T-21, T-41, T-61, T-63 |
| M-14 | T-12, T-41, T-42, T-51 |
| M-15 | T-30a, T-30, T-31 |
| M-16 | T-30a, T-30 |
| M-17 | T-31, T-61 |
| M-18, M-19 | T-01, T-02, T-71 |
| M-20 | T-04 (and the spec-kit flow of every feature) |
| M-21 | T-50a, T-50b |
| M-22 | T-73 |
| M-23 | T-72 |
| M-24 | T-72 |
| M-25 | T-70, T-71 |
| M-26 | T-50b, T-71 |
| M-27 | T-04, T-72 |
| M-28, M-29, M-31 | T-72 |
| M-30 | T-71 |
| D-01 | T-05, T-60, T-62 |
| D-02 | T-63 |
| D-03 | T-64 |
| D-04 | T-40, T-65 |
| D-05 | T-21 (data), T-61 (badge), T-90 (P2) |
| D-06 | T-21, T-42, T-62 |
| D-07 | T-50a, T-50b |
| D-08 | T-62, T-91 (P2) |
| D-09 | T-73, T-92 (P2) |
| D-10 | T-42, T-50b, T-61 |
| S-01, S-02, S-03 | T-80, T-81, T-82 |

| Acceptance test or scenario | Enabled by | Verified by |
|:--|:--|:--|
| AT-1 | T-21, T-40, T-41, T-43 | T-50a |
| AT-2 | T-20, T-22 | T-50a |
| AT-3 | T-21, T-43 | T-50a |
| AT-4 | T-12, T-41, T-42 | T-50a |
| AT-5 | T-11, T-41 | T-50a |
| AT-6, AT-7 | T-30a, T-30, T-31 | T-50b |
| DS-1 to DS-3 | T-63, T-64, T-65, T-22 | T-73 |

| Non-functional requirement (PRD section 9) | Task |
|:--|:--|
| Accuracy and three consecutive runs | T-41, T-50b, T-71 |
| Isolation | T-11, T-41, T-50a |
| Performance | T-50b (timings), T-12 |
| Accessibility | T-62 |
| Security and privacy | T-04, T-41, T-72 |
| Reliability | T-21, T-42 |
| Portability | T-04, T-72 |
| Cost | T-41 |
| Quality (80% coverage, review) | Definition of done, T-04 |

**Orphans:** none found. Every PRD requirement (41 IDs) maps to a task. The one task outside the PRD tables is T-93 (P2, lexical-only fallback), which traces to architecture risk A2, not to a PRD requirement. Task hours: Saeed 28, Lozan 28, Tamer 27, total 83 (plus 3 h of rehearsals from slack).

## 8. Risks

The PRD risks R1 to R10 and the architecture risks A1 to A6 apply. The two that most threaten this plan:

1. **Capacity** (R4): Core is 81 h (72 h before the freeze) against about 58 to 73 h in total and about 34 to 43 h before a Mon 28 Dec freeze at 8 to 10 h per person per week (recomputed from Fri 18 Dec in section 1; the Stage 1 roadmap figure of 41 to 51 h counted from 16 Dec and is superseded). The Core and Upgrade split and the cut order are not enough on their own; it needs the hours or the freeze decision in section 1.
2. **Critical path** is T-03 corpus, then T-10, T-11, T-40, T-41, T-43, T-61, T-50a. The corpus is the first blocker, so it starts the moment `plan.md` is committed.

## 9. Open questions for the CEO briefing

1. **Capacity (the decision that matters most):** the Core scope needs about 72 h before the freeze against about 34 to 43 h at 8 to 10 h per person per week. Choose option B (about 14 h per person per week and the freeze on Wed 30 Dec, which fits with no slack), option A, or an explicit scope decision (there is no automatic cut left; see section 1).
2. Confirm the proposed owners and demo segments, and that every person can accept a GitHub collaborator invite and push from their own machine.
3. Approve the seven ADRs, in particular the separate MCP process (ADR-002) and the committed prebuilt UI at the release candidate (ADR-006).
4. Approve the first-run model download size and the Python range 3.11 to 3.13.
5. Branch protection on `main` (require a pull request) is a repository setting only the repo owner can change.
6. **PRD section 6 clarification (needs your OK):** the mode badge shows the configured mode (`LIVE` or `EVIDENCE_ONLY`), and every answer additionally records `generated_by` (`claude`, `rules` or `none`) and whether Claude was invoked. A deliberate `NOT_FOUND` that skips Claude is valid in a live run and is not a fallback.
7. **Public sources come first:** T-30a (research only, by Lozan) must finish before `spec.md` is written, because the PRD says to verify the pages and the two questions before finalizing the spec.
