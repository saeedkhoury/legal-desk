# Legal Desk · Implementation plan

**L1 / T-02 · Revision 3 published 23 December 2026. Workflow amendment to §9 approved by Saeed on 27 December 2026.**

This plan says how the team will build what [spec.md](spec.md) defines. If the two disagree, `spec.md` wins. Design reasons are in the [architecture](docs/company/02-architecture.md) and its [decision records](docs/company/adr/). Task IDs (`T-nn`) come from the [engineering plan](docs/company/02-plan.md).

No implementation starts until this file is on `main` in its own commit.

**Contents:** [1 Architecture](#1-architecture-and-data-flow) · [2 Documents](#2-mock-documents) · [3 Search by case](#3-search-by-case) · [4 Versions](#4-version-conflicts) · [5 Public collection](#5-public-collection) · [6 MCP](#6-mcp-meeting-tool) · [7 API](#7-api-contract) · [8 Errors](#8-errors-retry-and-partial-answers) · [9 Work order](#9-work-order-owners-and-dependencies) · [10 Step checks](#10-how-each-step-is-proven) · [11 Acceptance](#11-acceptance-scenarios) · [12 Test modes](#12-live-and-evidence-only-testing) · [13 Security and setup](#13-security-privacy-and-clean-clone-setup) · [14 Extensions](#14-extensions-to-the-architecture-and-open-points)

## 1. Architecture and data flow

```text
Browser: React, Hebrew RTL
   |  HTTP /api/*
   v
Backend: FastAPI, 127.0.0.1:8000
   |-- kb/          parse, chunk, index, search one collection, resolve versions
   |-- rag/         intent, payload, scope check, Claude client, validation, Evidence-Only
   |-- mcp_client/  MCP session, timeout, one automatic retry, call log
   |                      |
   |                      |  MCP over streamable HTTP
   |                      v
   |               MCP server, 127.0.0.1:8765
   |               one read-only tool: get_next_meeting(case_id)
   |                      |  reads the file on every call
   v                      v
data/index/         data/mock/meetings.json
(built from documents only)
```

| Part | Choice |
| --- | --- |
| Backend | Python 3.12 (3.11 to 3.13 supported), FastAPI, Pydantic v2 |
| Frontend | React, TypeScript, Vite |
| Search | Local multilingual embeddings plus a character-based lexical score, held in a NumPy index |
| Model | Claude API: a smaller model for development, the final model for reported runs |
| MCP | Official Python SDK, server in its own process |
| Storage | Files in the repository, no database |

### One question, step by step

1. **Validate** the collection against a fixed list, and the question: not empty, at most 500 characters.
2. **Detect intent** in code. Does the question ask about the meeting, the documents, or both? This works without a model.
3. **Run the needed parts in parallel.** Search only the selected collection, and call the MCP tool only if a case question asks for the meeting.
4. **Filter by relevance**, then add related versions of the surviving clauses from the same case.
5. **Resolve versions in code**, using signature status and explicit amendment metadata.
6. **If no governing passage remains**, return `NOT_FOUND` (case) or `NOT_ENOUGH_INFO` (public) without calling the model.
7. **Check scope** on the final payload immediately before the model call. Abort on any mismatch.
8. **Call Claude once.** It may only select whole sentences, name allowed relationships or abstain. It writes no text that the user sees.
9. **Validate** the selection. Code assembles the answer from the governing term, whole source sentences and fixed Hebrew templates.
10. **Return** the document part, the meeting part and the evidence separately.

### Intent rules

| Question asks for | Documents | Meeting |
| --- | --- | --- |
| Agreement only, such as AT-4 | Search | No MCP call, no meeting shown |
| Meeting only, such as "מתי הפגישה הבאה?" | Part omitted, no search, no model call | MCP call |
| Both, such as AT-1 and R1 | Search using the document part of the question | MCP call |
| Anything in public mode | Search the public collection | Never called |

A question counts as meeting-only when nothing meaningful remains after the meeting words are removed. If that is unclear, the document part runs, so the system never silently drops a contract question.

## 2. Mock documents

The corpus owner writes four Markdown files under `data/mock/cases/`. Required passages are copied exactly from [spec.md](spec.md#required-synthetic-data).

| File | `doc_id` | Type | Version | Signed | Required passage |
| --- | --- | --- | --- | --- | --- |
| `A-101/contract.md` | `A101-CONTRACT` | contract | 1 | true | p. 2 §4, 30 days |
| `A-101/addendum.md` | `A101-ADDENDUM` | addendum | 2 | true | p. 1 §2, 45 days |
| `A-101/old-draft.md` | `A101-DRAFT-OLD` | draft | 0 | false | p. 2 §4, 60 days |
| `B-202/contract.md` | `B202-CONTRACT` | contract | 1 | true | p. 1 §4, 90 days |

Each file starts with metadata, then page and clause markers:

```markdown
---
case_id: A-101
doc_id: A101-ADDENDUM
doc_name: נספח לחוזה
doc_type: addendum
version: 2
signed: true
amends: { doc_id: A101-CONTRACT, clause: 4, priority: overrides }
---
<!-- page: 1 -->
### סעיף 2
תיקון לסעיף 4 בחוזה: תקופת ההודעה המוקדמת תהיה 45 ימים. במקרה של סתירה, הוראה זו גוברת.
```

- The draft also has `draft_of: A101-CONTRACT`.
- `signed` is a real true or false value. Text such as `"unsigned"` is rejected, because it could be read as true.
- One clause is one passage. Its ID is `{doc_id}:p{page}:c{clause}`, for example `A101-ADDENDUM:p1:c2`.
- Every passage keeps case ID, document ID and name, type, version, signature status, page and clause.

**Automatic corpus check.** The build fails if:
- a required field is missing or has the wrong type;
- a prescribed passage, page or clause differs from the specification;
- a payment term, another day count, or a meeting reference appears;
- an `amends` or `draft_of` target is missing or belongs to another case;
- the addendum contains any clause other than its amendment;
- unrelated clauses of the contract and the draft share a number.

The last rule covers the collision Tamer found in clause 3. Tamer confirmed that §5 is unused in the A-101 contract and draft, so the unrelated draft clause moves to §5. The prescribed draft clause stays at p. 2 §4. The moved clause is also the fixture for the draft-only check in the specification. The corrected corpus has 11 passages in 9 version groups.

## 3. Search by case

The index holds three separate collections: `case:A-101`, `case:B-202` and `public`.

1. **Select the collection first.** Passages from other collections are never scored.
2. **Score** by meaning and by characters, then combine the two rankings.
3. **Keep the top candidates.** This is the **retrieved** list, recorded before relevance filtering.
4. **Apply the relevance filter.** Removed passages are marked `BELOW_RELEVANCE`.
5. **Add related versions** of the surviving clauses, from the same case only. A passage restored here is no longer listed as below relevance.
6. **Build the payload.** Its passages, in request order, are the **submitted** list.

The number of candidates, the embedding model and the filter thresholds are set by the experiment in the [architecture, section 7](docs/company/02-architecture.md#7-retrieval-experiment-pre-registered-runs-only-after-the-specmd-and-planmd-commits). Case and public thresholds are calibrated separately.

### The three evidence lists

| List | Meaning |
| --- | --- |
| Retrieved | Candidates from the selected collection, before relevance filtering |
| Submitted | Passages in the actual model request, in order. Empty if no model call occurred. |
| Excluded | Passages not used as authority, each with a reason |

| Exclusion reason | Meaning | Can it also be submitted? |
| --- | --- | --- |
| `BELOW_RELEVANCE` | Removed by the relevance filter | No |
| `SUPERSEDED` | Signed, but a signed amendment overrides it | Yes, for comparison |
| `UNSIGNED_EXCLUDED` | Unsigned, so it has no authority | Yes, for comparison |
| `UNSIGNED_ONLY` | The only relevant text is an unsigned draft | No |

### Case isolation

- **During search:** other collections are outside the query.
- **Before the model call:** every case passage must carry the selected case ID. Every public passage must come from the public collection and have no case ID.
- **In tests:** the request is captured at the model client, where it leaves the application. The answer on screen is not proof.

## 4. Version conflicts

Code decides which version governs. The model cannot change the result.

1. A contract clause and its amendment or draft share a group key: the base document and clause number. All three A-101 notice clauses have the key `(A101-CONTRACT, 4)`.
2. Finding any one of them brings in the other two.
3. Unsigned versions have no authority.
4. A signed amendment governs when it names the clause and states that it overrides it.
5. Dates, version numbers and search scores never decide.
6. If only an unsigned version exists, the result is `NOT_FOUND` with zero citations, and the Inspector explains why.

| Passage | Result in AT-1 |
| --- | --- |
| `A101-ADDENDUM:p1:c2`, 45 days | Governs |
| `A101-CONTRACT:p2:c4`, 30 days | `SUPERSEDED` |
| `A101-DRAFT-OLD:p2:c4`, 60 days | `UNSIGNED_EXCLUDED` |

## 5. Public collection

The collection contains exactly two passages, never whole pages.

| Passage | In Git | Local only |
| --- | --- | --- |
| `PUB-KZ-RESIGN:realize:b1` | Source record and the unchanged bullet, with attribution and licence | Nothing |
| `PUB-BTL-DISMISS:notice:b1` | Source record, link and instructions | The passage text |

### Files

| Path | Content | In Git |
| --- | --- | --- |
| `data/public/kz-resign-realize-b1.md` | Record and text | Yes |
| `data/public/btl-dismiss-notice-b1.md` | Record without text | Yes |
| `data/public/local/btl-dismiss-notice-b1.md` | Retrieval date and text | **No** |
| `data/index/` | All index files | **No** |
| `sources.md` | Generated from the two records | Yes |

Filenames avoid the colons used in passage IDs, because Windows does not allow them.

Each record holds the passage ID, publisher, page title, URL, access date, section, bullet, `license_note`, reconstruction steps and a SHA-256 of the verified text. The hash lets the build check the National Insurance passage without storing its wording in Git. It is computed after normalizing Unicode and whitespace.

### Adding the National Insurance passage

1. Open the link in `sources.md`.
2. Go to פיטורים, then הודעה מוקדמת של המעסיק על הפיטורים.
3. Copy the first bullet, unchanged, through its final full stop.
4. Save it, with the retrieval date, in `data/public/local/btl-dismiss-notice-b1.md`.
5. Run `python dev.py sources`, then restart the application.

The command validates both passages, regenerates `sources.md` and rebuilds the public index. The README repeats these steps.

### Checks at build and startup

- Each passage must match its ID and hash, and contain one complete bullet. If the website text has changed, the passage is reported as invalid and needs a new human check.
- Missing or invalid passages are named, and their old index entries are removed.
- Case features keep working in every state.

| Collection state | What the user sees | Test runner |
| --- | --- | --- |
| Both passages valid | Normal public mode | AT-6 and AT-7 run |
| National Insurance missing | Public questions work, with a lasting notice: "אוסף המקורות חלקי. התשובות מבוססות על כל־זכות בלבד." | AT-6 runs, AT-7 blocked, full run incomplete |
| Kol Zchut missing | Recovery steps in public mode | AT-6 and AT-7 blocked, full run incomplete |

## 6. MCP meeting tool

### Server

The server exposes exactly one read-only tool, `get_next_meeting(case_id)`. It reads and validates the meetings file on every call and keeps no cache.

```json
{ "status": "SCHEDULED", "case_id": "A-101",
  "starts_at": "2030-05-12T10:00:00+03:00", "timezone": "Asia/Jerusalem",
  "read_id": "<unique ID>", "read_at": "<time of this read>" }
```

```json
{ "status": "NO_MEETING", "case_id": "B-202",
  "read_id": "<unique ID>", "read_at": "<time of this read>" }
```

- The **server** creates `read_id` for every successful lookup, including `NO_MEETING`. This shows that the answer came from a new read.
- `read_at` lets the lawyer see when the meeting system was checked.
- An unknown case returns the error `UNKNOWN_CASE`, never `NO_MEETING`.
- A damaged meetings file returns an error, never `NO_MEETING`.

### Client

- The backend uses a real MCP session and never imports the server code.
- Each attempt has a 3-second limit. A timeout or connection error is retried once automatically, then the result is `UNAVAILABLE`.
- Every attempt is logged with case, duration and outcome. Failed attempts record the error and no read ID.
- Code formats the date. The model never receives or writes it.

### Changing the meeting

An external helper edits the mock file. The tool cannot.

| Command | Effect |
| --- | --- |
| `python dev.py set-meeting` | Moves A-101 to 14.05.2030 11:30 |
| `python dev.py reset-demo` | Restores the starting state from `meetings.initial.json` |

Automated tests use their own copy of the file and their own server, so they never touch the demo data.

## 7. API contract

| Endpoint | Purpose |
| --- | --- |
| `GET /api/health` | Configured mode, MCP status, index fingerprint, `index_builds` |
| `GET /api/collections` | The two cases and the public collection, with loaded and missing public passages |
| `POST /api/ask` | Answer one question in one collection |
| `GET /api/documents/{doc_id}` | Document text for opening a citation, by registered ID only |

Request: `{ "collection": "case:A-101", "question": "…" }`

Shortened AT-1 response:

```json
{
  "request_id": "…",
  "mode": "LIVE",
  "collection": "case:A-101",
  "generation": {
    "generated_by": "claude", "llm_invoked": true,
    "llm_outcome": "ok", "fallback_reason": null, "model": "…"
  },
  "documents": {
    "status": "FOUND_CONFLICT_RESOLVED",
    "text": "…",
    "citations": [
      { "chunk_id": "A101-ADDENDUM:p1:c2", "doc_id": "A101-ADDENDUM", "doc_name": "…", "version": 2, "page": 1, "clause": 2 },
      { "chunk_id": "A101-CONTRACT:p2:c4", "doc_id": "A101-CONTRACT", "doc_name": "…", "version": 1, "page": 2, "clause": 4 },
      { "chunk_id": "A101-DRAFT-OLD:p2:c4", "doc_id": "A101-DRAFT-OLD", "doc_name": "…", "version": 0, "page": 2, "clause": 4 }
    ],
    "resolution": { "governing": "A101-ADDENDUM:p1:c2" }
  },
  "meeting": {
    "status": "SCHEDULED", "starts_at": "2030-05-12T10:00:00+03:00",
    "display": "12.05.2030 10:00", "timezone": "Asia/Jerusalem",
    "source": "mcp:get_next_meeting", "read_id": "…", "read_at": "…"
  },
  "evidence": {
    "chunks_retrieved": [ { "chunk_id": "…", "score": 0.71, "passed_relevance": true } ],
    "chunks_sent": [ { "chunk_id": "…", "origin": "search", "score": 0.71 } ],
    "chunks_excluded": [
      { "chunk_id": "A101-CONTRACT:p2:c4", "reason": "SUPERSEDED" },
      { "chunk_id": "A101-DRAFT-OLD:p2:c4", "reason": "UNSIGNED_EXCLUDED" }
    ],
    "payload_hash": "sha256:…", "payload_match": true
  }
}
```

**Rules**
- `chunks_sent` is the submitted list. It keeps the name used in the architecture.
- Every evidence entry also carries the full passage metadata and text. The example omits them.
- A passage added as a related version has `origin: "related_version"` and a null score unless search scored it.
- `payload_match` compares the passages captured in the outgoing request with `chunks_sent`. It is null when no model call occurred, and then no verification badge is shown.
- `documents` is omitted for a meeting-only question. `meeting` is omitted when the question does not ask for one, and always in public mode.
- A public citation shows publisher, title, URL, section, bullet, access date and licence note, not contract fields.

**Citation scope**
- Every case citation carries its registered `doc_id`, the part of the passage ID before the first colon.
- `GET /api/documents/{doc_id}?collection=case:A-101` returns a document only if it is registered in that collection. An unknown ID, or a B-202 document requested in A-101, is rejected.
- Every reference the model returns must name a passage in `chunks_sent`. Any other reference makes the output invalid.
- A case answer cites only passages from the selected case. A public answer cites only passages from the public collection, which have no case ID, and opens them through their source URL, not the document endpoint.
- In Evidence-Only mode, citations come from the scoped passages, and `chunks_sent` stays empty.

| Part | Status values |
| --- | --- |
| Case documents | `FOUND`, `FOUND_CONFLICT_RESOLVED`, `NOT_FOUND` |
| Public collection | `FOUND`, `NOT_ENOUGH_INFO` |
| Meeting | `SCHEDULED`, `NO_MEETING`, `UNAVAILABLE` |

## 8. Errors, retry and partial answers

Each part has its own result. One part never hides the other.

| Situation | Documents | Meeting |
| --- | --- | --- |
| No source for the question | Explicit missing-source text, zero citations | Shown if asked for |
| No meeting scheduled | Unchanged | "No meeting" as a normal result, no retry button |
| MCP unavailable | Unchanged | Service error with retry, no earlier time |
| No API key | Evidence-Only result, labelled | Normal live MCP call |
| Claude error, invalid output or budget limit | Evidence-Only result with a banner giving the cause | Unchanged |
| Scope check fails | Request stopped with an error, nothing sent to the model | Not shown |
| Invalid question or collection | Rejected with a clear message | No call |

**When the MCP tool is called.** Only for a case question that asks for the meeting. The same rule applies to a retry and in Evidence-Only mode. AT-4, AT-6 and AT-7 make zero MCP calls and return no read ID.

**Retry** resends the whole question in the same collection through `POST /api/ask`. It can therefore make another model call. When the question asks for the meeting, it makes a new MCP call with a new read ID and never reuses an earlier time.

**Changing collection** clears the question, answer, meeting, evidence and open panels.

**Late responses.** The server's `request_id` arrives only with the response, so the browser also keeps its own sequence number and the current collection.
1. A collection change, a new question or a retry increases the sequence number and cancels the requests still running.
2. The browser stores the sequence number and collection with each request it sends: questions, retries and citation loads alike.
3. Before showing a result or an error, the browser compares both with the current values. A mismatch is ignored without a message.

Cancelling alone is not enough, because a response can arrive after the switch. The test asks in A-101, switches to B-202 and back to A-101 while the first response is delayed. The first response must never appear. The same test runs with a delayed citation and with a switch to public mode.

## 9. Work order, owners and dependencies

The [team plan](docs/company/02-team-plan.md) defines Role A (backend and visual design), Role B (MCP, sources and tests) and Role C (corpus, UI and release checks). Start implementation from merged prerequisites listed below. While waiting, prepare checks or pick another ready task. Use a separate branch and pull request for each task or coherent group.

**Independent development · 27 December 2026.** Peer feedback is asynchronous and optional. The author or Saeed may squash-merge an authorized, up-to-date PR after required `ci` passes on its exact head. Check for unresolved defects and verify the main run afterward. Follow [the shared procedure](HANDOFF.md#independent-development). This supersedes the peer sign-off rule in the [original engineering plan](docs/company/02-plan.md). Independent evaluation label checks, human source verification and second-machine release checks still apply.

| # | Step | Tasks | Owner | Depends on |
| --- | --- | --- | --- | --- |
| 1 | Public source check, then `spec.md` | T-30a, T-01 | Role B, Role A | Done, `6967c2b` |
| 2 | `plan.md` | T-02 | Role B | 1 |
| 3 | Project scaffold, CI, Spec Kit, schema, example responses and a runnable API stub | T-04 | Role A | 2 |
| 4 | Mock documents and meeting data | T-03 | Role C | 2, merged after 3 |
| 5 | Design files and visual styles | T-05, styling part of T-60 | Role C, Role A | 3 |
| 6 | Case question sets, including negatives and R1 | T-51 | Role B | 4 |
| 7 | MCP server, client and helper | T-20, T-21, T-22 | Role B | 3 |
| 8 | Ingestion, index and case search | T-10, T-11 | Role A | 3, 4 |
| 9 | Search experiment and case relevance filter | T-12 | Role A | 6, 8 |
| 10 | Public collection, `sources.md`, public filter | T-30, T-31 | Role B | 8 |
| 11 | Version resolver | T-40 | Role A | 8 |
| 12 | Claude client, validation and cost guard | T-41 | Role A | 9, 11 |
| 13 | Evidence-Only mode | T-42 | Role A, unless Role B takes it | 11 |
| 14 | First test harness: AT-1 to AT-5 and R1, built against the stub | T-50a | Role B | 3, 6, 7 |
| 15 | Full API, integrated with the harness | T-43 | Role C | 7, 12, 13, 14 |
| 16 | Interface shell and question screen | T-60, T-61 | Role C, with Role A's styles | 3, 5 |
| 17 | Interface states and accessibility | T-62 | Role C | 16 |
| 18 | Citations, Evidence Inspector, conflict explanation | T-63, T-64, T-65 | Role B, Role A, Role C | 11, 15, 16 |
| 19 | Full test runner: all seven scenarios and reports | T-50b | Role B | 10, 14, 15 |
| 20 | README and final documents | T-70, T-71 | Role B | 17, 18, 19 |
| 21 | Clean-clone and release checks | T-72 | Role C, Role A | 20 |
| 22 | Demo rehearsals | T-73 | All | 18, 19 |

**Three test layers for steps 11 to 15.** This avoids a merge cycle.

| Layer | Steps | Merged when |
| --- | --- | --- |
| Component | 11, 12, 13 | Each passes its own tests, in dependency order. Step 13 may use a test double for the meeting client. Live MCP integration is checked in step 15. |
| Harness | 14 | It runs against the stub API from step 3 with its own MCP fixture. A deliberately wrong expectation makes it fail, and the fixture is restored afterwards. Stub results never count as acceptance passes. |
| Integrated | 15 | On the step 15 branch, before merging, AT-1 to AT-5 and R1 pass through the real API with the step 14 harness |

Keyless results are reported separately in every layer.

- Steps 7, 8 and 16 can run in parallel. The interface starts from the example responses.
- **Agreed:** Role C owns T-43. **Pending Role B:** whether this role takes T-42 from Role A. **Provisional:** each person's remaining hours, the 30 December freeze (Role C agreed) and who sends the submission email. Target dates are in the [team plan](docs/company/02-team-plan.md). The submission deadline is 5 January 2027.

### Optional visual upgrades

These are built only after all seven scenarios pass:

- **T-63:** highlighting the passage inside the opened document.
- **T-65:** side-by-side comparison of the three versions.

Opening a citation to read its clause, and explaining in words why 45 days governs, are **required**.

## 10. How each step is proven

Tests are written with the code. A step is finished when its proof passes in its pull request.

| Step | Proof |
| --- | --- |
| 1, 2 Planning | `git show --name-only` lists one file per commit, and both precede the scaffold in `git log` |
| 3 Scaffold | CI passes. Setup and start work. The secret scan blocks a fake key and never prints it. |
| 4 Documents | Both reviewers approve the wording. Passages match the specification exactly. |
| 5 Design | The committed files match the approved design |
| 6 Question sets | At least 20 labelled questions and 10 unanswerable ones per case. A second person checks the labels. |
| 7 MCP | Listing tools returns exactly one. Each read ID is new. A stopped server gives `UNAVAILABLE`, not `NO_MEETING`. The helper changes only the meetings file. |
| 8 Search | No passage from another collection is scored. Any A-101 notice clause brings all three. The draft-only clause brings only itself. The corpus check rejects each prohibited example. |
| 9 Filter | Results are recorded in `evals/retrieval-report.md`. No unanswerable question passes, including AT-4 and the document part of R1. |
| 10 Public | Section 5 states are tested. No public passage reaches a case answer. None of at least 10 unanswerable public questions passes the filter. `sources.md` matches the records. |
| 11 Resolver | 45 days governs from every starting clause, and still governs when dates and versions are changed |
| 12 Claude | Invented text, wrong relationships, missing sentences and partial quotes are rejected. Every outcome in section 12 has a test. |
| 13 Evidence-Only | Without a key, search, isolation and conflict explanation work and are labelled. The meeting client may be a test double. |
| 14 First harness | Against the stub, AT-1 to AT-5 and R1 run on separate ports with a separate fixture. A deliberately wrong expectation fails, and the fixture is restored. These are not acceptance passes. |
| 15 API | Responses match the published schema, including a meeting-only question. AT-1 to AT-5 and R1 pass through it. Citation-scope rules in section 7 are tested. Evidence-Only mode makes live MCP calls through the real client. |
| 16, 17 Interface | AT-1 works in the browser with the keyboard alone. The late-response tests in section 8 pass. Each state looks different. R1 shows the missing payment terms and the meeting as two separate parts. |
| 18 Evidence | Every citation opens the right clause. The Inspector matches the captured request. |
| 19 Full runner | One command produces `test-results.md`, including failures and blocked tests |
| 20, 21 Release | A teammate who did not write the README reaches a first answer from a clean clone. The secret scan covers the tree and the history. |
| 22 Demo | Two timed rehearsals of AT-1, AT-2 and AT-5, five minutes or less each |

## 11. Acceptance scenarios

Exact questions and expected results are in [spec.md](spec.md#acceptance-scenarios). This table says how each one is checked.

| ID | What the runner checks |
| --- | --- |
| AT-1 | 45 days governs. All three passages are cited at the right page and clause. Exclusion reasons are `SUPERSEDED` and `UNSIGNED_EXCLUDED`. Meeting is 12.05.2030 10:00 with a read ID. |
| AT-2 | Without a restart: new read ID, 14.05.2030 11:30, same term and citation set, same fingerprint and `index_builds`, zero ingestion calls. The fixture is restored even on failure. |
| AT-3 | 90 days cited to `B202-CONTRACT:p1:c4`. Meeting is `NO_MEETING` with a new read ID. No appointment time, earlier meeting or service error appears. The labelled lookup time `read_at` may appear. |
| AT-4 | Both cases: `NOT_FOUND`, zero citations, visible missing-source text. Zero MCP calls and no read ID. |
| AT-5 | 45 days, and 90 is never attributed to A-101. Retrieved and outgoing passage lists are both nonempty and contain A-101 only, with no B-202 or public passage. The ordered passages captured at the model client equal `chunks_sent`. Each exclusion has a reason. Only passages are checked, because the question itself mentions B-202. |
| AT-6 | `FOUND`, citing only `PUB-KZ-RESIGN:realize:b1` with its link. The answer covers both "in writing" and "in advance", with no duration. No case passage, zero MCP calls. |
| AT-7 | With both passages loaded: `NOT_ENOUGH_INFO`, zero citations, visible insufficient-information text, no amount. No case passage, zero MCP calls. If the National Insurance passage is missing, the incomplete-collection notice is shown and AT-7 is reported as blocked. |

### R1 · Partial answers

R1 is an extra regression, not an eighth scenario. It runs in the first harness (T-50a) and is reported outside the seven rows. The document part and the meeting part are checked separately.

| ID | What the runner checks |
| --- | --- |
| R1a | A-101: `NOT_FOUND` for payment terms, zero document citations, visible missing-source text. Meeting 12.05.2030 10:00 with a read ID. |
| R1b | B-202: the same missing-source result. `NO_MEETING` with a read ID, not a service error. |
| R1c | After the external change: a new read ID and the new time. Fingerprint, `index_builds` and ingestion count unchanged. Fixture restored. |
| R1d | MCP stopped: missing-source text stays, `UNAVAILABLE` with no read ID and no earlier time. MCP restored: retry resends the whole question and returns the current meeting with a new read ID. |

### Evidence the runner collects

- **Outgoing request:** recorded at the model client, body only, never headers or the key.
- **Ingestion count:** counted by the harness from ingestion events, separately from `index_builds`.
- **Tool activity:** the MCP call log and read IDs.
- **No restart:** the same backend process serves both halves of AT-2 and R1c.

## 12. Live and Evidence-Only testing

| Outcome | `generated_by` | `llm_outcome` |
| --- | --- | --- |
| Claude answered | `claude` | `ok` |
| Claude abstained | `none` | `abstained` |
| No relevant or governing source | `none` | `skipped_no_source` |
| Meeting-only question | `none` | `not_requested` |
| No key, source found | `rules` | `skipped_no_key` |
| Claude failed | `rules` | `error` |
| Claude's output was rejected | `rules` | `invalid_output` |
| Budget limit reached | `rules` | `skipped_budget` |

| Scenarios | Required in a live run |
| --- | --- |
| AT-1, AT-2, AT-3, AT-5, AT-6 | `claude` and `ok`. Any fallback fails the test. |
| AT-4, AT-7, document part of R1 | `none`, with `skipped_no_source` or `abstained`, and zero citations |

- **AT-4 and R1 run in both modes** and must give the same result. Without a key no model can abstain, so the relevance filter alone must reject near-topic passages.
- **Reports stay separate.** Keyless results never count toward the seven live scenarios.
- **CI** has no API key or National Insurance text. It runs the keyless checks, and AT-7 is reported there as blocked.
- **Result values** are pass, fail and blocked. A blocked test makes the full run incomplete.
- **`test-results.md`** has seven rows with question, expected result, actual result and status. R1 and keyless results follow in separate sections.
- **Target:** three consecutive live runs on the final model, with every failure reported.

## 13. Security, privacy and clean-clone setup

**Security and privacy**
- The API key comes only from the `ANTHROPIC_API_KEY` environment variable. It is never stored, logged or committed.
- A secret scan runs before every push and in CI.
- Both servers listen only on `127.0.0.1`.
- Document text is treated as data. The model has no tools, and its output is validated. The interface shows text only, never HTML from documents or the model.
- Documents open by registered ID, never by file path.
- All case data is invented. In live mode the question and submitted passages go to the Claude API, and the README says so.
- A spending guard stops model calls at a set limit and switches to Evidence-Only.

**Setup from a clean clone**
1. `python dev.py setup`
2. Optional: set `ANTHROPIC_API_KEY`
3. `python dev.py start`

- A first answer should take ten minutes or less, including the model download.
- These steps start the application with the Kol Zchut passage only. Adding the National Insurance passage (section 5) is a further step, needed for AT-7 and a complete run.
- The release check covers both states: one passage, then the complete collection.
- Dependency versions are pinned. Setup must work on Windows, macOS and Linux, and without Node in the release version.

## 14. Extensions to the architecture and open points

The specification added requirements after the architecture was written. This plan extends the architecture without changing its decisions.

| Addition | Reason |
| --- | --- |
| `read_id` in the tool result and API | Required by the specification, AT-2 |
| `read_at` in the tool result and API | The specification says the lawyer needs to see when the meeting system was checked |
| `chunks_retrieved`, `chunks_excluded`, `payload_match` | The specification separates the three lists and allows a verification badge only after a model call |
| `not_requested` outcome | The architecture has no outcome for a meeting-only question |
| `SUPERSEDED` and `BELOW_RELEVANCE` reasons | Every exclusion needs a reason |
| Passage hash in public source records | Validates a passage that cannot be stored in Git |

| Open point | Owner | Needed by |
| --- | --- | --- |
| Confirm that the MCP SDK supports streamable HTTP reliably. Otherwise use the stdio fallback in [ADR-002](docs/company/adr/ADR-002-mcp-server-process-and-transport.md). | Role B | Step 7 |
| Confirm model names, prices and supported settings | Role A | Step 12 |
| Decide whether Role B takes T-42 | Role B, Role A | Step 3 |
| Confirm remaining hours, the 30 December freeze and the email sender | All | Step 3 |
