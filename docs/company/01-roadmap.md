# Legal Desk: Roadmap

**Status: DRAFT v0.1 for team review.** Date: 2026-12-16. Companion to [01-prd.md](01-prd.md) and [01-traceability.md](01-traceability.md). Dates are provisional until the team confirms its hours ([01-team-review.md](01-team-review.md)). The Israeli work week (Sunday to Thursday) is assumed.

## 1. Key dates

| Date | What |
|:--|:--|
| Wed 16 Dec 2026 | Stage 1 drafts ready for team review |
| Thu 17 Dec | Target: Stage 1 approved |
| Sun 20 Dec | Target: Stage 2 approved (architecture, plan, retrieval evaluation design, readiness review) and Stage 3 (light design) approved |
| Mon 21 Dec | Root `spec.md` committed, then `plan.md` committed (two separate commits, before any implementation code). Then the Stage 4 scaffold and spec-kit setup. |
| Thu 24 Dec | **M1:** the pipeline passes AT-1 to AT-5 through a script |
| Sun 27 Dec | **M2:** the full UI passes 7/7 live, with the P1 differentiators in place. **Stretch checkpoint.** |
| **Mon 28 Dec** | **FEATURE FREEZE.** No new features after this. Apply the cut order to optional items only. Mandatory gaps remain release blockers. |
| 29 Dec to Sat 2 Jan | Hardening: bug fixes only, three consecutive green runs, clean-clone test, README, `sources.md` verification, secret scan, two timed rehearsals |
| Sun 3 Jan | Release candidate tagged. Repository made public (user action). Link checked from a logged-out private window. |
| **Mon 4 Jan** | **Target submission** (user sends the email) |
| **Tue 5 Jan** | **Deadline.** This is the delivery buffer day. Emergency fixes only. |

## 2. Capacity-fit check (honest view)

Estimates are rough team-hours assuming AI-assisted development. Review, testing and decisions are still human time.

| Work package | Hours |
|:--|:--|
| Stages 1 to 4 reviews, approvals and setup | 14 |
| Mock corpus authoring plus team legal-wording review | 6 |
| F1 Knowledge Base, ingestion, case-filtered retrieval | 8 |
| F5 Public-guidance collection and `sources.md` | 5 |
| F2 MCP server, client, mock meeting data, helper | 5 |
| F3 Answer orchestration: Claude, citations, status taxonomy, Evidence-Only | 10 |
| F4 UI baseline (RTL, answer view, states floor) | 10 |
| F4 P1 UI: citation highlight, Evidence Inspector, conflict view | 12 |
| F6 Acceptance runner, eval sets, demo kit basics | 7 |
| README, final `spec.md` and `plan.md`, hardening | 6 |
| **P0 + P1 total** | **about 83** |
| P2 extras (D-05, D-08, D-09 polish) | about 11 |
| Stretch (S-01 to S-03) | about 20 |

| Capacity at 8 to 10 h per person per week, 3 people | Team hours |
|:--|:--|
| 16 Dec to 28 Dec (about 1.7 weeks) | about 41 to 51 |
| 28 Dec to 4 Jan (hardening week) | about 24 to 30 |
| **Total** | **about 65 to 81** |

**Decision needed before approval.** The full plan exceeds available time by 2–18 hours overall. Even reserving the last six hours for hardening leaves 77 hours before freeze against 41–51 available. Adding a few hours in one week cannot close that gap. Treat the milestones as targets at risk.

**Proposed smaller release.** Skip P2 and stretch. Use one RTL screen, inline cited passages, a simple expandable model-input list and a short text explanation of precedence. Share one evidence view between live and keyless modes. Use a command-line test runner. Preserve all mandatory scenarios and error distinctions. Each owner should estimate this smaller scope before approval. If it still exceeds confirmed capacity, agree on additional hours or a revised internal freeze while protecting clean-clone testing and the January 5 deadline.

## 3. Milestones

| Milestone | Scope | Done when |
|:--|:--|:--|
| **M0 Documents** | Stage 1 to 3 approved, root `spec.md` and `plan.md` committed separately | Two commits in Git, before code |
| **M1 Pipeline** | F1, F2, F5, and F3 in script form. Mock corpus reviewed. | AT-1 to AT-5 pass by script; AT-6 and AT-7 pass once public sources are collected |
| **M2 Product** | F4 UI with D-01, D-02, D-03, D-04, D-06, D-10 | 7/7 live through the UI; Evidence-Only works without a key |
| **M3 Freeze** | D-07 runner finished; P2 items only if time remains | Feature freeze on 28 Dec |
| **M4 Hardening** | Three consecutive green runs; clean-clone test by a non-author on a second machine; README and `test-results.md` final | Release candidate on 3 Jan |
| **M5 Submit** | Format checklist, link check, email drafted | Sent on 4 Jan by the user |

## 4. Spec-kit feature plan (stage 5)

Each large feature runs the spec-kit flow on its own `feat/` branch and ends in a pull request: specify, clarify, plan, tasks, analyze, implement, converge. Features live in `specs/NNN-name/`.

| Order | Feature | Covers |
|:--|:--|:--|
| 1 | F1 Knowledge Base and case-filtered retrieval | M-05 to M-09, D-03 data |
| 2 | F2 MCP meeting tool and client | M-10 to M-12 |
| 3 | F5 Public-guidance collection | M-15 to M-17, AT-6, AT-7 |
| 4 | F3 Answer orchestration and Evidence-Only mode | M-04, M-13, M-14, D-06, D-10 |
| 5 | F4 Hebrew UI, citations, Evidence Inspector, conflict view | M-01, D-01 to D-04 |
| 6 | F6 Acceptance runner and demo kit | M-21, M-22, M-26, D-07, D-09 |

## 5. Cut order (when behind, cut from the top)

1. All stretch (S-01 to S-03)
2. D-09 demo polish beyond the mandatory scenarios
3. D-05 timing details (keep the MCP badge needed by M-13)
4. D-08 extra states beyond the D-01 floor
5. D-04 side-by-side view falls back to the textual explanation
6. D-02 passage highlighting falls back to showing the cited clause text

**Never cut:** P0, the D-01 quality floor, D-03 Evidence Inspector, D-06, D-07, D-10.

## 6. Stretch gate

Stretch work starts only if, at the Sun 27 Dec checkpoint, 7/7 pass live **and** every P1 item is done. Any stretch item must finish before the freeze or it is dropped. Stretch never touches the meeting mechanism (decision 10).

## 7. Roadmap

### Now (to the freeze, 28 Dec)
- M0 documents, then M1 pipeline, then M2 product
- P1 differentiators: D-01, D-02, D-03, D-04, D-06, D-07, D-10

### Next (after the freeze, to 4 Jan)
- Hardening, clean-clone test, README, `test-results.md`, rehearsals, secret scan, submission checklist

### Later (only if the cut order allows)
- P2 extras, then stretch S-01 to S-03

## 8. Clean-clone and submission checklist (for M4 and M5)

- [ ] Fresh clone on a second machine, README steps only, first answer in 10 minutes or less
- [ ] Live mode: 7/7 for three consecutive runs; `test-results.md` regenerated
- [ ] Keyless mode verified and reported separately
- [ ] Reset command restores the demo state
- [ ] Secret scan clean; no key, no private data in the repo or its history
- [ ] Root files present: `README.md`, `spec.md`, `plan.md`, `sources.md`, `test-results.md`
- [ ] `spec.md` and `plan.md` commits precede the first implementation commit
- [ ] Repository public; link opened logged out in a private window
- [ ] Email drafted exactly in the PDF's format, with all three full names and the link; **the user sends it**
