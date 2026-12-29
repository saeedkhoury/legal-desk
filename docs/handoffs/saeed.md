# Saeed Khoury · Visual design, retrieval and backend

[Shared workflow](../../HANDOFF.md) · [Team plan §5.1](../company/02-team-plan.md) · [Design](../company/03-design/handoff.md)

**Current task · T-70 to T-73 · Candidate verification**

Use the [release checklist](../../RELEASE.md) and [demo guide](../../DEMO.md). Three full live runs passed on 7e8cf5c. Independent second-machine testing, native accessibility checks and timed rehearsals remain.

## Work log · newest first

**29 December 2026 · Saeed · T-71 complete locally, T-72 and T-73 pending**

The 17:12:56 batch finished at 17:13:42 UTC+02:00. Verified the revision, completion status and all 44 rows against the scenario order, expected answers and generation outcomes. All three live AT-5 checks passed. The [report](../../test-results.md) preserves the four tables of results per scenario group and the standalone trial separately. No new scoring, publication or submission. Saeed should review the documentation diff for publication, then coordinate the independent clean-clone checks on the final revision and two timed team rehearsals.

**29 December 2026 · Saeed · T-71 to T-73 · Evidence reconciliation**

The three Evidence-Only tables match across 33 rows. Only the separate AT-5 trial demonstrates live generation. The 17:06 cancellation was a launcher diagnostic. No batch report was available. [Main CI](https://github.com/saeedkhoury/legal-desk/actions/runs/52333279427) passed on 7e8cf5c and the repository opened without authentication. The local report is unpublished. Locate any new results directory before considering a paid retry. Confirm every row and the revision, then check the final candidate independently and rehearse twice.

**29 December 2026 · Saeed · T-71 · Key entry**

The 17:05 attempt stopped before any request because input was empty or contained whitespace. The local launcher now trims surrounding whitespace, retries invalid input and discards queued input before the separate payment prompt. Six isolated input checks and an interactive empty-input retry and cancellation passed. Saeed still needs the saved full key to run the batch. No new live results.

**29 December 2026 · Saeed · T-71 · Batch confirmation**

The 17:04 attempt passed model access and cancelled before generation. No live rows were produced. The private batch launcher now requires the digit 1 followed by Return to authorize payment. Blank input cancels and invalid input prompts again. Six isolated confirmation tests and offline preflight passed. Saeed can run the batch privately and verify the saved report.

**29 December 2026 · Saeed · T-71 · Verification launcher**

The private launcher now records progress before key validation and saves each batch separately. Earlier exits before payment confirmation left no evidence of the cause. Verified the empty-input stop, 11 offline checks and report parser fixtures. The candidate and acceptance logic are unchanged. Saeed can now run one authorized batch and review all 44 rows in the same attempt before reporting three live outcomes.

**29 December 2026 · Saeed · T-71 to T-73 · Release review**

Rechecked 7e8cf5c against remote main. The 16:49 Evidence-Only run reproduced all 11 passes. Backend lint, 627 tests, frontend lint and type checks, one unit test and four browser checks passed. The public link opened anonymously. The project scanner pattern matched one documented hashing method call in the FastAPI skill, also present in history. No credential was identified. Live AT-5 remains the only confirmed live trial. Saeed should locate the full batch output or check the launch status before any retry. Require all three live sections with 11 passing rows each, then check the final revision on another machine and record two timed rehearsals. No publication or submission.

**29 December 2026 · Saeed · T-71 · Partial verification**

Updated the local [acceptance report](../../test-results.md) for 7e8cf5c. All 11 Evidence-Only rows and the standalone live AT-5 passed. Verified the kit checksums, trial revision and A-101 payload match. The three-run report was unavailable. Saeed should check for a completed suite before authorizing further paid calls, then verify 11 rows in each of three consecutive live runs, retaining any failures. No publication or retrieval scoring.

**28 December 2026 · Saeed · T-12 field routing**

On fresh Hebrew wording, field routing retained 32/38 relevant results for A-101 and 34/38 for B-202. It admitted 3/43 unsupported requests. This missed the combined target. [Audit](../../evals/fields-report.md) includes links to the unsuccessful experiments. Lint, backend tests, Chrome with real BGE and the 11 Evidence-Only checks passed. Keep the mode opt-in. Saeed should organize independent Hebrew question writing and label review before a release decision. Closed samples must not be rescored. Live generation remains unverified.

**28 December 2026 · Saeed · T-12 unsupported questions**

[Paired study](../../evals/guard-report.md) completed on a separate sample. Guarded BGE retained 52/57 with four false admissions versus five. A-101 alone was below 90%. Lint, 561 backend tests, frontend unit and browser tests, Chrome integration with local BGE and 11 Evidence-Only acceptance checks passed. Keep the new mode optional. Saeed should arrange independent human labeling of new questions before another release decision. Verify zero false admissions, retrieval and lineage without reopening scored sets. Live generation remains unverified.

**28 December 2026 · Saeed · T-12 multilingual reranking**

[Two frozen comparisons](../../evals/bge-report.md) completed. Contextual BGE reached 56/62 filtered hits and 5/32 false admissions. Keep it opt-in. Lint, 539 tests, both 11-check Evidence-Only runs and browser integration passed. Saeed owns independent human evaluation on new material before reconsidering deployment. Keep all scored samples closed.

**28 December 2026 · Saeed · T-12 follow-up**

Frozen at `05f06e3` before the [final comparison](../../evals/retrieval-followup.md). The 90% and zero-negative targets remain open. The API keeps the original default. Saeed owns the next evaluation with fresh, separately checked labels. Do not tune on these challenges. Release checks apply to the exact revision used.

**28 December 2026 · Saeed · Integration and release preparation**

- Tamer confirmed all 64 corrected rows. Recorded only checker attribution in PR #7. PRs #12–#19 cover the harness, public filter, interface, frozen case gate, generation, runtime API, report and citation presentation.
- The local real-embedding, real-MCP Evidence-Only checks passed AT-1 through AT-7 and R1a–d with both verified public passages. No paid request was made. The holdout result remains 9/12 after filtering.
- The browser test opened all three AT-1 clauses, the AT-3 document and the AT-6 public source link target. Compact layout and focus restoration were checked in Chromium. Native Windows accessibility and second-machine verification remain outstanding.
- Next · Verify the packaged bundle from a fresh clone, complete authorized live tests, and rehearse before submission.

*Older "Next" lines below are historical. The current next action is in the newest entry and in "Current task" above.*

**27 December 2026 · Saeed · S3 step 9 / T-12 · Recorded fallback**

- Started from f891e9c after [PR #7](https://github.com/saeedkhoury/legal-desk/pull/7) merged and [main CI passed](https://github.com/saeedkhoury/legal-desk/actions/runs/52168118824). The dataset hash matched `e587579f`.
- Added the case relevance gate in `backend/kb/relevance.py` and the experiment tool in `tools/retrieval_eval.py`. Added the report, sealed settings, holdout totals and tests, and moved ADR-004 to Decided with a recorded limit. The API and stub are unchanged.
- No candidate met every criterion. The protocol's fallback selects MiniLM hybrid with a wording-overlap requirement. Hit@3 after the gate was 25/28 on calibration and **9/12 (75%) on the holdout, below the 90% target**. Hit@3 before the gate was 28/28 and 12/12. No negative passed (0/16 and 0/6). Version groups were complete for all 11 clauses and the slowest embedding took 9.2 ms.
- Settings were sealed as `fc943c92` before the only holdout run. Tuning used calibration rows only. No holdout row was displayed and nothing was retuned. The holdout is now used up.
- mpnet-base was excluded because its official file is 1.11 GB. Neither it nor the unregistered quantized version was measured.
- Verification on macOS after syncing 9a7541f. Lint and 479 tests passed. Real local embeddings ran. No paid calls or live acceptance claims.
- Open points. The correct governing clause led for only 7 of 12 holdout questions, and at least three questions returned a found status led by the wrong clause. T-41 and T-43 need to handle this. The published score is still the fused ranking score, while the gate uses its own weighted score. `HANDOFF.md`, `BUILD-STATE.md` and the architecture stack table still describe T-12 as pending or provisional.
- Next · T-41 and T-43 use `retrieve(index, collection, document_query, CASE_SETTINGS)`. Keep the case and public filters separate.
- Proposed changelog · Filter weak case matches before answering, with measured limits on real questions.

**27 December 2026 · Saeed · S4 step 13 / T-42 · Ready for review**

- [PR #8](https://github.com/saeedkhoury/legal-desk/pull/8) merged at 0c9766b with the same tree as 4d111c7. [Main CI passed](https://github.com/saeedkhoury/legal-desk/actions/runs/52117298649). T-42 started there and fast-forwarded to 7566826 after [PR #9](https://github.com/saeedkhoury/legal-desk/pull/9) published independent development. [Main CI passed](https://github.com/saeedkhoury/legal-desk/actions/runs/52117691950).
- Added `backend/rag/evidence_only.py` and `backend/rag/generation.py`. They build the rule-based document part, the evidence lists and the generation record for every outcome. The governing clause is quoted first and whole, then each replaced or unsigned version with its reason. The schema, API, stub and interface are unchanged.
- No source takes priority over a missing key. Draft-only and empty evidence return NOT_FOUND with zero citations. A failed call keeps the passages actually sent. Without a call the submitted list is empty and the payload fields are null. Bad scope, broken metadata and impossible states raise errors.
- The missing-source text repeats the document part of the question, so R1 names the missing payment terms. T-43 must pass that part as `document_query`.
- macOS Python 3.12.16. The tests first failed because `backend.rag` did not exist. All 66 focused tests passed with 100% statement and branch coverage of `backend/rag`. Full `python3.12 dev.py test` passed lint and 291 tests. Hits, model calls, meetings and public passages were test doubles. No real embeddings, paid call, live MCP call or acceptance scenario ran.
- Review before publication found three gaps, fixed with regression tests that failed first. Submitted passages must now repeat allowed passages exactly, a search selection must appear in the retrieved list, and live mode rejects unexpected call values. T-41 still checks scope before sending.
- Open points. The published score is the fused ranking score until T-12 settles the measure. A restored governing passage that search never retrieved appears in the citations but in none of the evidence lists. A second signed topic is retrieved but neither quoted nor given an exclusion reason. Tamer’s Hebrew feedback is welcome asynchronously. T-43 can load restored citation text and signing status through the scoped document endpoint by matching the chunk ID.
- Delivery is the pull request from `feat/f3-evidence-only`. Saeed authorized the squash merge after green CI. After the merge, T-43 can use these functions and T-41 supplies the `Attempt` record. T-41 also needs T-12.
- Proposed changelog · Answer from cited sources by rules when no model output is available, and record why.

**27 December 2026 · Saeed · S4 step 11 / T-40 · Ready for review**

- [PR #6](https://github.com/saeedkhoury/legal-desk/pull/6) merged at 72dca9e with the same tree as ea7cf20. Lozan approved that head and reported the Windows setup pass. [Main CI passed](https://github.com/saeedkhoury/legal-desk/actions/runs/52115093522).
- Added the metadata resolver and its tests. All three notice seeds select the signed 45-day amendment. The signed base is superseded and the unsigned draft is excluded. A draft-only group has no authority. Scope violations and incomplete or ambiguous selections raise errors.
- Mixed topics use the leading group for answer status to protect spec.md’s draft-only rule. This is stricter than plan §1 step 6. If an unrelated draft ranks first, a valid signed answer could be missed. Check false refusals during T-12. Search order never chooses the governing version within a group.
- macOS Python 3.12.16. The initial notice tests failed to collect before the module existed. All 29 resolver tests passed with 100% module statement coverage. Full `python3.12 dev.py test` passed lint and 225 tests. Dates are absent from Chunk. No live API, payload, model, meeting or acceptance claims.
- Separately, main plus [PR #7](https://github.com/saeedkhoury/legal-desk/pull/7) at 4008f08 passed 333 tests. All 41 group IDs stay within one split. All 64 checked_by values were null. Tamer independently verifies the labels and Lozan refreshes the branch. Raw Hit@3 ≥90% on calibration before tuning and filtered ≥90% at exit require 26/28 each. Evaluate both once after freeze on holdout (11/12 each). No retrieval experiment run.
- Delivery is the pull request from `feat/f3-resolver`. Next, Lozan reviews the leading-group rule and exclusions. Completion requires peer review and green CI on the final head. T-42 follows merge. T-41 also needs T-12.
- Proposed changelog · Resolve signed amendments, superseded clauses and unsigned drafts within the selected case.

**26 December 2026 · Saeed · S3 step 8 / T-10 lint follow-up · Ready for review**

- [Tamer’s review of 7764bab](https://github.com/saeedkhoury/legal-desk/pull/6#pullrequestreview-6514949810) confirmed the corpus, lineage and CRLF behavior on Linux and supported the fingerprint and `index_builds` choices. It found three sentences that the lint accepted.
- The lint now rejects `ישלם`, `יממה`, `יממות` and `ישיבות` as whole words, including prefixed forms. `תרשימים` and the approved corpus still pass. No fixture changed.
- Tamer’s three exact sentences were added first as failing tests in temporary copies of contract §2, with prefixed forms and two allowed controls. Python 3.12 on macOS · `python3.12 dev.py test` passed lint and 196 tests. The 61 KB tests cover 95% of `backend/kb`. Windows setup and the real embedding model remain untested.
- Delivery on `feat/f1-knowledge-base`. See PR #6 for the current head and checks.
- Next · Tamer confirms the three sentences are rejected. Lozan reviews step 8. T-40 waits for the merge.
- Proposed changelog · None beyond the step 8 entry below.

**26 December 2026 · Saeed · S3 step 8 / T-10 and T-11 · Ready for review**

- Verified PR #5 at 089a539, #4 at 70c827f and #3 at 0b69e64 on main with successful CI. All six corpus files match 53f10fd. Tamer reported a Windows regression pass on 4ba0633. For T3, distinguish a rules-based answer from excerpts alone and state the fallback reason. Real assistive technology and React integration remain pending.
- Added strict case parsing, sentence offsets, corpus lint, index persistence, scoped hybrid ranking and post-filter lineage expansion under `backend/kb`, plus dependencies and two test files. The API still serves examples.
- Pre-publication review fixed three gaps, each with a failing test first. The lint missed `ימי עבודה`, shekel abbreviations, written dates, clock times and hidden characters. Some parsing errors did not name the file. The index shared its vector array with the embedder.
- Python 3.12 on macOS · `python3.12 dev.py test` passed lint and 188 tests. The 53 KB tests cover 95% of `backend/kb` with deterministic vectors. No model download, threshold tuning, outgoing payload capture or live acceptance run. Python 3.11, 3.13 and Windows were not run.
- Known limits · The lock has no onnxruntime wheel for Intel Macs, so setup is expected to fail there. The lint is a word list and does not replace review of the wording. The fingerprint also covers metadata, beyond architecture §4.4, and loading a saved index does not increase `index_builds`.
- Delivery on `feat/f1-knowledge-base`. See the PR for the current head and checks.
- Next · Lozan and Tamer review. Lozan opens T-51 and Tamer verifies the labels. Keep holdout questions out of calibration. After both merge, Saeed starts T-12. T-40 can start after step 8.
- Proposed changelog · S3 / T-10 and T-11 add checked case ingestion and case-scoped search with related versions.

**26 December 2026 · Saeed · S6 / T-60 and T1 / T-03 review · Ready for review**

- Tamer's Windows report on 8ca81e2 prompted two local fixes. Keep the home icon visible through 640px and strengthen unfocused glass field edges. See [S6](../../frontend/S6.md) for the macOS font comparison and proposals for T3 cleanup, status treatments and a case-scoped document list. No API change agreed or implemented.
- Chrome 159 on macOS, headless, reduced motion, 2× pixel density. The icon measured 22 CSS pixels at 600, 601, 620 and 640, with text back at 641. Top-centre border samples on visible fields passed 3:1 at 1280 × 720, 1440 × 900 and 390 × 844. At 1280 × 720 the full AT-1 preview kept the citation and meeting visible. Escape returned to the citation, comparison and Inspector openers. Switching to B-202 cleared the displayed result. Local scaffold checks passed 74 tests. Real Windows contrast themes, screen reader and live integration remain open.
- [T1 PR #4](https://github.com/saeedkhoury/legal-desk/pull/4) at 53f10fd passed static review. Six files match 8ced72f. Four mandatory Hebrew passages match the specification, seven distractors contain no payment terms, other day counts or meetings. Typed metadata links the three A-101 §4 versions via the addendum's §2 and draft reference. Draft-only §5 stays separate. Eleven passages, nine groups. Identical reset and live JSON have A-101 at 12.05.2030 10:00 Israel time and B-202 null. For T-10 test whole words or numeric day counts so תרשימים is not mistaken for ימים. Runtime checks await ingestion and MCP.
- Saeed's [T1 approval](https://github.com/saeedkhoury/legal-desk/pull/4#pullrequestreview-6513395687) covers 53f10fd with ci green. Saeed authorized this S6 follow-up on [PR #3](https://github.com/saeedkhoury/legal-desk/pull/3). See the PR for the current head and checks. Next Lozan reviews the new PR #3 head. Tamer rechecks 601–640px, field borders and contrast themes on Windows. Neither PR is merged. Start S3 after T1 lands on main.
- Proposed changelog · S6 / T-60 restores the compact home icon and improves field contrast while keeping the approved layout.

**24 December 2026 · Saeed · S6 / T-60 styling · Ready for review**

- Saeed approved the [S6 preview](../../frontend/S6.md) and authorized publication on feat/f4-visual-styles. S6 includes the stylesheet, Heebo with OFL, glass effects and simulated interactions. Original Studio unchanged. See the PR for the current head and checks.
- Chrome 159 measurements of the question and combined answer matched Studio at 1280 × 720, 1440 × 900 and 390 × 844. Checked citation, comparison, Escape focus return, Inspector, R1, case search, A → B → A cancellation and reduced effects. No live API or MCP claims.
- Next — Saeed and Tamer reconcile T2 tokens and verify Windows typography. Lozan reviews S6 before Tamer integrates the styles in T3. T1 remains independent.
- Proposed changelog — S6 adds reusable Liquid Glass styles, local Hebrew type and an interactive RTL review page.

**24 December 2026 · Saeed · S2 / T-04 · Merged**

- [Lozan’s approval](https://github.com/saeedkhoury/legal-desk/pull/2#pullrequestreview-6498173654) covers 5fca6dd. [PR #2](https://github.com/saeedkhoury/legal-desk/pull/2) merged at 931b67b with the approved tree unchanged.
- [Main push CI](https://github.com/saeedkhoury/legal-desk/actions/runs/51628314258) passed setup, scan, lint and 74 tests. GitHub protection readback confirms strict ci from GitHub Actions, one approval, admin enforcement, no force pushes or deletions. Live integration remains untested.
- No scaffold blocker. Tamer can update T1 and request both reviews. Lozan can start L2 with isolated fixtures and request Tamer’s review. Keep the uv installation instructions on the documentation follow-up list.
- Proposed changelog — S2 merged and mandatory ci enabled after the first green main run.

**24 December 2026 · Saeed · S2 / T-04 · Ready for final review**

- Published only pyproject.toml and uv.lock in 5fca6dd on [PR #2](https://github.com/saeedkhoury/legal-desk/pull/2). The SDK constraint is mcp==2.4.* and the lock selects 2.4.1. Existing package versions are unchanged.
- Verified the lock and server/client imports locally. Local checks and [hosted CI](https://github.com/saeedkhoury/legal-desk/actions/runs/51613851124) passed lint, scan and 74 tests. Lozan’s transport sandbox is separate from L2 integration. Lozan and Tamer both accepted the 30 December freeze target.
- Pending Lozan’s GitHub review of 5fca6dd. Keep main unchanged until review and authorized merge. Then verify the main run and require ci before T1.
- Proposed changelog — T-04 locks the official MCP SDK for Lozan’s L2 work.

**24 December 2026 · Saeed · S2 / T-04 · Publication and review**

- Saeed approved constitution 1.0.0 and authorized protection of main, S2 publication and a review request to Lozan. The approved principles are unchanged.
- Delivery branch is chore/scaffold. Check the open PR for the exact head, hosted ci run and review status. The 74 local checks cover example contracts and the scanner. Live acceptance remains pending.
- Next — Lozan reviews the scaffold against plan.md §§7–8 and runs setup, tests and scan. Hold T1 until S2 merges and ci is required after a successful main run.
- Proposed changelog — S2 adds the approved constitution, runnable API examples and automated quality checks.

**24 December 2026 · Saeed · S2 / T-04 · Ready for local review**

- Verified origin/main at 714081d. The separate root planning commits are 6967c2b and 714081d. The published plan matches Revision 3 in full. Tamer reports T1 at 8ced72f locally. Its files and runtime behavior remain unverified here.
- Added the locked Python scaffold, example API and OpenAPI, launcher, tests, CI, pre-push check, Spec Kit and draft constitution. Keep the coordination changes separate from the scaffold when committing.
- Verification on macOS using Python 3.12, both locally and in an isolated clean clone of the proposed files — setup, Ruff and 74 tests passed (68 API, six scanner). The clean snapshot passed the range scan. A disposable Git remote accepted a clean push and rejected a synthetic intermediate credential without printing it. Local HTTP checks confirmed 19 answer examples, partial public data, R1 NOT_FOUND plus SCHEDULED and a cross-case 404.
- Delivery on chore/scaffold only. No PR, hosted CI, Linux or Windows run, live acceptance claim or change to main protection. The draft constitution awaits review. The coordination changes and local setup are separate from Tamer’s corpus.
- Next — Saeed reviews the constitution and authorizes main protection and PR publication. Lozan reviews S2. After merge and the first green main run, require ci before Tamer opens T1. Saeed then starts S6 styling. S3 also needs T1.
- Proposed changelog — S2 / T-04 adds a runnable example API, 19 answer examples, local checks, CI and Spec Kit. All 74 local tests passed.

**20 December 2026 · Saeed · Pre-L1 preparation · Ready for review, local only**

- Updated [the prep packet](saeed-prep.md). A current-status block now replaces the old "L0 pending" and "S1 waits" instructions, and §3, §4, §6 and §7 are marked historical or ticked with evidence. New §8 is a worksheet for Lozan's revised L1 against `f9a86157` (one version for both reviews, the steps 11–15 cycle as component checks, stub harness and integrated gate, T-43 Tamer, T-42 pending agreement). §9 proposes API checks, §10 lists UI and Evidence Inspector checks with Tamer, and §11 holds the first T-04 pull request checklist and the pending decisions.
- Verification: relative links and `git diff --check` on the two edited files. Nothing was run against an application. The revised plan has not been received, so the worksheet records the original digest and leaves the revised digest open. Recheck the step numbers on receipt. All API and UI checks are proposals and none has run.
- Local readiness · Python 3.12.16 is available alongside the unsupported default 3.14. Use 3.12 for S2. Proposed changelog line — Prepared the L1 review worksheet, API checks and T-04 handoff.
- Delivery: local edits to `saeed-prep.md` and this log only, unstaged. No message sent, nothing approved.
- Blocker: Lozan's revised file and full hash. T-42 needs Lozan's agreement. Hours, freeze and sender are unconfirmed. `02-plan.md` still lists T-43 under Saeed while HANDOFF.md records Tamer's acceptance.
- Next: Saeed, with Lozan's revised file, fill §8.1 and §8.2, then reply on that exact hash. Tamer reviews the same hash. Lozan publishes only root `plan.md` after both approvals.

**20 December 2026 · Saeed · S1 complete, L1 review changes requested locally, T2 follow-up received**

- Verified GitHub main and local S1 at `6967c2b`, only [spec.md](../../spec.md), SHA-256 prefix `1925cbb1`. Lozan personally verified both sources and terms privately. Checked the attached L1 hash `f9a86157` against S1.
- L1 review found a merge cycle. Allow steps 11–13 to merge on component tests, validate 14 with the stub and require 7, 12, 13 and 14 before 15. Run integrated checks on 15. Clarify citation scope, late responses, conditional MCP retry, and AT-3/5/7 assertions.
- Tamer reported the provisional §5 correction preserves the four required passages across a corpus of 11 chunks and nine lineage groups. He reported a 1280×720 fit, seven simulated stale-response passes and a weak question-field edge (2.0–2.6:1). These are prototype findings only. Runtime checks remain open.
- Local coordination records only. Proposed changelog entry covers L0, S1, L1 review and T-43. Next is Lozan’s revised file and digest, then both reviews. Verify L1 on main before S2.

**20 December 2026 · Saeed · S6 / T-05 · Audit follow-up ready for review**

- Added R1 to the [working draft](spec-draft.md), [design handoff](../company/03-design/handoff.md) and [prep packet](saeed-prep.md). Missing payment evidence must be explicit alongside the calendar result. Clarified AT-2 freshness and AT-5 isolation evidence.
- Verified all four page 2 quotes against PDF text after removing whitespace, directional controls and an interleaved table label. Checked local links and the seven acceptance rows. The approved Studio remains unchanged.
- In a separate local review copy outside Git, tested R1 in Chrome at 1280 × 720 in both cases, a changed meeting, outage and retry, retained notice evidence, zero payment passages and public-mode separation. Tab focus showed a 3 px system outline under emulated forced colours. Tamer's independent review and all live acceptance checks remain open.
- Delivery: this four-document handoff (design handoff, prep packet, this log and the working draft). See Git history for the delivery record. Proposed changelog entry · S6 / T-05 documents partial answers and stronger freshness and isolation checks.
- Next, reconcile Lozan’s personally verified L0 rows with AT-6 and AT-7 before preparing S1 for review. Keep these notes out of the single-file specification commit.

**20 December 2026 · Saeed · S6 / T-05 and T-01 preparation · Ready for team review**

- Addressed C1–C9 in [the working draft](spec-draft.md). Kept AT-6 and AT-7 provisional and removed an unverified access date. Recorded C10 measurements, simulated scope changes and a tested forced-colours focus proposal in [the prep packet](saeed-prep.md#6-browser-findings-for-tamer).
- Checked all four Hebrew passages and their locations against page 2 after normalizing PDF whitespace, direction markers and column breaks. Matched the two meeting timestamps. Verified 21 skills, protected planning hashes and the Studio digest. Browser tests used Chrome 159. Screen readers, reduced transparency, a physical projector, live retrieval and MCP remain untested.
- This handoff covers only the draft, prep packet and this log. The approved preview and root deliverables remain unchanged. Tamer’s design feedback is independent of S1. T-42 and T-43 stay with Saeed.
- Next, send the focus reproduction in §6 to Tamer. After Lozan personally verifies both source rows, reconcile AT-6 and AT-7, prepare S1 and request review of the exact text. Keep all preparation files separate from that commit.

**20 December 2026 · Saeed · S6 / T-05 · Shared setup ready for review**

- Completed the setup referenced by `b7cdfef`. The [guide](../claude-setup.md) covers bundled Pro-build, nine ECC skills with licenses, optional full ECC and pinned Spec Kit setup. Updated both prompts, fixed three YAML descriptions and distinguished web styling from the native reference.
- Claude Code discovered all 21 commands with isolated settings. Checked metadata, links, prompt commands and four protected planning hashes. The pinned Spec Kit CLI generated nine commands in a disposable directory. No live model tests or teammate machines checked.
- Delivery is the separately authorized environment update on main. No teammate messages sent. No root planning files or application code changed. This resolves the setup dependency in the earlier entry below.
- Tamer returns the T2 and §5 review. Lozan returns the personally verified L0 sheet. Saeed reconciles AT-6 and AT-7 before S1. Spec Kit initialization remains with S2 at Stage 4.

**20 December 2026 · Saeed's agent · S6 / T-05 handoff support · Shared Claude environment published**

- **What changed and why.** Added six read-only project workflows next to the five existing ones: `desk-glass` (web styling against the approved Studio, never iOS), `desk-rag`, `desk-mcp`, `desk-spec` (S1, L1 and the Stage 4 Spec Kit gate), `desk-publish` (pre-commit readiness) and `desk-doctor` (checks a checkout against docs/claude-setup.md). SKILLS.md lists all eleven and has a "Shared setup" section. SKILLS.md, AGENTS.md, CLAUDE.md and HANDOFF.md link [docs/claude-setup.md](../claude-setup.md). Tamer.txt and Lozan.txt now give the exact sync commands, the one-time setup step and the desk commands, with T2 and L0 still read-only.
- **Verification.** Structural check of all eleven skills (folder name equals frontmatter name, description present), relative-link check of every changed file and a privacy scan of the staged diff. No live model run of the new skills and no teammate machine tested. `docs/claude-setup.md`, the project-local `/pro-build`, `/liquid-glass-design` and ECC skills, the plugin set and the Spec Kit CLI instructions are Saeed's parallel work and were not touched, staged or checked here. The project-local `liquid-glass-design` skill targets iOS 26 (SwiftUI and UIKit), so `desk-glass` bounds it to principles only.
- **Delivery.** Published to `main` at Saeed's explicit instruction, limited to the named paths (commit ID given in chat). No message was sent to Tamer or Lozan. Until Saeed publishes docs/claude-setup.md, the links to it and `/desk-doctor` report setup as pending.
- **Blocker.** docs/claude-setup.md is not on main yet. Lozan's verified L0 still gates S1. Hours, the 30 December freeze, the T-42 and T-43 transfers and the single sender are unconfirmed. Both tasks stay with Saeed.
- **Next.** Saeed: publish docs/claude-setup.md and its dependencies, then verify a final clean clone with `/desk-doctor Saeed`. Tamer and Lozan: paste the updated prompt from Tamer.txt or Lozan.txt in your own checkout after setup.

**20 December 2026 · Saeed · S6 / T-05 handoff support · Ready for review**

- Added the [skills guide](../../SKILLS.md), five project skills and links in AGENTS.md and CLAUDE.md. Optional personal tools stay separate from shared workflows.
- Claude Code 2.1.353 listed all five commands at initialization. All five passed structural validation. Checked catalog coverage, local links and diff whitespace. No live model runs or teammate machines tested.
- Published to `main` at Saeed's explicit instruction as one docs commit of ten files: the five skills, SKILLS.md, the links in AGENTS.md, CLAUDE.md and CHANGELOG.md, and this log (commit ID given in chat). No message was sent to Tamer or Lozan. No application or planning deliverables changed. Lozan’s verified L0 still gates S1.
- Next, Saeed can run `/desk-next Saeed` and compare the reported dependency with HANDOFF.md. Share these docs separately from S1 when authorized.

**20 December 2026 · Saeed's agent · S6 / T-05 and planning prep · ready for review on main.**
- **Follow-up check.** Section 5 records the successful 1280 × 720 simulated A-101 layout and keyboard check, plus revised workload figures before credit for completed work. The packet preserves both approved accents, separates health data from ingestion checks and keeps C10 outside S1. Only Lozan’s verified L0 blocks drafting S1.
- **What changed and why.** Added [saeed-prep.md](saeed-prep.md), a working packet for the wait on Tamer's follow-up and Lozan's L0. It holds practical CSS tokens from the final Studio cascade (home versus case accent and focus, the Hebrew font stack, proposed live region), an audit of AT-1 to AT-5 in [spec-draft.md](spec-draft.md) with ten ready-to-apply corrections, a blank L0 / AT-6 / AT-7 verification sheet, a §5 checklist for Tamer and draft coordination prompts. Joint decisions are marked pending. Studio (32ccb9c), the draft, approved files and teammates' logs are untouched.
- **Verification.** Measured in Chrome on the repository copy of Studio (1440 wide, answer screen only): final-cascade sizes, colours and focus rules, plus rendered contrast with the text hidden (lead 16.17:1, current nav label 8.06:1 worst case). Checked the brief's pages 1 to 4, traceability, PRD and architecture against AT-1 to AT-5. **Not run:** the reduced-motion, reduced-transparency, more-contrast and forced-colours emulations, a keyboard walk of the other screens, a screen reader, other browsers, the Hebrew font actually drawn, and the nav pill and focus-ring contrast over glass. No Lozan or Tamer result is recorded.
- **Delivery.** Published to `main` in `0aac4a6` at Saeed's explicit instruction as one docs commit of four files: the packet, this log, and one link each in HANDOFF.md and CHANGELOG.md (commit ID given in chat). No message was sent to Tamer or Lozan.
- **Blocker.** None for the packet. S1 waits on Lozan's verified L0 sources. Hours, the 30 December freeze, the T-42 and T-43 transfers and the single sender are still unconfirmed; both tasks stay with Saeed.
- **Next.** Saeed: decide whether to apply C1 to C10 in a separately authorized edit, and send the coordination prompts in section 3.3. Tamer: settle the accent, the font stack and the live region, and work through the §5 checklist. Lozan: fill sheet 3.1 and return it.

**20 December 2026 · Saeed's agent · S6 / T-05 · Refined visual reference approved and published.**
- **What changed and why.** Saeed approved the refined Liquid Glass Studio design. Added the exact standalone preview as [studio.html](../company/03-design/studio.html) (byte-identical copy, SHA-256 `f443bc44…a4f3`, embedded Heebo font and its SIL OFL 1.1 text preserved). Added a "Current visual reference" section to the [design handoff](../company/03-design/handoff.md) with local launch steps, what the prototype shows (home and case search, sidebar, question field, answer, comparison, inspector simulation, demo dialog), the reduced-motion, reduced-transparency and contrast fallbacks, what stays, and which styling is superseded. Added §12 to the [visual spec](../company/03-design/saeed-visual-spec.md) with measured values and how D-1 to D-6 stand against the prototype. Updated HANDOFF, START-HERE, README, the docs index, CHANGELOG and BUILD-STATE. The original three screens still define the RTL layouts and every functional and accessibility requirement. It is a simulated prototype, not the application.
- **Verification.** Opened the repository copy from disk in Chrome. No console errors. Case search, single-match Enter and the free-text combined question worked. The 45-day answer, citation and meeting date and time are fully visible at 1440 × 871, 1280 × 720 and 1280 × 600 with no horizontal overflow (composer overhangs 3 px at 600). Real Enter and Escape presses: the citation opens the comparison with one highlight, Escape twice returns to the answer with focus on the citation. Contrast on the fallback panel was calculated from the CSS. Four hash-bound files unchanged. No root `spec.md` or `plan.md`. **Untested:** the fallbacks in a browser, Firefox and Safari, narrow widths, blur performance, a real projector, a screen reader.
- **Delivery.** Published directly to `main` at Saeed's explicit instruction, with named paths only. The commit ID is in the chat report. Retired editorial files stay local and untracked. Tamer's and Lozan's logs untouched.
- **Blocker.** None for this change. L0 is still pending. Three points are open for Saeed and Tamer: the case-screen accent (`#004FBE` in the prototype against D-3 `#0B54F0`), whether Heebo leads the font stack (D-2), and a live-region pattern for the loading-to-answer swap.
- **Next.** Lozan: finish L0 and define AT-6 and AT-7. Tamer: open the preview, review it against the handoff states and decide the live-region pattern. Saeed: settle the accent and typeface with Tamer, reconcile Lozan's report, then S1 as a single-file `spec.md` commit.

**19 December 2026 · S6 / T-05 · Design approved.** Saeed approved the revised design after T2 and requested publication on main. The visual specification, design handoff and draft scenarios include the three-source answer, Inspector states, focus and case-switch requirements. Checked the three original image fingerprints, planning hashes and documentation links. Browser checks await implementation. Next, Lozan supplies verified L0 passages, access dates and reuse notes. Saeed reconciles AT-6 and AT-7 before the separate S1 commit.

**19 December 2026 · S6 / T-05 · Ready for review, local only.** Reconciled Tamer’s report on 51bd681 with the original screens, page 2 of the course brief and architecture §4.1. Updated the visual spec, handoff, draft scenarios and shared status. Checked contrast arithmetic and Inspector row counts. No application, browser-layout or provisional-corpus test is claimed. Saeed reviews the six defaults. Lozan supplies verified L0 evidence before S1. Tamer checks draft-only numbering before T1.

**19 December · Saeed's agent · S6 / T-05 · ready for review (design approval not given or recorded)**
- **What changed and why.** Added [saeed-visual-spec.md](../company/03-design/saeed-visual-spec.md), a docs-only visual spec built on the exact three original screens and not on the retired editorial assets. It records reference dimensions and proportions, type scale, spacing, colours, RTL and numeric alignment, component states, the separate Evidence Inspector with a Hebrew layout sketch, and a 1280×720 / 1440×900 acceptance checklist. Every value is labelled measured, derived, estimated or proposed. Key findings: each reference is a 1440×900 design drawn at ×1.10; the references are larger than the handoff's 32/20/16 type proposal (answer ≈ 32 px, date ≈ 43 px); the measured placeholder grey is 3.97:1 and fails AA; the references drift between screens (sidebar edge, top bar, chevrons, icons). Files: that spec, this page and `CHANGELOG.md`.
- **Verification.** Pixel measurements and contrast ratios were computed with a script over the three PNGs. The four hash-bound files still match `BUILD-STATE.md`. No root `spec.md` or `plan.md` exists. **Untested:** nothing is built, so there is no overlay against the PNGs. Type sizes and the sidebar radius are estimates (±15 %). The Inspector layout, all hover, focus and error states, and the B-202, Evidence-Only and public views are proposals with no reference screen.
- **Delivery.** Pushed to `main` at Saeed's explicit instruction, as one commit of exactly these three files. The retired editorial mockups, CSS, fonts and review screenshots stay local and untracked. No approval is recorded for Tamer or Lozan.
- **Blocker.** None for the spec. S1 still waits on Saeed's design decision and Lozan's verified L0 sources. Decisions D-1 to D-6 in the spec are open.
- **Next.** Saeed: read the spec, then decide D-1 to D-6 and say plainly if you approve the design. Tamer: continue T2 and review sections 6 and 7 of the spec (states and Inspector). Lozan: continue L0 per [lozan.md](lozan.md). After the design decision and L0, Saeed starts S1.

**19 December · S6 / T-05 · GitHub review** — Prepared the review branch with original screens, draft specification, engineering documents and separate agent prompts. Excluded retired mockups and private course material. Verify the remote checkout before distribution. Next, Tamer returns T2 and Lozan returns L0 with the reviewed commit. Saeed reconciles findings before S1.

**19 December · S6 / T-05 · Review 04** — Sent Claude the three exact screen paths and ownership split. Claude confirmed the original references and flagged the illustrative clause and missing inspector. Recorded design defaults, updated the S1 draft and prepared [Tamer’s](../../Tamer.txt) and [Lozan’s](../../Lozan.txt) prompts. Verified write permissions for all three through GitHub. Local handoff only. No implementation checks. Next, collect T2 and L0 reports and resolve findings before finalizing S1.

**19 December · S6 / T-05 · Review 03** — Restored the three original images, gallery and design guide. Updated agent instructions and prepared the review checklist and draft specification. Checked the original question view against Saeed’s screenshot. The images do not test application behavior. Local review only. Next, Saeed and Tamer decide the four visual and interaction questions while Lozan verifies L0. S1 awaits both. All earlier design measurements and next steps below refer to a retired concept.

### Historical entries

**19 December · Saeed's agent · S6 / T-05 · ready for review (design approval not given or recorded)**
- **What changed and why.** Revised `01-ask.html` to put the compact question, the 44 px cited 45-day answer and the separate meeting time ("12.05.2030 בשעה 10:00") on the first screen, with the detailed comparison below and the full inspector kept on its own page. Raw status codes moved into a collapsed "פרטים טכניים" block (and, with Hebrew first, onto the Evidence page); chunk ids left the rail. Labels are descriptive Hebrew. Yellow is now used only for the selected passage: four hover rules and the text selection were changed in `css/`. Every mockup carries a "תצוגה לדוגמה" strip and the meeting has a "נתון לדוגמה" tag. Files: `03-design/01-ask.html`, `02-evidence.html`, `03-states.html`, `css/components.css`, `css/base.css`, `css/tokens.css` (comment), `handoff.md`, `review/*.png`, plus this page and `CHANGELOG.md`.
- **Verification.** Rendered in headless Chrome and measured element positions at 1280×720 and 1440×900: answer ends at 515, citation 478–506, meeting band ends at 691 (date and time end at 635), comparison starts at 739; no horizontal overflow at 1280, 1440 or 1920 on all three pages. Real Tab, Enter, Space and Escape presses in Chrome: focus order, visible ring, citation opens the right source, one yellow highlight, Escape returns focus to the toggle. Four hash-bound files unchanged. **Untested:** a real 1280×720 *screen* (the viewport is about 600 px once the toolbar is counted), Lighthouse, screen reader, keyboard walk of the Evidence and States pages, and the Impeccable detector after this revision.
- **Delivery.** Local only. Nothing staged, committed, pushed or published. I did not record any approval, and I spoke for neither Tamer nor Lozan; their pages still read "starting position".
- **Blocker.** None for the design pass. S1 waits on your design decision and on Lozan's verified L0 sources. Whether to move T-42 and T-43 and the team's hours are still unconfirmed.
- **Next.** Saeed: open `review/01-ask-1280x720.png`, then `01-ask-1440x900.png`, and decide the four questions at the end of the [design handoff](../company/03-design/handoff.md). Say plainly if you approve, and the approval gets recorded then. Tamer: keyboard, state and corpus review per [tamer.md](tamer.md), plus the five accessibility findings in the handoff. Lozan: L0 source sheet per [lozan.md](lozan.md). After the design decision and L0, Saeed starts S1.

**19 December · Starting position** — Static examples exist. No design approval, verified source handoff or S1 commit recorded here. Next action is the projector check. Use the [closing template](../../HANDOFF.md) for each new entry.
