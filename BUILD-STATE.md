# Legal Desk

- Project type(s): Web (Hebrew RTL React/Vite UI) + System (Python backend, RAG, MCP server)
- Track: Product (stages 0 and 8 skipped; 7 compressed to a submission checklist; 9 dropped)
- Stage 3 Design approved by Saeed on 2026-12-19. Stage 2 advanced under an unreviewed override on 2026-12-18.
- Next step · [L1 review](HANDOFF.md). L0 privately verified. [S1 Revision 3](spec.md) published at `6967c2b`. Lozan revises the draft before Saeed and Tamer review it again. Tamer accepted T-43 and the 30 December target. T-42 stays with Saeed pending agreement.
- Last updated: 2026-12-20
- Model policy: auto routing (haiku / sonnet / opus) · Fable: off
- Main-session model: sonnet (opus for stage 2)
- Spec mode: spec-kit (set up in stage 4)
- Dual review: every PR (Claude + Codex, `references/cross-review.md`). Confirm Codex is available in stage 2.
- Readiness: UNREVIEWED (explicit CEO override on 2026-12-18; Codex returned REVISE in all four rounds: 13, 9, 5 and 2 findings, all dispositioned in `docs/company/02-review-log.md`; the revisions made after round 4 were never reviewed; no round returned APPROVED)

## Gates
| # | Department | Status | Date | Artifact |
|---|---|---|---|---|
| K | Kickoff | approved | 2026-12-16 | docs/company/00-brief.md |
| 0 | Founder Office | skipped (college project, no market) | | |
| 1 | Product | approved | 2026-12-18 | docs/company/01-prd.md, 01-traceability.md, 01-roadmap.md |
| 2 | Engineering Leadership | approved with UNREVIEWED override (no approved readiness review) | 2026-12-18 | docs/company/02-architecture.md, 02-plan.md, 02-team-plan.md, adr/ADR-001 to ADR-007 |
| 3 | Design | approved by Saeed | 2026-12-19 | [Visual specification](docs/company/03-design/saeed-visual-spec.md) |
| 4 | Platform / DevOps | pending | | docs/company/04-platform.md |
| 5 | Engineering | pending | | backlog below |
| 6 | QA & Security | pending | | docs/company/06-launch-readiness.md |
| 7 | Release | pending (compressed: submission checklist) | | docs/company/07-releases/ |
| 8 | Go-to-Market | skipped (not commercial) | | |
| 9 | Operate & Grow | dropped (nothing runs after submission) | | |

## Decisions

- 2026-12-20 · Saeed approved the refined [Liquid Glass Studio preview](docs/company/03-design/studio.html) as the current visual reference. Simulated design prototype only. The three original screens still define the RTL layouts and the functional and accessibility requirements. The prototype supersedes only the surface styling. Open: case-screen accent `#004FBE` against D-3 `#0B54F0`, whether Heebo leads the font stack (D-2), and a live-region pattern. L0 stays pending.
- 2026-12-19 · Saeed requested hands-on UI/UX and styling alongside Tamer. The updated [team plan](docs/company/02-team-plan.md) splits T-05 and T-60 within their original estimates. It supersedes the earlier single-owner design assignment. The T-42 and T-43 transfers, teammate hours and freeze remain provisional. Saeed approved the revised design on 2026-12-19 (see Stage 3 design decisions below).
- 2026-12-16: Team is 3 (Saeed Khoury, Lozan Amer, Tamer Ibrahem), which satisfies the brief's 3 to 4 rule.
- 2026-12-16: Python (FastAPI) + React/Vite; Claude API for answers, local multilingual embeddings; Hebrew docs and UI (RTL).
- 2026-12-16: Runs locally only on a desktop browser; no hosting.
- 2026-12-16: Login (2 seeded lawyers), SQLite and multi-turn chat are stretch, built only after 7/7 acceptance tests are green. Stretch features are cut first if time is tight; professional UI quality is not sacrificed (priority corrected 2026-12-16).
- 2026-12-16: Academic ambition is 100/100 (not a success criterion). Business model none and no payments confirmed. Stage 1 uses three requirement categories: MANDATORY / PRODUCT DIFFERENTIATORS / STRETCH. User must approve Stage 1 deliverables before Stage 2.
- 2026-12-16: Success target is 7/7 acceptance tests plus an on-time submission by Tue 5.1.2027.

## Agent coordination

Start with [HANDOFF.md](HANDOFF.md). Record per-person progress in [docs/handoffs](docs/handoffs/) and consolidate verified outcomes in [CHANGELOG.md](CHANGELOG.md).

## Backlog
Ordered by the roadmap (`docs/company/01-roadmap.md`). Original freeze target 28 Dec. Proposed revision 30 Dec pending team confirmation. Target submit: Mon 2027-01-04. Deadline: Tue 2027-01-05.
### Now
- [x] Stage 1 approved 18 December 2026
- [x] Stage 2 advanced with unreviewed override. Retrieval experiment and M1 checks remain pending implementation.
- [x] Stage 3 · Saeed approved the revised three-screen RTL design and D-1 through D-6 following Tamer’s T2 review. Runtime validation remains pending.
- [ ] Root `spec.md`, then `plan.md`, each in its own commit before any implementation code
### Next (spec-kit features, in order)
- [ ] F1 Knowledge Base and case-filtered retrieval (M-05 to M-09)
- [ ] F2 MCP meeting tool and client (M-10 to M-12)
- [ ] F5 Public-guidance collection and sources.md (M-15 to M-17, AT-6, AT-7)
- [ ] F3 Answer orchestration and Evidence-Only mode (M-04, M-13, M-14, D-06, D-10)
- [ ] F4 Hebrew UI, citations, Evidence Inspector, conflict view (M-01, D-01 to D-04)
- [ ] F6 Acceptance runner and demo kit (M-21, M-22, M-26, D-07, D-09)
### Later
- P2 extras: D-05, D-08, D-09 polish (only if the cut order allows)
- Stretch: demo login, SQLite, multi-turn chat (only after 7/7 live and all P1 done at the 2026-12-27 checkpoint)
### Done
- [x] Kickoff and brief approval (2026-12-16)

## Stage 3 design decisions (Saeed, 2026-12-19)
Source of truth: [saeed-visual-spec.md](docs/company/03-design/saeed-visual-spec.md) section 10 and the [design handoff](docs/company/03-design/handoff.md). The three original PNGs in `docs/company/03-design/original/` are the design basis. Treat font size and spacing as starting points; the teacher's text and legible citations take priority over exact line breaks.

| # | Decision | Approved direction |
|---|---|---|
| D-1 | Type scale | Adopt the estimated scale (title about 56, answer about 32, date about 43) and retire 32 / 20 / 16. Start there and verify with an overlay. |
| D-2 | Hebrew typeface | Self-host a licensed Hebrew sans. System sans and Arial are fallbacks. The face is not yet named. |
| D-3 | Accent colour | `#0B54F0` (measured) in place of `#065FCE`. |
| D-4 | Prompt-row chevrons on the Question screen | Mirror from ">" to "‹". |
| D-5 | Active navigation item | Blue label on a pale fill with a selection bar. |
| D-6 | "בדיקת מקורות" in the answer label row | End of the label row. |

Gate history:
- 2026-12-18: Stage 3 started under the Stage 2 unreviewed override. Editorial mockups were produced and later retired.
- 2026-12-19: Saeed selected the original three screens (S6 / T-05). The visual spec was written and pushed in `51bd681`.
- 2026-12-19: Tamer's T2 review was received against `51bd681` and reconciled by Codex into the design handoff and logs. Tamer's own sign-off is not recorded here.
- 2026-12-19: Saeed approved the revised design including D-1 to D-6 (Approvals log).
- 2026-12-20: Saeed approved the refined Liquid Glass Studio preview as the visual reference for surface styling (Approvals log). Layouts and requirements unchanged.

Stage 3 checklist:
- [x] Original three screens are the only design basis; editorial HTML and v2 review are retired and are not published.
- [x] Visual spec labels values as measured, derived, estimated or proposed.
- [x] T2 review received and reconciled.
- [x] D-1 to D-6 approved by Saeed.
- [x] S1 published alone. Application work waits for the separate root `plan.md` commit.
- [ ] Overlay of the built screens against the PNGs (nothing is built yet).
- [ ] 1280 × 720 and 1440 × 900: answer, citation and meeting visible without scrolling, checked on a real screen and projector.
- [ ] Contrast, focus and keyboard checks on the built UI (placeholder grey fails AA in the reference; spec proposes `#6B7280`).
- [ ] States with no reference (hover, focus, loading, retry, missing evidence, no meeting, MCP unavailable, B-202, public results, Evidence-Only) and the Evidence Inspector reviewed by Tamer.
- [ ] Evaluate Tamer’s recommendations on the built UI. Check Heebo first across platforms and verify licensing. Test home `#0B54F0`, case `#004FBE`, a persistent polite live region and preserved focus.
- [ ] Retest the question field in normal and forced colors. Tamer measured 2.0–2.6:1 on one edge. Check 3px outlines with 3px offset and test reduced motion, transparency and higher contrast.
- [ ] Verify explicit R1 missing-payment text beside the meeting and separate retrieved, submitted and excluded evidence views with reasons for exclusions.
- [x] Lozan reported personal verification of both sources and reuse terms before S1. The report stays private.
- [x] Tamer confirmed §5 was free in both original A-101 documents and passed §2 of draft `f9a86157`. Validate the provisional corpus at runtime after L1.

Next up is Lozan’s revised L1. Resolve the API and test dependencies in [Saeed’s review notes](docs/handoffs/saeed.md) before publication.

## Stage 2 decisions (gate advanced by override)
- 2026-12-18: Stack and shape (ADR-001), separate MCP process over streamable HTTP with a stdio fallback (ADR-002), file-based KB with a case-filtered in-process index (ADR-003), local ONNX embeddings with a lexical hybrid, **provisional** until the pre-registered experiment (ADR-004), evidence-first answering where code decides facts and Claude narrates (ADR-005), clean-clone launcher `dev.py` with Python 3.11 to 3.13 and a prebuilt UI at the release candidate only (ADR-006), Haiku 5.5 for development and Sonnet 5.5 for final runs with a cost guard (ADR-007).
- 2026-12-18: PRD decision 11 was respected. A throwaway retrieval spike was started by mistake, stopped within minutes, its output never read and its files deleted. The experiment runs only after the `spec.md` and `plan.md` commits.
- 2026-12-18: Work split proposed in `docs/company/02-team-plan.md`: Saeed = A (retrieval, answering, backend, repo owner), Lozan = B (MCP, public sources, tests, README), Tamer = C (corpus, design, UI, release checks). The public collection moved from role C to Lozan to balance hours. Hours: 28, 28, 27 (83 total). Each person has at least four planned pull requests; first pushes are `spec.md` (Saeed), `plan.md` (Lozan), mock corpus (Tamer). **Roles are provisional until each person confirms.**
- 2026-12-18: Plan scope is split into Core (81 h of 86 scheduled) and Upgrade (5 h). Core needs about 72 h before the freeze against about 34 to 43 h at 8 to 10 h per person per week (recomputed from Fri 18 Dec in plan section 1). Recommended: about 14 h per person per week with the freeze on Wed 30 Dec (no slack), or an explicit scope decision (Core already excludes the only optional items). Open for the user.
- 2026-12-19 · GitHub collaborator permissions checked. All three have write access. No invitations needed.
- 2026-12-18: No Claude prices were looked up. Task T-41 checks them; the cost table in `02-architecture.md` section 11 is volume only.

## Stage 1 decisions (user, 2026-12-16)
- General Q&A across both cases; notice period is the flagship.
- Keyless graders get Evidence-Only mode (no replayed answers; recorded outputs are test artifacts only). Seven tests reported in live mode; keyless reported separately.
- Meeting date changed by an external helper editing mock JSON; the MCP tool stays read-only.
- Conflict logic is metadata-driven; the LLM narrates.
- Public KB topic: employment notice periods. Mock corpus: realistic Hebrew, no payment terms, 6 to 8 distractors, no extra durations or meeting dates.
- Capacity assumption 8 to 10 h per person per week (provisional); freeze 28 Dec; roles and demo presenters provisional.
- Staff announce the demo date; 5-minute split across three presenters.
- Open for the user: PRD decisions 9 (root spec.md and plan.md from spec-kit) and 12 (ship process docs in the public repo); team roles, hours, repo owner, email sender.
- Found `docs/company/01-team-review.md` (not created by the Stage 1 drafting step); left untouched and linked.

## Services
| Service | Status | Environments |
|---|---|---|
| GitHub repo | not created (user creates it, public, level C) | main + feature branches |
| Claude API | key not set (env var only, never committed) | local |
| Hosting | N/A (local only) | |
| Payments | N/A | |

## Approvals log (level B)
| Date | Action | Scope | User's words |
|---|---|---|---|
| 2026-12-16 | Brief, Product track, Fable off | docs/company/00-brief.md | "Approved" |
| 2026-12-18 | Stage 1 deliverables (PRD, traceability, roadmap) approved; start Stage 2; assign each member work with at least one important push | docs/company/01-*.md | "Stage 1 approved, start Stage 2 also prepare part for every each of us to do , we need to make at least one important push for each so assign tasks to each of the members ." |
| 2026-12-18 | Stage 2 gate approved with an UNREVIEWED override: proceed without an approved readiness review; start Stage 3 | Bound to SHA-256: `01-prd.md` `24aee95dbd95b3c1b5fe8ec3b77553d9c2b5cb70487617382f3dffa40f966153`; `01-roadmap.md` `45951767be660614afc42b4893f4f5bb6556f69dacca870ec336a924641ca540`; `02-architecture.md` `e2635e7d886fa70972d284a8dd6a5b0c4cc88e8ce48af72b6bf139602bec8b41`; `02-plan.md` `e83cfd30d744f21742509fa3dd6b1c40bfa362f5c061f9f65283385778542715`. Does not cover the team's hours, freeze or the T-42/T-43 move (still open) | "Record the unreviewed override and start Stage 3" |
| 2026-12-19 | Stage 3 design approved by Saeed following T2 | [Design handoff](docs/company/03-design/handoff.md) and [D-1 through D-6](docs/company/03-design/saeed-visual-spec.md). L0 remains open. | “I approve the revised design.” |
| 2026-12-19 | Publish this one docs update directly to `main` (level C, planning-docs exception): the ten reviewed paths only, no force push | The ten paths (BUILD-STATE.md, CHANGELOG.md, HANDOFF.md, README.md, START-HERE.md, docs/README.md, docs/company/03-design/handoff.md, docs/company/03-design/saeed-visual-spec.md, docs/handoffs/saeed.md, docs/handoffs/spec-draft.md) were first published in `5787026`. A follow-up commit adds the Stage 3 decisions section and this row to BUILD-STATE.md only. | “record the approval and push everything needed to main so my teammates can pull the latest changes while we wait for Lozan's report.” |
| 2026-12-20 | Stage 3 refined visual reference approved (Liquid Glass Studio preview, a simulated design prototype). Publish it directly to `main` (level C, planning-docs exception): named paths only, no force push | docs/company/03-design/studio.html, the design handoff, visual spec §12, HANDOFF.md, START-HERE.md, README.md, docs/README.md, docs/handoffs/saeed.md, CHANGELOG.md, BUILD-STATE.md. The commit ID is reported in chat. | “I approve the refined Liquid Glass Studio design.” and “push everything needed directly to origin/main now so Tamer and Lozan can pull.” |
| 2026-12-16 to 18 | Public repo created, pushed, made public (level C, done on the user's explicit request) | github.com/saeedkhoury/legal-desk, commit 6b5cef0 | "push it and make it public" |

## Model log
| Stage | Main work done by | Notes |
|---|---|---|
| K | main thread (sonnet) | Read the PDF directly; no subagents needed |

## Risks and blockers
- Which team member owns the GitHub repo and sends the email? (Saeed, before stage 4)
- Hebrew chunking and embedding quality (stage 2 RAG design)
- 3-week window for three people; deadline Tue 5.1.2027
- Level C actions the user must do: create the public repo, push publicly, send the submission email, supply the Claude API key
