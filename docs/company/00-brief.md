# Project Brief: Legal Desk

Status: **approved by the user on 2026-12-16** (Gate K). Source: `docs/brief/Legal_Desk_Project_Kinneret.pdf` (Kinneret College, AI-Assisted Software Development final project) plus the kickoff interview.

- **One-liner:** An AI assistant for lawyers preparing for a client meeting. It answers a question from a case's own documents (RAG, with clause and page citations) and reads the next meeting date live from an MCP tool, never from the documents or the index.
- **Project type(s):** Web (Hebrew RTL React/Vite UI) + System (Python backend, RAG pipeline, and a separate MCP server exposing `get_next_meeting(case_id)`).
- **Problem:** Before a meeting, a lawyer has to read every document in the case to find what the agreement says and when the next meeting is, and cannot trust an answer that has no source.
- **Goal (by Tue 5.1.2027):** 7 of 7 acceptance tests pass and are logged in `test-results.md`; the submission email goes out on time with a repo link that opens without an access request. **Failure:** any test failing, a missed deadline, or a link that needs access.
- **Users:** Lawyers (simulated) and the graders who run it from the README. **Buyer:** none.
- **Core value (v1):** The A-101 combined question, for example "What is the early-notice period and when is the next meeting?". The answer has two separately cited parts: a clause from the case documents and the meeting date from the MCP tool. If a part has no source, it says "not found" and answers only what was found.

## Scope

**Must-have**
- **Knowledge Base:** the two mock cases (A-101: contract, addendum, old draft; B-202: separate contract) as Markdown with page and clause markers.
- **RAG:** filter by case before search. Keep metadata per chunk (case, document, type, version, signing status, page, clause). Resolve conflicts by signed status and explicit amendment, not by recency.
- **MCP:** a real MCP server and a real MCP client call.
- **Public-sources KB:** at least 2 reliable public sources in a separate Knowledge Base, with 2 test questions and `sources.md` (name, publisher, link, access date).
- **Spec-kit process:** `spec.md` and `plan.md` written and committed before the implementation code, each in its own commit.
- **Live demo:** change the meeting date in the mock data without re-indexing, and show that B-202 chunks never reach the model.
- **Repo files:** `README.md`, `spec.md`, `plan.md`, `sources.md`, `test-results.md`.

**Stretch (only after 7/7 green, with a feature-freeze date set in the plan):** demo login with 2 seeded lawyers (each sees only their assigned case); SQLite for users, chat history and meetings (the MCP server reads meeting data from it); multi-turn chat.

**Out of scope:** advanced UI, office management, generating legal documents, a real calendar, real client data, live internet search, API keys or secrets in the repo, a video submission.

## Business, data, platform

- **Business model:** none (college project). No payments.
- **Data:** mock and public data only; no personal or client data; no retention rules. Chat history in SQLite is stretch only.
- **Platforms:** desktop browser, running locally from README steps (one setup command, one start command). No hosting.
- **Languages and regions:** Hebrew documents and UI (RTL); Israel time zone for meetings.
- **Integrations:** Claude API for answers (key from an environment variable; the README tells graders how to supply their own); local multilingual embeddings.
- **Existing assets:** the PDF brief only.

## Constraints

- **Deadline:** Tue 5.1.2027 (final).
- **Budget:** about $0 to $10 total, mostly API calls.
- **Team (3):** Saeed Khoury, Lozan Amer, Tamer Ibrahem. The brief requires 3 or 4 per team.
- **Tech:** Python + React/Vite.
- **Roles:** A: backend, RAG and Knowledge Base. B: MCP server plus the seven tests. C: React UI, README and `sources.md`. Spec and plan are written together.
- **Priorities (corrected 2026-12-16):** correctness of the 7 tests, then on-time delivery, then professional UI quality, then optional stretch features. **Stretch features are cut first; professional UI quality is not sacrificed.**

## Risks

- **Must never happen:** a chunk from another case reaching the model; an answer given without a source; a meeting date read from a document or the index; an unsigned draft overriding a signed amendment.
- **Top risks:** Hebrew chunking and embedding quality; the model answering from its own memory; prompt wording that mixes the sources; a 3-week window shared by three people; time spent on stretch features.

## Assumptions (accepted defaults, changeable)

- Public sources: Israeli government or public-authority pages on a topic related to contracts and notice periods, picked in the spec stage (owner: role C).
- Repo and submission: a public GitHub repo created by the user, with the submission email sent by one team member (level C: the user does it).
- Tests: documented in `test-results.md`, run by automated scripts where possible; failed tests are reported honestly.
- Meeting data lives in a mock file, or in SQLite once the stretch work starts.

## Clarifications (user, 2026-12-16, after Gate K)

- Confirmed: no business model and no payments.
- Academic ambition: 100/100 and the most professional, technically convincing project in the class. This is an ambition, not a success criterion.
- Mandatory success criteria are unchanged: 7/7 acceptance tests and an on-time submission.
- Priority corrected: stretch features are cut before professional UI quality (see Priorities).
- Login, SQLite and multi-turn chat remain stretch features.
- Stage 1 treats Legal Desk as a professional legal-tech product inside the academic boundaries, in three requirement categories: MANDATORY (teacher's PDF, authoritative), PRODUCT DIFFERENTIATORS, and STRETCH.
- The teacher's brief is authoritative for mandatory requirements. Enhancements must strengthen the educational objectives without unnecessary scope.

## Open questions

- Which team member owns the GitHub repo and sends the email? (Repository owner, before stage 4.)

## Track and policy

- **Track:** Product (K → 1 → 2 → 3 → 4 → 5 → 6 → 7 → 9). Stages 0 and 8 are skipped (not commercial). Stage 7 is compressed to a submission checklist, and stage 9 is dropped because nothing runs after submission. Stage 3 is light.
- **Spec mode:** spec-kit.
- **Model policy:** main session on Sonnet; Opus for stage 2 (architecture and RAG design); Fable off.

**Coverage:** 19/19 items covered; all critical items were answered by the user or come directly from the brief.
