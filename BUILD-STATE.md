# Legal Desk

- Project type(s): Web (Hebrew RTL React/Vite UI) + System (Python backend, RAG, MCP server)
- Track: Product (stages 0 and 8 skipped; 7 compressed to a submission checklist; 9 dropped)
- Stage: 1 Product (Kickoff gate approved)
- Next step: Waiting for the user's review and approval of the Stage 1 drafts (`docs/company/01-prd.md`, `01-traceability.md`, `01-roadmap.md`; team page `01-team-review.md`). Do NOT start Stage 2, code, commits or sharing before approval.
- Last updated: 2026-12-16
- Model policy: auto routing (haiku / sonnet / opus) · Fable: off
- Main-session model: sonnet (opus for stage 2)
- Spec mode: spec-kit (set up in stage 4)
- Dual review: every PR (Claude + Codex, `references/cross-review.md`). Confirm Codex is available in stage 2.
- Readiness: UNREVIEWED

## Gates
| # | Department | Status | Date | Artifact |
|---|---|---|---|---|
| K | Kickoff | approved | 2026-12-16 | docs/company/00-brief.md |
| 0 | Founder Office | skipped (college project, no market) | | |
| 1 | Product | drafted, awaiting user approval | 2026-12-16 | docs/company/01-prd.md, 01-traceability.md, 01-roadmap.md |
| 2 | Engineering Leadership | pending | | docs/company/02-architecture.md, 02-plan.md |
| 3 | Design | pending (light) | | docs/company/03-design/ |
| 4 | Platform / DevOps | pending | | docs/company/04-platform.md |
| 5 | Engineering | pending | | backlog below |
| 6 | QA & Security | pending | | docs/company/06-launch-readiness.md |
| 7 | Release | pending (compressed: submission checklist) | | docs/company/07-releases/ |
| 8 | Go-to-Market | skipped (not commercial) | | |
| 9 | Operate & Grow | dropped (nothing runs after submission) | | |

## Decisions
- 2026-12-16: Team is 3 (Saeed Khoury, Lozan Amer, Tamer Ibrahem), which satisfies the brief's 3 to 4 rule.
- 2026-12-16: Python (FastAPI) + React/Vite; Claude API for answers, local multilingual embeddings; Hebrew docs and UI (RTL).
- 2026-12-16: Runs locally only on a desktop browser; no hosting.
- 2026-12-16: Login (2 seeded lawyers), SQLite and multi-turn chat are stretch, built only after 7/7 acceptance tests are green. Stretch features are cut first if time is tight; professional UI quality is not sacrificed (priority corrected 2026-12-16).
- 2026-12-16: Academic ambition is 100/100 (not a success criterion). Business model none and no payments confirmed. Stage 1 uses three requirement categories: MANDATORY / PRODUCT DIFFERENTIATORS / STRETCH. User must approve Stage 1 deliverables before Stage 2.
- 2026-12-16: Success target is 7/7 acceptance tests plus an on-time submission by Tue 5.1.2027.

## Backlog
Ordered by the roadmap (`docs/company/01-roadmap.md`). Freeze: Mon 2026-12-28. Target submit: Mon 2027-01-04. Deadline: Tue 2027-01-05.
### Now
- [ ] Stage 1 approval by the user (acceptance: gate checklist in 01-prd.md section 16)
- [ ] Stage 2: architecture, retrieval spike for Hebrew, MCP contract, plan; M1 = AT-1 to AT-5 by script
- [ ] Stage 3 (light): design tokens and 3 screens (RTL)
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

## Model log
| Stage | Main work done by | Notes |
|---|---|---|
| K | main thread (sonnet) | Read the PDF directly; no subagents needed |

## Risks and blockers
- Which team member owns the GitHub repo and sends the email? (Saeed, before stage 4)
- Hebrew chunking and embedding quality (stage 2 RAG design)
- 3-week window for three people; deadline Tue 5.1.2027
- Level C actions the user must do: create the public repo, push publicly, send the submission email, supply the Claude API key
