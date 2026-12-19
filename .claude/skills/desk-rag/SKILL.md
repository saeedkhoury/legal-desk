---
name: desk-rag
description: Review Legal Desk retrieval, case isolation, conflict resolution, citations and the Evidence Inspector against the architecture, M-requirements and AT-1 to AT-7.
---

Read HANDOFF.md first, then AGENTS.md and the assigned member's file under docs/handoffs/. Use the confirmed owner and requested scope from the conversation or this input — $ARGUMENTS
Ask if ownership is unclear. Follow the repository session checks. This review returns findings in chat. Do not edit files, change Git state, send messages or assign commitments.

Read docs/company/02-architecture.md sections 4 to 7, docs/company/01-traceability.md and the latest spec.md on main when it exists. Label anything drawn only from the draft. Inspect existing code, fixtures and run evidence. Do not re-index, call a paid service or change a fixture.

Check each rule and mark it verified, contradicted or untested, with the file and line or the trace that shows it:
- **Case isolation.** The case filter is inside the retrieval query, not applied afterwards. An assertion runs immediately before the model call and aborts if any payload chunk has another case id. A correct answer alone never proves isolation. Inspect the actual payload.
- **Chunk metadata.** Every chunk keeps case id, document id and name, type, version, signing status, page and clause.
- **Conflicts in code.** Precedence comes from metadata only: unsigned documents are excluded, and a signed document whose amendment targets another signed clause governs it. Dates and version numbers never decide (M-09). Retrieving one notice clause brings in the whole lineage group in the same case, so the conflict is visible.
- **No source, no model.** When nothing passes the relevance gate, the answer is NOT_FOUND with zero citations and the model is not called (M-14). Unsigned-only evidence also gives NOT_FOUND. A fact is never filled from general knowledge.
- **The model writes no prose.** It may abstain or select evidence: a quote names a chunk id and a whole sentence index and never supplies text, and a relation is one of the allowed relation names. Code renders the governing fact, the quoted sentences and the meeting. A truncated quote such as "5 days" taken from "45 days" must be impossible to express.
- **Modes and outcomes.** Check the fields that separate the configured mode from the actual outcome (generated_by, llm_outcome, fallback_reason). AT-1, 2, 3, 5 and 6 need generated_by claude and llm_outcome ok. AT-4 must be NOT_FOUND and AT-7 NOT_ENOUGH_INFO, each with zero citations and an outcome of skipped_no_source or abstained. Evidence-Only and a fallback never count as a live pass.
- **Citations.** Each supported statement shows document, page and clause, or the public URL and passage. The same citation opens the highlighted passage. Missing information and a service failure read differently.
- **Evidence Inspector.** It is a separate page. It lists the exact passages sent to the model, in request order, with metadata, scope, scores and whether the payload matches. Retrieved-only passages are separate. With no model call it shows zero submitted and no positive badge.
- **Public collection.** It has its own index, never mixes with a case, gives FOUND or NOT_ENOUGH_INFO, cites a URL and never calls the meeting tool.
- **Retrieval experiment.** The Hebrew retrieval experiment is pre-registered and runs only after the spec.md and plan.md commits. Do not accept a retrieval-quality claim without it.

Report per rule: expected, observed, evidence location, status and next owner. Separate live results from Evidence-Only and from simulated previews. Name every check you could not run.
