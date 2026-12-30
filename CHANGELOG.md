# Legal Desk changelog

Use [HANDOFF.md](HANDOFF.md) for current assignments. The repository owner consolidates shared changes here. Record the date, task, impact and evidence. Move entries to a release only after verifying the relevant Git history. No application release yet.

## 29 December 2026

- T-71 recorded [44 passing checks](test-results.md) on 7e8cf5c across the Evidence-Only baseline and three consecutive live Claude Sonnet 5.5 runs. The standalone AT-5 trial is additional evidence.

## 28 December 2026

- T-12 added optional [field routing](evals/fields-report.md) for the mock cases. On fresh Hebrew wording, field routing retained 32/38 relevant results for A-101 and 34/38 for B-202. It admitted 3/43 unsupported requests. This missed the combined target. The default and original holdout remain unchanged.

- T-12 added the optional guarded BGE mode. [Fresh Hebrew verification](evals/guard-report.md) measured 52/57 supported hits and 40/44 correct rejections. The default and prior evaluations are unchanged.
- T-12 added optional local multilingual reranking. [Two Hebrew evaluations](evals/bge-report.md) show improved retrieval and remaining false admissions. Default unchanged.

- T-12 follow-up adds an opt-in Hebrew case filter and [paired evaluation](evals/retrieval-followup.md). The default and the original holdout are unchanged.

- Integrated case and public retrieval, version-aware answers, Claude selection with a persistent spend guard, scoped document views and real calendar reads. See the [retrieval limitations](evals/retrieval-report.md).
- Added [isolated acceptance results](test-results.md), expandable citations, the evidence inspector, an RTL browser test and a packaged UI. Live model verification is outstanding.
- Added [demo instructions](DEMO.md) and [candidate checks](RELEASE.md).

## 27 December 2026

- Saeed enabled independent development. PRs and up-to-date CI remain mandatory, with asynchronous peer feedback. See [the workflow](HANDOFF.md#independent-development).
- [T-40](https://github.com/saeedkhoury/legal-desk/pull/8) merged at `0c9766b`. [Main CI passed](https://github.com/saeedkhoury/legal-desk/actions/runs/52117298649). The resolver chooses signed overrides and excludes unsigned drafts. Mixed-topic false refusals still need measurement.

## Verified 24 December 2026

- S6 / T-60 · Saeed approved the [RTL styling and preview](frontend/S6.md). React integration remains with the T3 owner.
- S2 / T-04 · [PR #2](https://github.com/saeedkhoury/legal-desk/pull/2) merged at 931b67b. [Main CI](https://github.com/saeedkhoury/legal-desk/actions/runs/51628314258) passed all 74 tests and ci became mandatory.
- L1 / T-02 · [Plan Revision 3](plan.md) landed alone at `714081d` after S1. Verified published SHA-256 prefix `d32056cc`. S2 can start.

## Team review · 20 December 2026

- S1 / T-01 · Published [spec.md](spec.md) Revision 3 alone in `6967c2b` after private L0 verification and Lozan’s PASS. L1 / T-02 remains under review. Tamer passed §2 of `f9a86157` and accepted T-43. See [current assignments](HANDOFF.md).

- S6 / T-05 · Completed [Claude setup](docs/claude-setup.md) with Pro-build and nine licensed ECC skills alongside eleven Legal Desk workflows. Updated the [design review prompt](docs/handoffs/Tamer.txt) and [source review prompt](docs/handoffs/Lozan.txt). Command discovery passed with isolated settings. Tested the pinned Spec Kit initializer outside the project for Stage 4.

- S6 / T-05 handoff support · Extended the [skill catalog](SKILLS.md) from five to eleven project workflows: `desk-glass` (web styling against the approved Studio), `desk-rag`, `desk-mcp`, `desk-spec`, `desk-publish` and `desk-doctor`. All are read-only by instruction. SKILLS.md, AGENTS.md, CLAUDE.md, HANDOFF.md and both teammate prompts now link [docs/claude-setup.md](docs/claude-setup.md) for the one-time setup, and the prompts give exact commands. Evidence: structural checks and link checks only; no live model run and no teammate machine tested. Spec Kit initialization stays at Stage 4. L0 and T2 stay read-only. No application, `spec.md` or `plan.md`.

- S6 / T-05 handoff support · Added the [skill catalog](SKILLS.md) and five Claude Code project workflows for assignment checks, public evidence, design review, acceptance checks and session handoffs. Claude Code listed all five during local initialization. Task ownership and planning order stay unchanged.

- S6 / T-05 · Saeed's [prep packet](docs/handoffs/saeed-prep.md) collects Studio CSS tokens and checks for the UI reviewer, a ten-point audit of the AT-1 to AT-5 draft (C1 to C10), blank L0 / AT-6 / AT-7 and clause §5 sheets, draft coordination prompts and a workload cross-check. Proposals only: nothing is approved by Tamer or Lozan, the reduced-motion, reduced-transparency, forced-colour and screen-reader checks have not run, and hours, the freeze and the T-42 / T-43 transfers are unconfirmed. L0 remains open. No application, `spec.md` or `plan.md`.

- S6 / T-05 · Saeed approved the refined [Liquid Glass Studio preview](docs/company/03-design/studio.html) as the current visual reference. It is a simulated design prototype only, with a byte-identical embedded Heebo font and its OFL text. The [design handoff](docs/company/03-design/handoff.md) and [visual spec §12](docs/company/03-design/saeed-visual-spec.md) record launch steps, what it supersedes and three open points (accent, typeface, live regions). Evidence: opened from disk in Chrome with no console errors, answer, citation and meeting visible at 1440 × 871, 1280 × 720 and 1280 × 600, real Enter and Escape focus return. Fallbacks not browser-tested. L0 remains open. No application, `spec.md` or `plan.md`.

## Team review · 19 December 2026

- S6 / T-05 · Saeed approved the [revised design](docs/company/03-design/saeed-visual-spec.md) after Tamer’s T2 review. All six design decisions are recorded. L0 remains open before S1. No implementation or runtime testing is included.

- S6 / T-05 · T2 received against 51bd681. [Design review](docs/company/03-design/handoff.md) now covers all three AT-1 sources, Inspector states, stale responses, focus, contrast and draft-only clause isolation. The approval above supersedes the earlier review status.

- S6 / T-05 · [Saeed's visual spec](docs/company/03-design/saeed-visual-spec.md) documents the original three screens with measured, derived, estimated and proposed values, the separate Evidence Inspector layout and a 1280×720 / 1440×900 checklist. Evidence: pixel measurements and contrast ratios from the three PNGs. Nothing is built; design approval, T2 and L0 remain open.

- S6 / T-05 · The [GitHub handoff](START-HERE.md) on main replaces the archive. The two reviewers can work independently from the same commit.

- S6 / T-05 · [Review 04](START-HERE.md) records Saeed’s choice of the original three screens, checks team write access and provides two review prompts. T2 and L0 remain open.

- S6 / T-05 · [Review 03](START-HERE.md) restores the original three blue RTL screens, replaces the editorial direction and supplies member checklists and a draft for S1. Approval and L0 remain open.

### Earlier work · editorial design superseded

- **T-05** · Three Hebrew RTL design examples are available for review in the [design folder](docs/company/03-design/). The displayed timings and model results are examples. Design approval and application testing are pending.
- **S6 / T-05, revision 2** · The Ask example now shows the cited 45-day answer and the separate meeting time together on the first screen at 1280×720 and 1440×900, with the comparison below and the full inspector on its own page. Technical codes are out of the main reading path, labels are descriptive Hebrew, yellow marks only the selected passage, and every example is labelled as sample data. Evidence: element positions measured at both sizes, plus real Tab, Enter, Space and Escape checks, are recorded in the [design handoff](docs/company/03-design/handoff.md). Design approval, Tamer's review and screen-reader checks are pending.
- **S6 / T2** · The design and UI leads share UI/UX. The design lead covers typography, layout and styling. The UI lead covers React interactions, integration and accessibility. See the [team plan](docs/company/02-team-plan.md).
- **Coordination** · Added shared agent instructions, a startup page, personal handoffs and a closing report format. Use main for the current copies.

## Planning history

- **18 December 2026** · Stage 1 approved. Stage 2 advanced under an explicit unreviewed override. See the [approval record](BUILD-STATE.md). This records a decision, not an independent review pass.
- **Initial baseline** · Commit `6b5cef0` contains the project brief, Stage 1 drafts and build state.
