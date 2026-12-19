# ADR-003: File-based Knowledge Base and a case-filtered in-process index

**Status:** Proposed. **Date:** 2026-12-18.

## Context
The PDF asks for Markdown mock data with page and clause markers and per-chunk metadata (case id, document id and name, type, version, signing status, page, clause). Retrieval must filter by case before search (M-08), and the index must not change when a meeting changes (M-12). The corpus has roughly 30 chunks.

## Decision
- The Knowledge Base is **Markdown with YAML front-matter**. A parser splits it on page and clause markers into **one chunk per clause**.
- The index is an **in-process NumPy matrix** persisted to `data/index/`, with one logical collection per case (`case:A-101`, `case:B-202`) and one for public guidance (`public`). The case filter is applied to the candidate set **before scoring**, and asserted again before the model call.
- The index has a SHA-256 **fingerprint** and an `index_builds` counter exposed on `/api/health`.
- Conflict resolution reads metadata (`signed`, `amends`, `draft_of`), never dates (M-09).
- Every chunk has a **lineage key** `(base_doc_id, clause)`; chunks of one case with the same key form a lineage group (contract clause, its amendment, its draft). Retrieval adds the whole group of each retrieved chunk (lineage expansion), so the conflict is always visible. Ingestion validates that `amends` and `draft_of` point to documents in the same case. Unsigned-only groups have no governing passage and answer `NOT_FOUND` for the contractual question. Full rules: `02-architecture.md` section 4.1.

## Alternatives considered
- Chroma, Qdrant or pgvector: real vector databases, but extra install weight, a possible Python 3.14 wheel problem, and a filter that is harder to prove from the outside than a filter we wrote.
- Fixed-size token chunks: they would cut across clauses and break exact page and clause citation.

## Consequences
- Exact, auditable retrieval; trivial to test that no off-case chunk is ever scored.
- It does not scale to thousands of documents. That is out of scope; the retrieval module has an interface so a vector database can replace it later.
- The corpus lint becomes a required test (PRD section 7).
