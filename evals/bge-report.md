# Hebrew case retrieval · 28 December 2026

Contextual BGE retained the relevant passage and resolved the correct governing source for **56/62 fresh answerable questions (90.3%)**. The default retained 42/62 on the same questions. The target was met across cases, with A-101 at 29/31 and B-202 at 27/31. Five unsupported requests still admitted evidence. The zero-admission requirement failed, so both modes remain opt-in.

## What was measured

Raw Hit@3 counts a relevant version in the first three candidates. Filtered Hit@3 counts a relevant surviving search result before adding related versions. Leading counts the correct governing source after version resolution. A false admission occurs when any passage survives for an unsupported request. Lower is better in the last column.

| Experiment and sample | Raw | Filtered | Leading | False admissions |
|---|---:|---:|---:|---:|
| First, default, all fresh |64/64|42/64|39/64|15/32|
| First, BGE, all fresh |64/64|54/64|53/64|4/32|
| Second, default, fresh |60/62|42/62|40/62|9/32|
| Second, BGE, fresh |61/62|50/62|48/62|2/32|
| Second, contextual BGE, fresh |62/62|56/62|56/62|5/32|
| Second, default, full |62/64|44/64|41/64|9/32|
| Second, BGE, full |63/64|52/64|50/64|2/32|
| Second, contextual BGE, full |64/64|58/64|58/64|5/32|

Counting both correct leading sources and correct abstentions gives 83/94 (88.3%) for contextual BGE on the second fresh sample. These are retrieval metrics. Generated answers were not graded. Both lineage checks passed 11/11. Second-run median and p95 retrieval times in milliseconds after loading were 5.4 and 11.2 for default, 226.5 and 469.7 for BGE, 613.5 and 785.5 for contextual BGE on the development Mac.

## Evaluation history

1. [First protocol](bge-protocol.md) and [code lock](bge-lock.json) preceded the [first questions](bge-hebrew.tsv). [First results](bge-result.json) missed the goal.
2. That failure informed a separate [context protocol](context-protocol.md). The [second code lock](context-lock.json) preceded the [second questions](context-hebrew.tsv). [Second results](context-result.json) include two repeated wordings in the full totals only. Both experiments used a single scoring run per sample. The API selector changed between locks to include contextual BGE.
3. Each question set came from a separate tool-free Claude session given synthetic documents and an authoring brief. Codex reviewed labels against the corpus before scoring. These are machine checks on familiar clause topics. Neither independent human validation nor generalization to new cases has been demonstrated. The original holdout and its 75% score remain unchanged. Neither sample is available for further tuning.

## Trying the experiment

After normal setup, run `python -m backend.kb.bge_files` with the project environment activated. It downloads about 588 MB from the [pinned ONNX revision](https://huggingface.co/onnx-community/bge-reranker-v2-m3-ONNX/tree/6f5ff65298512715a1e669753bc754d2bc8f367b) and verifies sizes and SHA-256 hashes. Unset LEGAL_DESK_EXPERIMENTAL_RETRIEVAL. Set LEGAL_DESK_BGE to `context` or `1` (plain BGE) before starting the app. Unset and restart to restore the default.

The model reranks all passages of the selected small case locally. Contextual mode adds Hebrew topic descriptions and an extra candidate for unavailable topics. These annotations affect ranking only. Evidence and citations use the original passages. Source edits require review of the annotations. Public retrieval stays separate.

## Publication note

The outgoing scanner flagged the tokenizer assignment as a potential secret. The sole post-evaluation model edit renames the internal attribute from `self.tokenizer` to `self.encoder` throughout. Tests reconstruct the evaluated bytes and verify both original hashes. The frozen manifests and results remain unchanged. The scanner was kept intact.
