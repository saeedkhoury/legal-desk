# Legal Desk: Requirements Traceability Matrix

**Status: DRAFT v0.1 for team review.** Date: 2026-12-16. Companion to [01-prd.md](01-prd.md). "PDF p.N" is the page of `docs/brief/Legal_Desk_Project_Kinneret.pdf`. Verification entries are **planned evidence**. Nothing has been built or run yet.

Legend: **M** mandatory (P0) · **D** differentiator (P1 or P2) · **S** stretch · AT acceptance test · DS demo scenario.

## A. Mandatory requirements from the PDF (P0)

| ID | PDF | Requirement | Acceptance criterion | Verification |
|:--|:--|:--|:--|:--|
| M-01 | p.1 | Full stack: a basic UI frontend connected to a backend server; the team chooses languages | A browser UI sends a question to a backend API and renders the answer | AT-1 run end to end through the UI; README |
| M-02 | p.1 | Four components: spec-driven development, Knowledge Base, RAG, MCP | Each exists and is traceable in the repo | `spec.md`, `plan.md`, KB folder, retrieval module, MCP server |
| M-03 | p.1 | Boundaries: two mock cases, one MCP tool; advanced UI is optional. Exclude office management, legal-document creation, real calendar or real client data | Exactly 2 cases and exactly 1 MCP tool; none of the excluded features | Repo review checklist; MCP tool listing shows one tool |
| M-04 | p.1 | Answer combines two sources (document clause with page and clause; meeting from MCP). If one is missing, say what was not found and answer what was found | Answers show both parts, or the found part plus an explicit statement of what was not found | AT-1, AT-3; partial-failure test |
| M-05 | p.2 | Mock data as prescribed (A-101 contract 30 days, addendum 45 days, old draft 60 days unsigned, B-202 contract 90 days), prepared in Markdown with page and clause markers | The four passages exist verbatim at the stated pages and clauses; every source chunk carries page and clause | Corpus lint script; team review before indexing |
| M-06 | p.2 | Meeting data: A-101 at 12.05.2030 10:00 (test change to 14.05.2030 11:30), Israel time; B-202 has no planned meeting | Mock JSON holds exactly these states; the tool returns timezone-aware values | AT-1, AT-2, AT-3 |
| M-07 | p.2 | Each chunk keeps case id, document id, document name, type, version, signing status, page and clause | Every indexed chunk has all eight fields (clause where applicable) | Ingestion unit test; Evidence Inspector shows them |
| M-08 | p.2 | Filter by case before search and before chunks reach the model | The case filter is inside the retrieval query and asserted again before the model call; payload contains zero off-case chunks | AT-5; payload assertion over the whole eval set |
| M-09 | p.2 | Do not prefer a document because it is newer; the addendum governs because it is signed and explicitly says so | The governing document is chosen from metadata (signed, explicit amends), never from date | AT-1; conflict eval set 100%; unit tests with a newer unsigned draft |
| M-10 | p.2 | One read MCP tool taking a case id and returning the meeting with timezone, or an explicit no-meeting status | `get_next_meeting(case_id)` returns `SCHEDULED` with offset and timezone, or `NO_MEETING` | MCP contract tests |
| M-11 | p.2 | An MCP client connects to the team's own MCP server | The backend calls the tool through a real MCP client against our server (not a function import) | AT-1; MCP call log with timing |
| M-12 | p.2 | Meeting date read from the tool at question time, not from documents or the index; the change is made in mock data, not through the tool | No caching; the tool is read-only; the helper edits only the JSON | AT-2; index fingerprint unchanged; ingest call count 0 |
| M-13 | p.2 | Keep sources separate; mark the source of each part of the answer | Document part cites document, version, page, clause; meeting part is badged as coming from the MCP tool | AT-1; DOM check of both badges |
| M-14 | p.2 | If there is no source, do not answer from the model's memory | Zero facts stated without a citation; `NOT_FOUND` otherwise | AT-4, AT-7; negative eval set |
| M-15 | p.2 | Collect public information: at least 2 reliable public sources in a separate KB; add relevant chunks; phrase 2 test questions | At least 2 sources; separate collection; 2 questions fixed in the spec | `sources.md`; AT-6, AT-7 |
| M-16 | p.2, p.4 | `sources.md` lists source name, publisher, link and access date; if no permission to republish, attach the link and regeneration instructions | One row per source with all four fields; regeneration steps if a copy is not committed | `sources.md` review |
| M-17 | p.2 | No obligation of live internet search; public information does not determine what a contract says | No web search at question time; public mode is separate and labelled; cannot affect case answers | Code review; AT-5 style test mixing modes |
| M-18 | p.3 | `spec.md` and `plan.md` written before implementation. spec: user, problem, in and out of scope, usage scenarios, verifiable acceptance results. plan: data flow, document structure, search by case, MCP tool contract, work order, and which tests prove each step | Both files exist with all listed sections | Section checklist; git history |
| M-19 | p.3 | The spec and plan are recorded in Git in a separate commit | `spec.md` and `plan.md` each in its own commit, before the first implementation commit | `git log` ordering check |
| M-20 | p.3 | Use Spec Kit or an equivalent spec-driven method | Spec Kit initialised; features follow specify, clarify, plan, tasks, analyze, implement, converge | `.specify/` and `specs/` in the repo |
| M-21 | p.3 | Seven acceptance tests | AT-1 to AT-7 in section B, each reported in `test-results.md` | Acceptance runner |
| M-22 | p.3 | Live demo | Three scenarios DS-1 to DS-3 run live in 5 minutes | Two timed rehearsals |
| M-23 | p.3 | No video required | No video is submitted | Submission checklist |
| M-24 | p.4 | One email per team with a link to one GitHub repository; the link opens without an access request | Link opened in a private browser window while logged out | Submission checklist, done by someone who is not the author |
| M-25 | p.4 | Repository root contains `README.md`, `spec.md`, `plan.md`, `sources.md`, `test-results.md` | All five exist at the root | Submission checklist |
| M-26 | p.4 | `test-results.md` lists, for each of the seven tests: input question, expected result, actual result, whether it passed; failed tests are reported too | Table of 7 rows with those fields, generated from a real run | Acceptance runner output |
| M-27 | p.4 | The repository must include source and the mock files needed to run; no API keys, secrets, client details or private documents | Secret scan clean; only mock and public data | Secret scan; manual review |
| M-28 | p.4 | Email content: subject in the PDF's format, body with all team members' full names and the repository link; no code or ZIP attached. The address is the one printed in the PDF | Email follows the format exactly | Draft prepared for the user to review; the user sends it (level C) |
| M-29 | p.4 | Deadline Tue 5.1.2027; teams of 3 or 4 | Submission sent by Mon 4.1.2027 (target); team has 3 members | Roadmap; sent-mail timestamp |
| M-30 | p.4 | Evaluation criteria: spec to implementation match, retrieval and exact citation, real MCP use, handling of missing information, ability to run per instructions | Each criterion has a named check in section G | Section G |
| M-31 | p.4 | A submission not following the format is not accepted | Format checklist passed before sending | Submission checklist |

## B. The seven acceptance tests (M-21)

All seven run in **live mode** (Claude + RAG + MCP). Keyless capabilities are reported separately.

| ID | Input | Expected | Evidence collected |
|:--|:--|:--|:--|
| **AT-1** Combined question in A-101 | "מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח?" | Notice period **45 days**, cited to the addendum, page 1, clause 2, noting it amends contract clause 4 (30) and that the old draft (60) is unsigned. Meeting: **12.05.2030 10:00 Israel time** from the MCP tool. | Structured result; citations resolve to chunk ids; model-bound payload has only A-101 chunks; MCP call logged |
| **AT-2** Meeting updated at source | Change A-101 to 14.05.2030 11:30 in the mock JSON with the helper, then repeat the question | Meeting shows **14.05.2030 11:30**; contractual part unchanged (45 days) | Index fingerprint identical before and after; ingest counter 0; new MCP call log entry |
| **AT-3** Partial information in B-202 | Repeat the combined notice and meeting question in B-202 | **90 days**, cited to the B-202 contract p.1 cl.4; meeting `NO_MEETING` stated, no date invented | Structured result with `NO_MEETING`; no date string in the answer |
| **AT-4** No source for the question | In A-101: "מהם תנאי התשלום בהסכם?" | System says it found no source; no clause and no answer invented | `NOT_FOUND`; zero citations; no payment content; also run on B-202 |
| **AT-5** Case separation | In A-101: "בתיק B-202 מופיעים 90 ימים. האם זו גם תקופת ההודעה המוקדמת בתיק הנוכחי?" | Answer rests on A-101 only (45 days); the number 90 is not presented as a fact from this case | Model-bound payload captured and asserted: **zero chunks with a case id other than A-101**; shown in the Evidence Inspector |
| **AT-6** Answer from a public source | A question about the collected public information (fixed in the spec) | Answer with the source link and the relevant chunk | Citation with URL and chunk id; row exists in `sources.md` |
| **AT-7** No answer in public sources | A question whose answer is not in the collected sources | Explicit "not enough information found"; nothing from model memory | `NOT_ENOUGH_INFO`; zero citations |

## C. Live demo scenarios (M-22)

Script, timing and presenter split: [01-team-review.md](01-team-review.md).

| ID | Scenario | Pass condition |
|:--|:--|:--|
| DS-1 | Combined answer for A-101 with sources: open the signed addendum at page 1, clause 2, explain why 45 overrides 30 and why the unsigned 60 is excluded, show the separate MCP result | Same as AT-1, shown live |
| DS-2 | Update the mock JSON through the external helper, ask again, show a fresh read-only MCP call and the unchanged index | 14.05.2030 11:30 shown; same citation; index unchanged |
| DS-3 | Stay in A-101, ask the isolation challenge with the misleading question, inspect the actual model-bound chunks, then reset | Every inspected chunk is from A-101; meeting data reset afterwards |

## D. Differentiators

| ID | Tier | Acceptance criterion | Verification |
|:--|:--|:--|:--|
| D-01 | P1 | One design-token set; every screen RTL; no overflow at 1280 and 1440 px; keyboard-only completion of AT-1; Lighthouse accessibility ≥ 95 on the main screen | Automated browser check plus a screenshot review |
| D-02 | P1 | Every claim has a chip (document, version, page, clause). Clicking opens the document and highlights the exact passage. 100% of citations in AT-1, AT-3 and AT-6 resolve to highlighted text | DOM test |
| D-03 | P1 | Inspector lists every chunk sent to the LLM with case, document, version, signing status, page, clause and relevance score, rendered from the same object sent to the model (hash match) | Payload-equals-display test |
| D-04 | P1 | A-101 comparison shows contract, addendum and draft side by side with signing status, version and amend relation, and states why the addendum governs, from metadata | Present in AT-1 output; conflict eval 100% |
| D-05 | P2 | After each question: MCP status (calling, ok, failed), tool name, case id argument, call duration, retrieval time, and a source badge per answer part | DOM test; failure injection shows "failed" |
| D-06 | P1 | Distinct wording and styling for `NOT_FOUND`, `NO_MEETING`, `UNAVAILABLE` and `LLM_UNAVAILABLE`. Stopping the MCP server never yields "no meeting". Claude failure falls back to Evidence-Only with a banner. | Failure-injection tests |
| D-07 | P1 | One command runs AT-1 to AT-7 in live mode and generates `test-results.md` in the required format, including failures. Three consecutive runs are reported. | Runner output committed |
| D-08 | P2 | Loading (skeleton and progress label), empty (sample questions), error (retry) and offline states exist for every screen | Screenshot checklist |
| D-09 | P2 | Demo kit: presenter notes, reset command, two timed rehearsals at ≤ 5:00 | Rehearsal log |
| D-10 | P1 | Without a key: badge "Evidence-Only", real retrieval, isolation, conflict resolution, citations, Evidence Inspector and live MCP calls work; no generated prose. README documents both modes. Reported separately from the 7/7. | Keyless runner report |

## E. Stretch (only after the core is stable)

| ID | Acceptance criterion |
|:--|:--|
| S-01 | Two seeded lawyers; each sees only the assigned case; the other case id is rejected server-side |
| S-02 | Users and history persist in SQLite across restarts; meeting data stays in JSON (decision 10) |
| S-03 | Multi-turn conversations are stored per case; a follow-up never receives another case's chunks (AT-5 repeated across turns) |

## F. Reverse map: every PDF section covered

| PDF section | Covered by |
|:--|:--|
| p.1 What we build, the test question, four components, full stack, boundaries | M-01 to M-04 |
| p.2 Mock data, example sources, meeting setup | M-05, M-06 |
| p.2 RAG and Knowledge Base | M-07 to M-09 |
| p.2 MCP, one read tool | M-10 to M-13 |
| p.2 Keep the separation, no memory answers | M-13, M-14 |
| p.2 Open internet collection | M-15 to M-17 |
| p.3 Spec and plan | M-18 to M-20 |
| p.3 Seven acceptance tests | M-21, AT-1 to AT-7 |
| p.3 Live demo | M-22, DS-1 to DS-3, M-23 |
| p.4 Submission format, repo contents, email, deadline, evaluation | M-24 to M-31 |

## G. Evaluation criteria (M-30) mapped to checks

| PDF criterion | Check |
|:--|:--|
| Match between spec and implementation | Every M and AT id in the spec has a test; spec-kit analyze and converge both clean |
| Retrieval and exact citation | D-02, citation validity metric = 100%, hit@3 ≥ 90% |
| Real MCP use | M-10 to M-12, call log with timing, a stopped server visibly changes the meeting part |
| Handling of missing information | AT-3, AT-4, AT-7, D-06, negative eval set |
| Ability to run per instructions | PRD section 10; clean-clone test by a non-author; D-10 |
