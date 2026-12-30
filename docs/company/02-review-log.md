# Stage 2 readiness review log (claudex-loop)

Append-only. Roles: host and planner Claude Code (Sonnet 5.5); plan reviewer Codex CLI 0.172.0 (`effective_model` reported by the runner: gpt-6.3-astra, effort medium, read-only sandbox). No builder phase (documents only). Round limit 2. Plan under review: `docs/company/02-plan.md`, with the brief, PRD, traceability, roadmap, architecture, ADR-001 to ADR-007 and the team plan. Run diagnostics are kept outside the repository.

## Round 1

Plan SHA-256 at review: `25abb2cbdc9a7e4056dcf61d2f25db35f29a40685dadf12c234d3b4bfb479bd0`. Verdict: **REVISE**. Reviewer limitations: no implementation existed to inspect; no tests run; model availability, prices, embedding compatibility, public-source permissions and remote repository settings not verified.

| ID | Sev | Finding (short) | Disposition |
|:--|:--|:--|:--|
| R01 | high | Circular and mis-ordered dependencies (T-03 needs T-10 lint; T-10 needs T-03; T-12 needs eval set and resolver that come later) | **Accepted.** T-03 is reviewed against the written PRD checklist and the lint arrives in T-10. T-12 now checks retrieval-level criteria only; governing-document correctness moved to T-40. T-51 is scheduled before T-12. An acyclic merge order is published in the plan |
| R02 | high | Scripted AT-1 to AT-5 by 24 Dec, but the only runner is scheduled 27 Dec; T-43 lacks the MCP client dependency | **Accepted.** T-50 split into T-50a (first harness, before the answering PR closes) and T-50b (rest). T-43 now depends on T-21 |
| R03 | high | Validator accepts a day count found anywhere in the payload (30, 45, 60 all present), so a wrong governing claim could pass | **Accepted.** Governing fact is rendered by code; claims are validated one by one against their own cited chunks and the resolver's governing chunk; adversarial tests added (ADR-005, architecture section 6) |
| R04 | high | Lineage expansion has no draft-to-contract relationship; draft-only evidence has no governing passage | **Accepted.** Lineage keys, `draft_of` front-matter, group-wise resolution, and `NOT_FOUND` for unsigned-only evidence added (architecture 4.1, ADR-003); tests from each of the three notice clauses and a draft-only distractor |
| R05 | high | AT-2 mutates the shared meetings file that AT-1 and the demo rely on | **Accepted.** `LEGAL_DESK_MEETINGS_FILE`, `meetings.initial.json`, a private fixture and MCP process per acceptance run, cleanup in `finally`, interrupted and repeated runs tested (T-22, T-50a, architecture 4.3) |
| R06 | high | "Live" is undefined when Claude is deliberately skipped (AT-4, AT-7) or falls back | **Accepted.** Configured mode and a per-question generation record are separate; required generated answers fail on fallback; deliberate no-call `NOT_FOUND` is valid (architecture 5.1, ADR-005 item 7). **PRD section 6 clarification flagged for the CEO** |
| R07 | high | The "$10 total" budget is not enforced by a per-process cap that resets on restart, ignores teammates and chunk-count-only input limits | **Accepted.** Persistent ledger, token-based pre-call estimate, input cap by characters, and a per-machine allowance split (ADR-007, team plan) |
| R08 | high | Hours do not fit: 86 scheduled, 72 Core before freeze against 41 to 51 available | **Accepted.** Rebaselined in plan section 1 with options. This is a CEO decision, so it is not resolved by a document edit |
| R09 | med | Public sources and questions are chosen after the spec is written, though the PRD says to verify them first | **Accepted in part.** New research-only task T-30a (Role B) before T-01. Ingestion stays after the planning commits |
| R10 | med | Core promises D-03 but moves scores and hash match to the upgrade, which contradicts the acceptance criteria and the never-cut list | **Accepted.** T-64 is fully Core; the upgrade is now 5 h (D-02 +2, D-04 +3) |
| R11 | high | No secret scan before the next public push; the repository is already public and two planning commits go straight to `main` | **Accepted.** Manual pre-push check now; `dev.py scan-secrets` with a pre-push hook in T-04; CI and the release scan stay as extra controls |
| R12 | med | Clean-clone test happens before the prebuilt bundle exists | **Accepted.** Bundle committed on the release-candidate revision, test that revision with and without Node, then tag it (ADR-006, T-72) |
| R13 | med | The definition of done conflicts with direct commits, multi-task PRs and CI that does not exist yet | **Accepted.** Explicit exceptions, phased-in CI, one PR per feature or task group with task IDs in the checklist |

Changed documents after round 1: `02-plan.md`, `02-architecture.md`, `02-team-plan.md`, ADR-003, ADR-005, ADR-006, ADR-007. Mechanical check after the changes: 41 of 41 PRD requirement IDs mapped to tasks; 38 tasks defined, none orphaned or undefined; owner hours 28, 28 and 27 (83 total, plus 3 h of rehearsals).

## Round 2

Plan SHA-256 at review: `db2a6576a58b1abe3f4a2ad16047a7f76fc33db7510a58c54efcfb3206175d81`. Verdict: **REVISE** (9 findings). Round limit 2 reached. The reviewer confirmed these round-1 defects as resolved: lineage expansion, meeting fixture isolation, public-source research timing, Inspector scope, release-bundle sequencing. Reviewer limitations: the repository holds documents only (no implementation, CI, runner or ledger to inspect); no tests were run; model availability, prices, public-source permissions and repository settings were not verified.

| ID | Sev | Finding (short) | Disposition |
|:--|:--|:--|:--|
| R01-B | high | T-12 needs public negatives that arrive with T-31; team-plan L3 bundles T-51 and T-50a although the plan separates them | **Accepted.** T-12 calibrates the case collections only; the public gate is calibrated in T-31 on its own fixtures. L3 split into L3a (T-51) and L3b (T-50a) |
| R03-B | high | Non-numeric claims are not grounded by the validator | **Accepted, with a stated limit.** The model can only select verbatim quotes and relate evidence (relations must equal the resolver's result and are rendered by code); the only free prose is a short labelled summary with no digits or dates. Its semantics cannot be proven mechanically, so it is labelled, never the governing answer, and never asserted on by a test |
| R06-B | high | AT-7 could pass with NOT_FOUND although the matrix requires NOT_ENOUGH_INFO; no abstention status; enum lacks keyless and budget values | **Accepted.** Schema has `abstain`; complete generation-state table (architecture 5.1); AT-4 must be NOT_FOUND and AT-7 NOT_ENOUGH_INFO, both with zero citations |
| R07-B | high | The spend ledger is per checkout, so a fresh clone resets the allowance | **Accepted.** Ledger in `LEGAL_DESK_STATE_DIR` (default `~/.legal-desk/spend.json`), reservation under a file lock before each attempt including retries, two-checkout test. **Limit:** it still cannot stop someone using a different key or machine; the per-machine split in the team plan covers that |
| R08-B | high | Capacity options counted from 16 Dec; options A and B overstated | **Accepted.** All windows recomputed from Fri 18 Dec with stated day counts; Option A is short by about 12 h before the freeze; the recommendation is now 14 h per person per week with a Wed 30 Dec freeze, with no slack. This remains the CEO decision |
| R11-B | high | The interim secret scan checks only the snapshot, misses intermediate commits, blocks harmless docs, and can pass when `origin/main` is unreachable | **Accepted.** Range scan of every outgoing commit, key shapes and long-value assignments only, fail closed; the T-04 hook uses the exact ranges git supplies; a test commits a key in an intermediate commit |
| R13-B | med | One task per PR still stated; the CI check cannot be required before it exists | **Accepted.** Working agreement aligned to grouped PRs; protection in two steps; the scaffold is the only pull request merged before the check is required; earlier branches are updated afterwards |
| R14 | med | T-01 needs the Stage 3 approval but T-05 comes after T-02 | **Accepted.** T-05 split into an approval step before T-01 (nothing committed) and a commit step after the planning commits |
| R15 | med | The isolated acceptance server uses another port but the backend endpoint is fixed | **Accepted.** `LEGAL_DESK_MCP_URL`; the runner allocates a free port, verifies a distinguishable fixture value before AT-1, and is tested with the demo MCP server running |

Changed documents after round 2: `02-plan.md`, `02-architecture.md`, `02-team-plan.md`, ADR-005, ADR-007. **No third review was run:** the round limit is 2, so these revisions are unreviewed. Plan SHA-256 after the round 2 revisions: `21e567a3449b963b8aae2cc861447d69d2644d655c81b1bd66d2b0696ad7379e`. The readiness verdict is therefore **NOT READY** under the cross-review rules; only an approved review of the final plan counts.

## Round 3 (authorised by the user after the round limit of 2)

Plan SHA-256 at review: `86dd82db2670f92b8c672b83e973a1fdf98933b0797f9879df39a9438de3e409`. Verdict: **REVISE** (5 findings). The reviewer confirmed R01-B, R06-B, R07-B, R08-B, R14 and R15 as resolved at the design level, and R03-B, R11-B and R13-B as partially resolved. Same limitations as before: documents only, no implementation, no tests run, prices and repository settings unverified.

| ID | Sev | Finding (short) | Disposition |
|:--|:--|:--|:--|
| R03-C | high | The free `summary_he` can still carry an unsupported non-numeric statement and breaks M-14 | **Accepted.** The summary is removed. The model writes no prose; the answer is assembled by code from the governing-fact line, validated verbatim quotes and code-templated relation sentences. A test asserts every sentence of the answer is one of those, with adversarial smuggling fixtures |
| R11-C | high | The shell scan does not fail closed (grep inside `if`), and `git log -p` omits merge diffs | **Accepted.** Rewritten as a subshell that checks each exit status separately (0, 1, 2 or more), uses `-m` for merge diffs and fails on an empty range; the T-04 scanner reads new trees and blobs, with failure-injection and merge-only-secret tests |
| R13-C | med | Protection step 2 needs a CI run on `main` but CI triggers on pull requests only | **Accepted.** The workflow triggers on pull requests and pushes to `main`; merging the scaffold produces the run; the stable job name is `ci` |
| R16 | med | Option B's aggregate fit hides that Role A has 28 h of Core before the freeze against 24 h | **Accepted.** Per-owner hours shown (Role A 28, Role B 22, Role C 22). A redistribution is proposed (T-42 to Role B, T-43 to Role C, giving 24.5, 24.5 and 23 h) but **not applied** to task owners until the team agrees |
| R17 | med | "Cut the first slipping P1 item" could remove never-cut items | **Accepted.** Core already excludes the only eligible optional items; there is no automatic cut left. A slip requires more hours, the Tue 5 Jan buffer or an explicit CEO scope decision naming the criterion that changes |

Changed documents after round 3: `02-plan.md`, `02-architecture.md`, `02-team-plan.md`, ADR-005, ADR-006. **No fourth review was run**; these revisions are unreviewed. Plan SHA-256 after the round 3 revisions: `2a0bb411654052b3838b84708e5b4ed848db01f924a6a0b627b75cd659643ff5`. Verdict remains **NOT READY** until a review of the final plan approves it.

## Round 4 (authorised by the user)

Plan SHA-256 at review: `2a0bb411654052b3838b84708e5b4ed848db01f924a6a0b627b75cd659643ff5`. Verdict: **REVISE** (2 findings). The reviewer confirmed R03-C, R11-C, R13-C, R16 and R17 as resolved at the design level. On R16 it noted that two owners still need about half an hour each or an equivalent reassignment (already stated in the plan: 24.5, 24.5 and 23 h against 24 h). Same limitations: documents only, nothing run, prices and repository settings unverified.

| ID | Sev | Finding (short) | Disposition |
|:--|:--|:--|:--|
| R18 | high | Substring validation lets the model quote "5 ימים" out of "45 ימים", or a sentence without its negation, beside the correct fact | **Accepted.** A quote is now a chunk id plus a **whole-sentence index**; the model supplies no text and code renders the original sentence, so truncated numbers and dropped negations cannot be expressed. Sentences are segmented deterministically at ingestion (T-10). Tests assert the attempts are inexpressible |
| R19 | med | The interim scanner leaves world-readable temp files and prints matching credentials | **Accepted.** Private temp directory (mode 700, `umask 077`) removed on exit, error and interruption; a match reports only a count. **Verified by running it** in a throwaway repo: clean range passes; a key in an intermediate commit is caught without being printed; empty range and unreachable origin both fail closed |

Changed documents after round 4: `02-plan.md`, `02-architecture.md`, `02-team-plan.md`, ADR-005. **No fifth review was run**; these revisions are unreviewed. Plan SHA-256 after the round 4 revisions: `e83cfd30d744f21742509fa3dd6b1c40bfa362f5c061f9f65283385778542715`. Review history: 13, 9, 5, 2 findings per round; no round returned APPROVED. Verdict remains **NOT READY**.
