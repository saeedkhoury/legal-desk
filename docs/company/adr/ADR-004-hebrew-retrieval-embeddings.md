# ADR-004: Hebrew retrieval: local ONNX embeddings with a lexical hybrid

**Status:** **Decided, with a recorded limit.** The [T-12 experiment](../../../evals/retrieval-report.md) ran on 27 December 2026. No candidate met every criterion, so the fallback in `02-architecture.md` section 7 applies. **Date:** 2026-12-18, decided 2026-12-27.

## Context
Retrieval quality in Hebrew is the top technical risk (PRD R1). Retrieval must work without an API key (Evidence-Only mode, D-10), so embeddings must be local. A grader's first run should download little and install fast. Python on the lead's machine is 3.14, where some ML wheels may not exist.

## Decision
- **Model:** `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` through `fastembed`, without the metadata header.
- **Search:** hybrid ranking, top 3.
- **Gate, case collections only:** cosine + 1.5 × 3-gram overlap ≥ 0.7379, and 3-gram overlap ≥ 0.04. The second condition is the fallback's lexical-overlap requirement.
- **Evidence:** on the single holdout run, hit@3 was 12/12 before the gate and 9/12 (75%) after it, against a target of 90%. No negative passed (0/6).
- **Excluded:** mpnet-base. Its official file is 1.11 GB, above the 1 GB limit, so it was not measured.

## Original provisional decision (18 December, superseded above)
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
- **Real questions will sometimes be refused.** Three of 12 answerable holdout questions lost every correct passage at the gate. The gate favors refusing over answering from a near miss.
- **The wrong clause can lead an answer.** The first selected topic had the correct governing clause for 7 of 12 holdout questions. T-41 and T-43 must not treat a found status as proof that the leading clause answers the question.
- The holdout is used up. Retuning needs new, independently checked questions.
- The public collection needs its own gate (T-31).
- If no candidate passes, the plan adds a lexical-overlap requirement to the gate and the limitation is written into `test-results.md`.
- The F1 pull request merged before this experiment, so the result ships in a separate T-12 pull request.
