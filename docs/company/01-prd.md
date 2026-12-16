# Legal Desk: Product Requirements (PRD)

**Status: DRAFT v0.1 for team review. Not approved.** Date: 2026-12-16. Authoritative source for mandatory requirements: `docs/brief/Legal_Desk_Project_Kinneret.pdf` (the "PDF"). Context: [00-brief.md](00-brief.md). Normative acceptance criteria and PDF mapping: [01-traceability.md](01-traceability.md). Schedule: [01-roadmap.md](01-roadmap.md). Team questions: [01-team-review.md](01-team-review.md).

## 1. Product summary

Legal Desk is a Hebrew, right-to-left assistant for a lawyer who is about to meet a client. The lawyer picks a case and asks a question. The answer is built from two sources that never blur: **what the case documents say** (retrieved by RAG, cited to document, page and clause) and **when the next meeting is** (read live from an MCP tool). Every claim is traceable, and the lawyer can inspect exactly which passages the model received.

We treat it as a real legal-technology product inside the academic limits: two mock cases, one MCP tool, mock data only.

### Product principles

1. **Sources or silence.** No source, no answer. Never from model memory.
2. **Show the evidence.** The lawyer can see and open the exact passages behind every claim.
3. **Two sources never blur.** Documents define the contract; the tool defines the meeting.
4. **Missing is not broken.** "Nothing found" and "the service failed" look and read differently.
5. **Reproducible by anyone.** A grader can run it from a clean clone and re-run every test.
6. **Calm and professional.** Hebrew-first, restrained, simple to use.

## 2. Users

| Persona | Who | Needs |
|:--|:--|:--|
| **Lawyer** (primary, simulated) | An attorney preparing for a client meeting | A fast, trustworthy answer about a contract term and the next meeting, with proof. Distrusts unsourced answers. |
| **Grader** (decisive in practice) | Course staff evaluating the repository | Spec matches implementation, exact citations, a real MCP call, honest handling of missing data, and a project that runs per the README. |
| **Presenter** (team) | One of three teammates in the 5-minute demo | A scripted, resettable, rehearsable flow that cannot fail on stage. |

**Jobs to be done**
- When I prepare for a meeting, I want the contract's notice period and the meeting date in one answer, so that I don't read every document.
- When two documents disagree, I want to know which one governs and why, so that I rely on the right one.
- When the system doesn't know, I want it to say so, so that I never repeat something invented.
- When I doubt an answer, I want to open the exact source passage, so that I can verify it myself.

## 3. Requirement categories and tiers

| Category | Meaning | Source |
|:--|:--|:--|
| **MANDATORY (M)** | Every requirement of the teacher's PDF | PDF, authoritative |
| **DIFFERENTIATOR (D)** | Our additions that raise quality and credibility | Team ambition |
| **STRETCH (S)** | Only after the core is stable | Team |

| Tier | Meaning |
|:--|:--|
| **P0** | Mandatory. Never cut. |
| **P1** | Core differentiators the team prioritised: seven live checks, Evidence Inspector, interactive citations, conflict explanation, plus the three cheap items that protect correctness and grading (missing vs failure, automated acceptance runner, keyless mode). Not cut unless P0 is at risk. |
| **P2** | Polish and extras. Cut first, after all stretch. |
| **S** | Stretch. Cut before anything else. |

**UI quality floor:** professional Hebrew RTL quality is not traded away for stretch features. The floor is D-01 (P1).

## 4. Core user flows

1. **Ask about a case.** Select a case → type a question → see the answer card (document part, meeting part) → open any citation.
2. **Inspect the evidence.** Open the Evidence Inspector → see the exact chunks supplied to the model, with case, document, version, signing status, page and clause.
3. **Understand a conflict.** On A-101, open the version comparison → see the contract (30), signed addendum (45) and unsigned draft (60) with the reason the addendum governs.
4. **Missing and failure.** B-202 returns the 90 days and "no meeting scheduled". With the MCP server stopped, the meeting part reports a technical failure, never "no meeting".
5. **Public guidance.** Switch to the labelled public-guidance mode → ask → see the answer with the public source link and chunk, or "not enough information".
6. **Run without a key.** Evidence-Only mode shows real retrieval, citations, conflict resolution and live MCP data, with a visible mode badge and no generated prose.
7. **Demo.** Presenters follow the rehearsed 5-minute script in [01-team-review.md](01-team-review.md) and reset the demo state afterwards.

## 5. Functional requirements

Full wording, PDF page, acceptance criteria and verification are in [01-traceability.md](01-traceability.md). This section groups them.

### 5.1 Mandatory (P0)

| Area | IDs | Summary |
|:--|:--|:--|
| Stack and boundaries | M-01 to M-03 | Full stack (basic UI + backend), four components, two cases, one MCP tool, nothing out of bounds |
| Answer contract | M-04, M-13, M-14 | Two sourced parts; partial answers say what is missing; no source means no answer |
| Mock data and KB | M-05 to M-09 | Prescribed documents in Markdown with page and clause markers; chunk metadata; case filter before search; conflict by signature and explicit amendment, not by date |
| MCP | M-10 to M-12 | One read tool `get_next_meeting(case_id)`; real client and own server; date read at question time, changed only in mock data |
| Public knowledge | M-15 to M-17 | At least 2 reliable public sources in a separate KB, documented in `sources.md`, with 2 test questions; no live web search |
| Process | M-18 to M-20 | `spec.md` and `plan.md` before implementation, committed separately, spec-driven method |
| Verification | M-21 to M-23 | Seven acceptance tests, three live demo scenarios, no video |
| Submission | M-24 to M-31 | Repository files, test results, safe contents, email format, deadline, evaluation criteria |

### 5.2 Differentiators

| ID | Differentiator | Tier |
|:--|:--|:--|
| D-01 | Premium, professional Hebrew RTL interface (design tokens, accessibility, consistent components) | P1 |
| D-02 | Interactive citations that open the source and highlight the exact passage | P1 |
| D-03 | Evidence Inspector: the actual chunks supplied to the LLM | P1 |
| D-04 | Document conflict and version comparison explaining why one provision overrides another | P1 |
| D-05 | Live MCP status, call timing, retrieval time and source attribution | P2 |
| D-06 | Clear distinction between missing information and technical failures | P1 |
| D-07 | Reproducible automated acceptance testing that writes `test-results.md` | P1 |
| D-08 | Excellent loading, empty and error states | P2 (basics inside D-01) |
| D-09 | A polished, scripted, resettable live demonstration | P2 (the content is mandatory) |
| D-10 | Evidence-Only mode for graders without an API key | P1 |

### 5.3 Stretch (only after the core is stable)

| ID | Item |
|:--|:--|
| S-01 | Two seeded lawyer accounts; each sees only their assigned case |
| S-02 | SQLite persistence for users and history. **Meeting data stays in the mock JSON** so the demo mechanism never changes. |
| S-03 | Case-isolated multi-turn conversations |

## 6. Answer states

A single status vocabulary shared by backend, UI and tests.

| Part | State | Meaning | Shown as |
|:--|:--|:--|:--|
| Document | `FOUND` | A supporting chunk exists | Answer with citations |
| Document | `FOUND_CONFLICT_RESOLVED` | Several versions disagree; one governs by signature and explicit priority | Answer, plus why the others do not apply |
| Document | `NOT_FOUND` | No source in the selected case | "No source found in this case's documents" |
| Meeting | `SCHEDULED` | Tool returned a date with timezone | Date and time, Israel time, source badge |
| Meeting | `NO_MEETING` | Tool returned an explicit no-meeting status | "No meeting scheduled". No date is invented. |
| Meeting | `UNAVAILABLE` | Technical failure (timeout, server down) | Error card with retry. Never worded as "no meeting". |
| Public | `FOUND` / `NOT_ENOUGH_INFO` | Same logic for the public collection | Answer with link and chunk, or "not enough information" |
| Run | `LIVE` / `EVIDENCE_ONLY` | Whether Claude generated the answer | Always-visible mode badge |
| Run | `LLM_UNAVAILABLE` | Claude call failed | Banner, then fall back to Evidence-Only for this question |

If the question does not concern the meeting, no meeting part is shown. Every meeting value on screen comes from a tool call made for the current question. Nothing is cached.

## 7. Mock corpus rules

Authored by us in Hebrew, reviewed by the team **before indexing**. Written so that acceptance test 4 and the isolation tests stay honest.

| Case | Document | Required content |
|:--|:--|:--|
| A-101 | Contract (signed) | Page 2, clause 4: the notice period is 30 days |
| A-101 | Addendum (signed) | Page 1, clause 2: correction to clause 4: notice period is 45 days; in case of conflict this provision prevails |
| A-101 | Old draft (marked draft, not signed) | Page 2, clause 4: the notice period is 60 days |
| B-202 | Separate contract (signed) | Page 1, clause 4: the notice period is 90 days |

The four prescribed passages are used verbatim from the PDF. Wording around them is ours.

**Content rules**
- 6 to 8 concise distractor clauses across the corpus: definitions, confidentiality, communication methods. Planned split: A-101 contract 3, old draft 1, B-202 3.
- **No payment terms of any kind** in either case. Test 4 depends on it.
- **No other notice periods, meeting dates or conflicting amendments**, and no durations in days outside the four prescribed passages.
- No meeting dates or meeting references inside documents. The meeting exists only in the mock meeting data.
- Page and clause markers on every chunk source. Each document carries structured front-matter: case id, document id, document name, type, version, signing status, and for the addendum an explicit `amends` field naming contract clause 4.

**Mock meeting data (JSON, read by the MCP server on every call)**

| Case | Initial state | Demo change |
|:--|:--|:--|
| A-101 | 12.05.2030 10:00, Asia/Jerusalem | 14.05.2030 11:30, applied by an external helper script, then reset |
| B-202 | No planned meeting (explicit status) | none |

The tool returns an ISO 8601 date-time with its offset and the IANA timezone name. Both dates fall in Israel summer time.

## 8. Public-guidance knowledge base

- **Topic:** employment notice periods in Israel (decided).
- **Sources:** at least two reliable public sources, such as official government or public-authority guidance. Verify the pages and proposed questions before finalizing the spec. Ingest them during the build. No URL or content is assumed in this document.
- **Separation:** its own collection and its own labelled UI mode. Public text can never determine what a case document says.
- **Documentation:** `sources.md` lists source name, publisher, link and access date. If republishing a copy is not permitted, the repository holds the link plus instructions to regenerate the collection.
- **Tests:** two test questions: one answerable from the collected sources (AT-6) and one not answerable (AT-7).
- **No live internet search** at question time.

## 9. Non-functional requirements

| Area | Requirement |
|:--|:--|
| Accuracy | Temperature 0 and structured output in live mode. Acceptance tests are run three times in a row. Any flake is reported in `test-results.md`. |
| Isolation | The case filter is applied inside the retrieval query and asserted again immediately before the model call. Automated tests inspect the exact model-bound payload, never only the final answer. |
| Performance | Live answer p95 ≤ 10 s; retrieval ≤ 1 s; MCP call p95 ≤ 500 ms; Evidence-Only answer ≤ 2 s; first screen interactive ≤ 3 s on a laptop. |
| Accessibility | WCAG 2.2 AA: contrast, full keyboard use, visible focus, `lang="he"` and `dir="rtl"`, labelled citations, reduced motion respected. |
| Security | API key only from an environment variable, never committed. A secret scan runs before any public push. Server bound to 127.0.0.1. Inputs validated: case id from an allowlist, question length limited. Document text is treated as data, not instructions. All model output is rendered as escaped text. |
| Privacy | Mock and public data only. In live mode the question and selected chunks go to the Claude API; the README says so. |
| Reliability | If the MCP server fails, the document part still answers and the meeting part shows `UNAVAILABLE`. If Claude fails, the app falls back to Evidence-Only. |
| Portability | Runs on macOS, Linux and Windows from the README. Pinned dependency versions. No Docker required. First-run downloads (embedding model) are documented, with a size and time estimate. |
| Cost | Total Claude spend ≤ $10, with a token cap per answer. |
| Quality | Files under 800 lines, tests first, at least 80% coverage of backend logic, secrets scan and a dual review on every pull request. |

## 10. Clean-clone grader experience

The grader receives only a repository link and the README.

1. Clone, then follow at most **three README steps**: set up, (optionally) export the Claude key, start.
2. **With a key:** full live pipeline. **Without a key:** Evidence-Only mode, clearly badged, still exercising real retrieval, isolation, conflict resolution, citations, Evidence Inspector and live MCP calls. It never pretends a model wrote the answer.
3. One command runs the acceptance tests in live mode and regenerates `test-results.md`. Keyless capabilities are reported separately and never counted toward the 7/7.
4. A reset command restores the initial mock meeting data.
5. The repository contains no keys, secrets or private data.
6. Target: from a fresh clone to the first answer in **10 minutes or less**, measured by a teammate who did not write the setup, on a machine without the development environment.

## 11. Success metrics

| Metric | Target | Measured by |
|:--|:--|:--|
| **North Star: acceptance tests passing in live mode on a clean clone** | **7/7, three consecutive runs** | Acceptance runner output in `test-results.md` |
| Citation validity | 100% of cited chunks are in the model-bound payload and contain the cited passage | Automated check |
| Cross-case leakage | 0 off-case chunks in any model-bound payload, across all eval questions | Automated payload assertion |
| Unsupported answers | 0 facts stated without a source on a negative set of at least 10 unanswerable questions per collection | Automated eval |
| Retrieval quality | At least 90% hit@3 on a labelled set of at least 20 general questions; 100% pick the governing document on the conflict set | Automated eval |
| Setup time from clean clone | ≤ 10 minutes | Stopwatch by a non-author teammate |
| Latency | See section 9 | Runner timings |

Product analytics are N/A (no hosting, no users beyond the team). The metrics above are measured from automated runs, not from telemetry.

## 12. Out of scope

Advanced UI; office management; creating legal documents; a real calendar; real client data; live web search; payments or any business model; hosting or deployment; PDF upload or document editing; email sending from the product; multi-tenant features; a submission video; API keys or secrets in the repository.

## 13. Decisions and assumptions

| # | Decision | Status |
|:--|:--|:--|
| 1 | General Q&A across both cases, notice period as the flagship | Decided by user |
| 2 | Keyless graders get **Evidence-Only mode**, not replayed answers (the replay idea was rejected). Recorded outputs may exist as test artifacts only. | Decided by user |
| 3 | Meeting changes through a helper script that edits the mock JSON, never through the tool | Decided by user |
| 4 | Conflict logic is metadata-driven, with the LLM narrating | Decided by user |
| 5 | Public topic: employment notice periods | Decided by user |
| 6 | Realistic Hebrew corpus with the content rules in section 7 | Decided by user |
| 7 | Provisional capacity 8–10 h per person per week; freeze 28 Dec 2026; target submit 4 Jan 2027 | Provisional, pending team review |
| 8 | Demo: 5 minutes split across three presenters; date announced by staff | Provisional |
| 9 | Root `spec.md` and `plan.md` are the teacher-facing documents, derived from the spec-kit spec and plan and committed first in two separate commits, before any implementation code | **Recommended, needs your OK** |
| 10 | Meeting data stays in JSON even if SQLite is built | Recommended |
| 11 | Retrieval approach (dense versus hybrid for Hebrew) and the Claude model tier are decided in Stage 2 after a design review. Run any coded experiment only after the planning commits | Deferred to Stage 2 |
| 12 | Whether `docs/company/` and `BUILD-STATE.md` ship in the public repository as evidence of the spec-driven process | **Recommend keeping internal notes private. Publish only reviewed, sanitized documentation after approval** |

## 14. Risks

| # | Risk | Mitigation |
|:--|:--|:--|
| R1 | Hebrew retrieval quality | Stage 2 evaluation design and post-commit retrieval experiment; hybrid retrieval if needed; labelled eval set |
| R2 | Near-miss chunks cause an invented answer to an unanswerable question (test 4) | Relevance threshold calibrated on the negative set; structured `NOT_FOUND`; payments absent from the corpus |
| R3 | LLM nondeterminism makes a test flaky | Temperature 0; structured output; three consecutive runs; honest reporting |
| R4 | Capacity shortfall (see roadmap) | Tiered scope with a pre-agreed cut order and a freeze date |
| R5 | Grader environment differences (versions, first-run model download, no network) | Pinned versions; documented sizes; Evidence-Only mode; clean-clone test on a second machine |
| R6 | API key leaked into git | Environment variable only; `.env.example` with names; secret scan before every public push |
| R7 | Public sources change or cannot be republished | Record access date; link plus regeneration instructions |
| R8 | Live demo failure (latency, network) | Rehearsal twice; reset command; Evidence-Only as the fallback; staff-announced date tracked |
| R9 | Scope creep from differentiators | Tiers, freeze date, no new feature after freeze |
| R10 | Legal wording in the mock documents contains an accidental conflict | Team review before indexing; corpus lint script for forbidden terms and durations |

## 15. Open questions for the team

1. Who takes role A (retrieval and backend), B (MCP and tests), C (Hebrew UI, README, public sources)?
2. Confirmed weekly hours per person, and any exams or absences before 5 Jan?
3. Who owns the GitHub repository and who sends the submission email?
4. Which presenter takes which demo segment?
5. Is a second machine (and a second operating system) available for the clean-clone test?
6. Approve decisions 9 and 12 above.

## 16. Stage 1 gate checklist

- [x] Every MVP feature has acceptance criteria (see [01-traceability.md](01-traceability.md))
- [x] North Star and input metrics defined, with how each is measured (section 11)
- [x] Out-of-scope items are written down (section 12)
- [x] The backlog is ordered and each item is small (see `BUILD-STATE.md`)
- [ ] **User approval pending**
