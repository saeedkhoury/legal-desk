# Legal Desk: Architecture

**Status: DRAFT v0.1 for the Stage 2 gate. Not approved.** Date: 2026-12-18. Mode: compact (small Product project). Inputs: [00-brief.md](00-brief.md), [01-prd.md](01-prd.md), [01-traceability.md](01-traceability.md), [01-roadmap.md](01-roadmap.md). Decisions: [adr/](adr/). Plan: [02-plan.md](02-plan.md). Team split: [02-team-plan.md](02-team-plan.md).

Shapes (from the pro-build playbooks): **System** = API service (FastAPI) plus a separate MCP server; **Web** = internal tool, a Vite single-page app. Both take the boring default, adjusted for a local-only, no-database, Hebrew-first project.

## 1. Principles that drive every choice

1. **Evidence before language.** Code finds, filters, resolves and formats. Claude only narrates what the code hands it.
2. **Two sources never blur.** The document part comes from the retrieval pipeline. The meeting part comes only from an MCP call made for this question.
3. **The model-bound payload is one object.** The same object is sent to Claude, hashed, asserted, logged and shown in the Evidence Inspector.
4. **Fail closed, label the mode.** No source means `NOT_FOUND`. A failure never looks like an absence. Without a key or on a Claude failure, the product runs in labelled Evidence-Only mode.
5. **Reproducible from a clean clone.** Pinned versions, one launcher, no hosted services, no secrets in the repo.

## 2. Stack (with reasons)

| Layer | Choice | Why | ADR |
|:--|:--|:--|:--|
| Backend | Python 3.12 (supported 3.11 to 3.13), FastAPI, Pydantic v2, uvicorn | Best RAG and MCP ecosystem; Pydantic gives the contract and validation; team chose Python in the brief | 001 |
| MCP | Official Python MCP SDK (`mcp`), **separate process**, streamable HTTP on `127.0.0.1:8765` | Real client-server MCP (M-11); a stopped server visibly breaks the meeting part (D-06); stdio is the fallback | 002 |
| Knowledge Base | Markdown with YAML front-matter and page and clause markers, parsed into clause-level chunks | Matches the PDF; metadata drives isolation and conflict resolution | 003 |
| Index and retrieval | In-process NumPy index persisted under `data/index/`; one collection per case plus one public collection; the case filter is applied before scoring | ~30 chunks do not justify a vector database; exact, auditable, no extra service | 003 |
| Embeddings | Local ONNX multilingual model via `fastembed` (no PyTorch). **Provisional:** `paraphrase-multilingual-MiniLM-L12-v2` (~0.22 GB). Hybrid with a character n-gram lexical score, fused by reciprocal rank | Hebrew support, small download, no API key needed for retrieval. Final choice by a pre-registered experiment (section 7) | 004 |
| LLM | Claude API, `claude-sonnet-5-5` for final runs, `claude-haiku-5-5` for development runs; temperature 0; forced structured output; key from `ANTHROPIC_API_KEY` only | Accuracy for the 7 tests; cost control inside the $10 budget | 005, 007 |
| Frontend | React + TypeScript + Vite; CSS design tokens with logical properties (RTL-first); self-hosted Hebrew font (no CDN); Vitest + Playwright. Component library and styling approach are fixed in Stage 3 | Brief asks for a basic UI; our UI quality goal needs real RTL discipline | 001 |
| Packaging | Stdlib-only launcher `dev.py` (setup, start, test, reset); `uv` recommended, `pip` supported; Node 20+ builds the UI; prebuilt UI bundle committed at the release-candidate tag only | Three README steps, Windows, macOS and Linux (PRD section 10) | 006 |
| Persistence | None in v1. Data is files in Git (`data/`). SQLite only in stretch S-02, and meeting data stays JSON | Nothing to migrate, back up or secure | 001 |
| CI | GitHub Actions on pull requests **and on pushes to `main`**: lint, unit and keyless acceptance tests, secret scan. Live tests run locally (no key in CI) | Free for public repos; keeps the key out of CI | 006 |

## 3. Components and boundaries

```
Browser (React, Hebrew RTL)
   │  HTTP /api/*  (same origin; FastAPI also serves the built UI)
   ▼
FastAPI backend (127.0.0.1:8000)  ── modular monolith
   ├─ api/        routes, request and response schemas (OpenAPI is the contract)
   ├─ kb/         front-matter parser, clause chunker, index build, case-filtered retrieval, lineage and conflict resolver
   ├─ rag/        intent detection, payload builder (+hash, +assertion), Claude client, citation validator, Evidence-Only digest, cost guard
   ├─ mcp_client/ real MCP client, timeout, bounded retry, call log
   └─ config.py   env-based settings, startup validation
   │                                          │ MCP (streamable HTTP, JSON-RPC)
   ▼                                          ▼
data/ (Markdown KB, public KB, index)   MCP server (127.0.0.1:8765): one read-only tool
                                           get_next_meeting(case_id) ── reads data/mock/meetings.json on EVERY call
```

Rules:
- `kb/` and `rag/` never import `mcp_client/` internals; the orchestrator composes them. The meeting path shares no code with the document path (M-12, M-13).
- The MCP server never imports the backend and never reads the index or the documents.
- The helper script that changes a meeting edits only `data/mock/meetings.json`, outside the server and outside the backend (M-12).

## 4. Data model

### 4.1 Knowledge Base documents (`data/mock/cases/<case>/*.md`)

```markdown
---
case_id: A-101
doc_id: A101-ADDENDUM
doc_name: נספח לחוזה
doc_type: addendum        # contract | addendum | draft
version: 2
signed: true
amends: { doc_id: A101-CONTRACT, clause: 4, priority: overrides }   # only on amendments
---
<!-- page: 1 -->
### סעיף 2
תיקון לסעיף 4 בחוזה: תקופת ההודעה המוקדמת תהיה 45 ימים. במקרה של סתירה, הוראה זו גוברת.
```

A chunk is one clause. Chunk id: `{doc_id}:p{page}:c{clause}`, for example `A101-ADDENDUM:p1:c2`.

**Lineage (which chunks are versions of the same provision).** Each chunk gets a `lineage_key = (base_doc_id, clause)`:
- A contract clause: its own document id and clause, for example `(A101-CONTRACT, 4)`.
- An amendment: the target in `amends`, so the addendum clause above has the key `(A101-CONTRACT, 4)`.
- A draft: front-matter `draft_of: A101-CONTRACT`; its clause number is the key's clause, so the old draft's clause 4 is also `(A101-CONTRACT, 4)`.

All chunks of one case with the same lineage key form a **lineage group**. Ingestion validates that `amends.doc_id` and `draft_of` exist in the same case. A chunk without a counterpart (for example a distractor clause of the old draft) is a group of one.

**Resolution inside a group (code, metadata only):** unsigned chunks are excluded; among signed chunks, one whose `amends.priority` is `overrides` governs the amended chunk; dates and version numbers never decide. A group with **no signed chunk** (draft-only evidence) has no governing passage: the contractual question gets `NOT_FOUND` and the Inspector shows the excluded draft with the reason `UNSIGNED_ONLY`.

| Chunk field | Source | PRD |
|:--|:--|:--|
| `chunk_id`, `case_id`, `doc_id`, `doc_name`, `doc_type`, `version`, `signed`, `page`, `clause`, `text` | front-matter and markers | M-07 |
| `amends` (nullable) | front-matter | M-09 |
| `collection` (`case:A-101`, `case:B-202`, `public`) | folder | M-08, M-17 |

A corpus lint (a test) fails the build if any chunk lacks a required field, if a payment term or a day count outside the four prescribed passages appears, or if a case contains a meeting date (PRD section 7).

### 4.2 Public collection (`data/public/*.md`)

Front-matter: `source_name`, `publisher`, `url`, `access_date`, `license_note`. `sources.md` is **generated and checked** from this front-matter, so the two cannot drift (M-16). Separate collection, separate UI mode (M-17).

### 4.3 Meetings (`data/mock/meetings.json`)

```json
{
  "A-101": { "starts_at": "2030-05-12T10:00:00+03:00", "timezone": "Asia/Jerusalem" },
  "B-202": null
}
```

Both dates fall in Israel summer time (UTC+03:00). The offset is computed by the helper from `zoneinfo`; the `tzdata` package is a dependency so Windows works.

**Fixtures.** `data/mock/meetings.initial.json` is the committed pristine state; `reset-demo` copies it over `meetings.json`. The MCP server reads the path from `LEGAL_DESK_MEETINGS_FILE` (default `data/mock/meetings.json`). **Automated tests never touch the demo file:** the acceptance harness starts its own MCP process on a separate port with a temporary copy of the file, applies AT-2's change to that copy through the same helper function, verifies the initial and restored values, and removes the copy in a `finally` block. Two runs in a row and an interrupted run are tested.

### 4.4 Index

`data/index/` (git-ignored): embeddings, chunk records and a **fingerprint** (SHA-256 over chunk ids, texts and vectors). The backend exposes the fingerprint and a per-process `index_builds` counter. AT-2 and DS-2 assert both are unchanged after a meeting update (M-12).

## 5. Interfaces

### 5.1 Backend API (contract-first: Pydantic models produce OpenAPI; frontend types are generated from it)

| Endpoint | Purpose | Notes |
|:--|:--|:--|
| `GET /api/health` | Mode (`LIVE`/`EVIDENCE_ONLY`), MCP reachability, index fingerprint, `index_builds` | Drives the status bar and AT-2 |
| `GET /api/collections` | Cases and the public collection | Allowlist source |
| `POST /api/ask` | `{collection, question}` returns the answer parts, citations, evidence and timings | `collection` validated against the allowlist; question ≤ 500 characters |
| `GET /api/documents/{doc_id}` | Document text with chunk boundaries for citation opening and highlight | `doc_id` looked up in a registry, never used as a path (no traversal) |

`POST /api/ask` response (shape; full schema lives in OpenAPI):

```json
{
  "request_id": "…", "mode": "LIVE", "collection": "case:A-101",
  "generation": { "generated_by": "claude", "llm_invoked": true, "llm_outcome": "ok", "fallback_reason": null, "model": "claude-sonnet-5-5" },
  "documents": {
    "status": "FOUND_CONFLICT_RESOLVED",
    "text": "…Hebrew narration or rule-based digest…",
    "citations": [{ "chunk_id": "A101-ADDENDUM:p1:c2", "doc_name": "…", "version": 2, "page": 1, "clause": 2 }],
    "resolution": { "governing": "A101-ADDENDUM:p1:c2", "overridden": ["A101-CONTRACT:p2:c4"], "excluded_unsigned": ["A101-DRAFT-OLD:p2:c4"], "reason_codes": ["SIGNED_AMENDMENT_EXPLICIT", "UNSIGNED_EXCLUDED"] }
  },
  "meeting": { "status": "SCHEDULED", "display": "12.05.2030 10:00", "starts_at": "2030-05-12T10:00:00+03:00", "timezone": "Asia/Jerusalem", "source": "mcp:get_next_meeting", "call_ms": 41 },
  "evidence": { "payload_hash": "sha256:…", "chunks_sent": [ { "chunk_id": "…", "score": 0.71, "…": "all chunk fields" } ] },
  "timings": { "retrieval_ms": 120, "mcp_ms": 41, "llm_ms": 3400, "total_ms": 3700 }
}
```

`meeting` is omitted when the question does not concern a meeting. Status vocabulary is exactly PRD section 6.

`mode` is the **configured** mode (`LIVE` when a key is present, otherwise `EVIDENCE_ONLY`). `generation` records what actually happened for this question. Complete state table:

| Situation | `generated_by` | `llm_invoked` | `llm_outcome` | `fallback_reason` | Status and banner |
|:--|:--|:--|:--|:--|:--|
| Live, relevant evidence, Claude answers and validation passes | `claude` | true | `ok` | null | `FOUND` or `FOUND_CONFLICT_RESOLVED` |
| Live, Claude abstains through the schema (`abstain: true`) | `none` | true | `abstained` | null | Case: `NOT_FOUND`. Public: `NOT_ENOUGH_INFO`. Zero citations |
| No chunk passes the relevance gate (live or keyless) | `none` | false | `skipped_no_source` | null | Case: `NOT_FOUND`. Public: `NOT_ENOUGH_INFO`. Zero citations; Claude not called |
| Live, Claude error or timeout | `rules` | true | `error` | `LLM_ERROR` | Rule-based digest, `LLM_UNAVAILABLE` banner |
| Live, output fails validation | `rules` | true | `invalid_output` | `VALIDATION_FAILED` | Rule-based digest, `LLM_UNAVAILABLE` banner |
| Live, the spend guard refuses the call | `rules` | false | `skipped_budget` | `BUDGET_EXHAUSTED` | Rule-based digest, `LLM_UNAVAILABLE` banner |
| Keyless (Evidence-Only is the configured mode), relevant evidence | `rules` | false | `skipped_no_key` | null (this is the mode, not a fallback) | Rule-based digest, mode badge shown |

Any `fallback_reason` other than null is a fallback. The acceptance runner uses these fields (section 6, step 8): AT-1, 2, 3, 5 and 6 must have `generated_by: claude` and `llm_outcome: ok`; **AT-4 must return `NOT_FOUND` and AT-7 must return `NOT_ENOUGH_INFO`, each with zero citations**, and their `llm_outcome` must be `skipped_no_source` or `abstained`; any other outcome on those two tests fails the run.

### 5.2 MCP contract (one tool, read-only; M-03, M-10)

- Tool: `get_next_meeting(case_id: string)`. Exactly one tool is registered (a test lists the tools and asserts count = 1).
- Returns structured content:
  - `{ "status": "SCHEDULED", "case_id": "A-101", "starts_at": "<ISO 8601 with offset>", "timezone": "Asia/Jerusalem" }`
  - `{ "status": "NO_MEETING", "case_id": "B-202" }`
- Unknown `case_id` returns an MCP error (`UNKNOWN_CASE`), never `NO_MEETING`. The backend validates `case_id` against the allowlist before calling, so this is defence in depth.
- The server re-reads `meetings.json` on every call, validates it with Pydantic and holds no cache.
- Backend client: connect, call with a 3 s timeout, **one** retry on timeout or connection error (the call is a pure read, so retry is safe), then `UNAVAILABLE`. Every call is logged with case id, duration and outcome.

## 6. Answer pipeline (`POST /api/ask`, case collection)

1. **Validate** the collection (allowlist) and the question (length, non-empty). Reject otherwise.
2. **Detect intent** with a tested Hebrew lexicon: does the question concern a meeting? (Deterministic, works without a key.)
3. **In parallel:** (a) retrieve; (b) if a meeting is needed, call the MCP tool.
4. **Retrieve:** embed the question, **filter to the selected case inside the query**, score (dense + lexical, RRF), take top-k, apply the relevance gate, then **lineage expansion**: add every other member of the lineage group of each retrieved chunk (section 4.1), in the same case. Retrieving any one of the three notice clauses therefore brings in contract (30), addendum (45) and draft (60), so the conflict is shown and not missed; a draft-only distractor brings in only itself.
5. **Assert isolation** immediately before the model call: every chunk in the payload has the selected `case_id`, else abort with a 500 and a log line (never send).
6. **Resolve conflicts in code** from metadata only, per lineage group (section 4.1): unsigned documents are excluded; a signed document whose `amends` targets another signed clause governs it; **dates and version numbers never decide** (M-09). Output: governing, overridden, excluded, reason codes. Unsigned-only evidence has no governing passage and gives `NOT_FOUND`.
7. **No relevant chunk** (gate fails) returns `NOT_FOUND` with zero citations **without calling Claude** (M-14).
8. **Live mode:** the governing fact (for example "notice period: 45 days, signed addendum, page 1, clause 2") is rendered **by code** from the governing chunk, in both modes, so precedence and the governing number never depend on model prose. Then call Claude once with a forced schema in which the model can only **select and relate evidence**; it writes **no prose at all**:
   - `abstain: true` with a reason code, when the sources do not answer the question (then see the state table in section 5.1);
   - `claims[]`, each either `{kind: "quote", chunk_id, sentence_index}` (the model names a whole sentence of a chunk by index and **never supplies text**; code renders the original sentence) or `{kind: "relation", relation: GOVERNS | OVERRIDDEN_BY | EXCLUDED_UNSIGNED | CONTEXT_ONLY, chunk_ids[]}`.
   The prompt treats document text as data inside delimiters and forbids outside knowledge. **Validation, claim by claim:** every `chunk_id` is in the payload; a `quote` must name an existing sentence of its cited chunk (sentences are split deterministically at ingestion, T-10, and a clause with one sentence is quoted whole), so a quote can never be a truncated number such as "5 days" taken from "45 days", nor a span that drops a negation; a `relation` must equal what the resolver computed for those chunks (a model that reverses precedence, or calls an unsigned draft governing, is rejected). The displayed answer is then **assembled by code only from three kinds of parts**: the governing-fact line, validated quotes (each with its document name, version, signed status and citation from metadata), and code-templated Hebrew relation sentences. **No model-written sentence reaches the user**, so an unsupported non-numeric statement such as "the contract permits immediate termination" has no path into the answer; the value the model adds is choosing which passages answer the question and how they relate. A test asserts that every sentence of `documents.text` is a template output, a code-rendered fact, or a whole source sentence, and adversarial fixtures try to smuggle unsupported prose through the chunk id, the sentence index, an abstain reason and a relation, and assert that partial quotations such as a truncated number or a sentence without its negation cannot be expressed. A failed validation or a Claude error falls back to Evidence-Only for this question (state table, section 5.1; the banner text says whether the cause was an error, an invalid output or the budget).
9. **Evidence-Only mode:** the document part is a rule-based digest: the governing passage quoted verbatim, then a templated Hebrew explanation built from the reason codes. It is labelled "rule-based summary" and never presented as model-written.
10. **Meeting part:** formatted by code from the tool result. Claude never writes or rephrases the date. A meeting is never cached.
11. **Return** parts, citations, resolution, evidence (the exact payload) and timings.

Public collection: same steps without the MCP call or conflict resolution; statuses `FOUND` or `NOT_ENOUGH_INFO`; citations carry the source URL. It never shares an index with a case.

## 7. Retrieval experiment (pre-registered; runs only after the `spec.md` and `plan.md` commits)

PRD decision 11 forbids coded experiments before the planning commits, so nothing has been run. This protocol is fixed in advance so the result cannot be bent to taste.

| Item | Protocol |
|:--|:--|
| Candidates | (1) MiniLM-L12 dense; (2) MiniLM-L12 + lexical hybrid; (3) mpnet-base (~1 GB) dense and hybrid; (4) lexical only (fallback). `multilingual-e5-large` (~2.2 GB) is excluded for download size |
| Eval set | At least 20 labelled in-scope questions over both cases (including paraphrases and the AT-1, AT-3, AT-5 questions), at least 10 negatives per collection (including the AT-4 payment question), and the conflict set (contract, addendum, draft) |
| Variants | Chunk text with and without a metadata header (case, document, page, clause) |
| Pass criteria (retrieval level only) | hit@3 ≥ 90%; **lineage completeness 100%** (retrieving any member of a lineage group brings in the whole group, tested from each of the three notice clauses); **0 of the negatives pass the relevance gate**; question embedding ≤ 200 ms on a laptop; first-run download ≤ 1 GB. Governing-document correctness (100% on the conflict set) is a resolver property, verified by T-40's tests, not by this experiment |
| Selection | Smallest candidate meeting every criterion. If none does, adopt the best hybrid, add a lexical-overlap requirement to the gate and record the limit |
| Output | `evals/retrieval-report.md` committed in the F1 pull request; ADR-004 updated from "provisional" to "decided" |

## 8. Security and privacy by design

Data classification: **mock and public data only**. No personal data, no accounts (v1), no payments. In live mode the question and the selected chunks go to the Claude API (disclosed in the README). A full threat model (`claude-security:threat-model`) is not warranted for this profile; the review below is the security design review.

| Threat | Control | Check |
|:--|:--|:--|
| API key committed or logged | Environment variable only; `.env.example` has names; `.env*` ignored; secret scan in CI and before every public push; key never logged | CI scan; manual grep before the release candidate |
| Cross-case leakage (the headline risk) | Filter inside the query, assertion before the model call, payload captured and tested | AT-5 and the whole eval set assert zero off-case chunks |
| Prompt injection from document text | Documents are data in delimiters; the model has no tools and no network; output is schema-validated; citations and dates are validated | Adversarial fixture in the test suite |
| Output rendering (XSS) | React text rendering only, no `dangerouslySetInnerHTML`; highlight by splitting text into spans | Lint rule and a test with `<script>` text |
| Path traversal | Documents are addressed by registry id, never by path | Unit test |
| Exposed local services | Bind to `127.0.0.1`; no CORS in production mode; MCP server read-only with input validation | Startup assertion |
| Cost or loop abuse | **Persistent spend ledger in a stable per-user location outside the checkout** (`LEGAL_DESK_STATE_DIR`, default `~/.legal-desk/spend.json`, never inside the repository), so neither a restart nor a fresh clone or a second checkout resets it. Before every outbound attempt (including each retry) the guard **reserves** the estimated cost under an exclusive file lock and the reservation is reconciled with the actual usage afterwards, so concurrent requests and two checkouts cannot both spend the same allowance. a conservative **token-based pre-call estimate** (input is capped by characters, since Hebrew uses more tokens per character, as well as by chunk count) refuses a call that would exceed the machine's allowance; output token cap; request-size limit; a simple in-process limiter | Unit tests: restart, retry, concurrent requests, and **two checkouts sharing one state directory** |
| Public sources tampering or licensing | Link plus access date; regeneration instructions if a copy cannot be republished | `sources.md` check |

Note: rate limiting on every endpoint (a global rule) is reduced to a simple in-process limiter, because the server listens on localhost only and has no remote users.

## 9. Service applicability

| Capability | Chosen / alternative / N/A | Reason | Evidence stage 4 will show |
|:--|:--|:--|:--|
| Hosting and deploys | N/A | Local only (brief) | `dev.py start` serves UI and API on localhost |
| Database | N/A (files in Git). Alternative for stretch: SQLite | No persisted user data in v1 | `data/` tree; stretch decision logged if built |
| Auth | N/A (stretch S-01: two seeded demo users) | No accounts in v1 | N/A |
| Payments | N/A | No business model | N/A |
| Error monitoring | N/A | Local; structured logs and UI error states instead | Log lines with `request_id`; D-06 failure-injection tests |
| Product analytics | N/A | No users beyond the team | N/A |
| Email | N/A | The product sends no email; the submission email is sent by a person | N/A |
| File storage | Chosen: the repository | Markdown KB and mock JSON | `data/` committed |
| Search | Chosen: local index (NumPy + ONNX embeddings + lexical) | ADR 003, 004 | Index fingerprint in `/api/health` |
| Backups | Chosen: Git (public repo) | All state is files | Clean-clone test |
| CI | Chosen: GitHub Actions on pull requests and pushes to `main` | Free for public repos | Green run on the first PR |
| Secrets | Chosen: environment variables | `.env.example` with names | Secret scan green |

## 10. Operations profile

- **Configuration:** runtime (environment read at start-up). Nothing is baked into the UI build except the API base path (same origin).
- **Recovery objectives (RPO, RTO):** N/A, nothing runs after submission and all state is in Git. **Backup approach:** Git. **Incident owner and alert channel:** N/A (no production). The live demo has a fallback: Evidence-Only mode and the reset command.
- **Local quality targets** (tested by the acceptance runner, not production SLOs): live answer p95 ≤ 10 s, retrieval ≤ 1 s, MCP call p95 ≤ 500 ms, Evidence-Only answer ≤ 2 s (PRD section 9).
- **Infrastructure approach:** none (no containers required). **Watch layers:** pull-request CI only. No scheduled jobs, no paging.

## 11. Cost estimate

| Item | 0 users | 100 users | 1,000 users |
|:--|:--|:--|:--|
| Hosting, database, email, monitoring | $0 | N/A (not hosted) | N/A |
| Claude API | see below | N/A | N/A |

The only cost is Claude. Volume estimate over the whole project: about 400 development calls on the cheaper tier and about 150 on the final tier (3 acceptance runs of 7 tests, repeated runs for flakiness, two rehearsals, the demo). At roughly 4,000 input tokens and a 700-token output cap per call, that is about 2.2 million input and 0.4 million output tokens in total. **I did not look up current prices:** F3 starts by checking them (claude-api skill) and recording the total in this table. The $10 total is split by machine in the team plan (a small allowance for each person's development runs, and a reserve held by one machine for the final acceptance runs, rehearsals and the demo). Each machine enforces its own allowance with the persistent spend ledger and the token-based estimate (section 8); a restart, a retry or a second teammate cannot reset or duplicate it.

## 12. Architecture risks

| # | Risk | Mitigation |
|:--|:--|:--|
| A1 | Python 3.14 on a grader machine breaks ML wheels | `requires-python` 3.11 to 3.13; `uv` provisions 3.12; the setup step prints a clear error otherwise (ADR 006) |
| A2 | First-run model download fails offline | Documented size and time; setup retries; lexical-only fallback is a P2 task, shown by a visible badge |
| A3 | MCP SDK transport or API differs from what is assumed | F2's first task confirms streamable HTTP with the installed SDK version; stdio fallback is designed in ADR 002 |
| A4 | Relevance gate cannot separate near-miss negatives | Pre-registered experiment; LLM `NOT_FOUND` as a second line in live mode; lexical-overlap rule in Evidence-Only |
| A5 | Claude output drifts or breaks the schema | Forced structured output, validator, fallback to Evidence-Only with a banner, three consecutive runs |
| A6 | Node is missing on the grader machine | Prebuilt UI bundle committed at the release-candidate tag; setup uses it when Node is absent |

## 13. Consistency notes with the PRD

- PRD section 9 says "temperature 0 and structured output": implemented in ADR 005.
- PRD decision 11 (retrieval deferred to Stage 2): the design is chosen here and the empirical choice is deferred to the experiment in section 7, after the planning commits.
- PRD NFR "first screen interactive ≤ 3 s": satisfied by a static bundle served from the same process.
