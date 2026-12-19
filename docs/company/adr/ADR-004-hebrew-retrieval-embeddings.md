# ADR-004: Hebrew retrieval: local ONNX embeddings with a lexical hybrid

**Status:** **Provisional.** The model choice is decided by the pre-registered experiment in `02-architecture.md` section 7, after the `spec.md` and `plan.md` commits. **Date:** 2026-12-18.

## Context
Retrieval quality in Hebrew is the top technical risk (PRD R1). Retrieval must work without an API key (Evidence-Only mode, D-10), so embeddings must be local. A grader's first run should download little and install fast. Python on the lead's machine is 3.14, where some ML wheels may not exist.

## Decision (provisional)
- Embeddings with `fastembed` (ONNX Runtime, no PyTorch). Starting candidate: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (about 0.22 GB, 384 dimensions, Apache-2.0).
- **Hybrid:** add a character 3-gram lexical score (robust to Hebrew prefixes such as ה, ו, ב, ל) and fuse the two rankings with reciprocal rank fusion.
- A **relevance gate** (calibrated on the negative set) sends weak matches to `NOT_FOUND` without calling Claude.
- Chunk text may carry a metadata header (case, document, page, clause); the experiment tests with and without.
- Candidates and pass criteria are fixed in advance (see the architecture document). `multilingual-e5-large` (about 2.2 GB) is excluded for size; `jina-embeddings-v3` is excluded for its non-commercial licence.

## Alternatives considered
- API embeddings (Voyage or OpenAI): adds a second key and cost, and breaks keyless mode.
- `sentence-transformers` with PyTorch: larger install and more clean-clone risk.
- Lexical only: no model download, but weak on paraphrases; kept as the fallback and as a candidate.

## Consequences
- First run downloads the model (size documented in the README).
- If no candidate passes, the plan adds a lexical-overlap requirement to the gate and the limitation is written into `test-results.md`.
- This record changes to "Decided" with the experiment result in the F1 pull request.
