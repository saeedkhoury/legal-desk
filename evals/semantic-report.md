# Does stricter screening preserve retrieval in each case?

## Post-filter audit

The [follow-up protocol](anchor-protocol.md) added a separate veto for requests missing a subject or requesting administrative details outside the selected topic. This check can discard evidence but cannot introduce it. This veto failed both per-case retrieval targets and is archived only. Line 49 asks when a message is deemed received, which the delivery rule does not establish. The audit compares the same rankings, with and without the veto.

| Mode | Case | Raw Hit@3 | Filtered Hit@3 | Correct leading source | Unsupported admitted |
|---|---|---|---|---|---|
| Guarded BGE | A-101 | 37/37 | 27/37 | 27/37 | 0/23 |
| Guarded BGE | B-202 | 38/38 | 29/38 | 29/38 | 2/23 |
| Classifier | A-101 | 37/37 | 32/37 | 32/37 | 1/23 |
| Classifier | B-202 | 38/38 | 35/38 | 35/38 | 0/23 |
| Classifier + veto | A-101 | 37/37 | 31/37 | 31/37 | 1/23 |
| Classifier + veto | B-202 | 38/38 | 34/38 | 34/38 | 0/23 |

Across fresh questions, retrieval retained 65/75 and admitted 1/46 unsupported requests. Including repeats it retained 70/80 and admitted 1/48. Lineage passed 11/11.

Commit a51aa87 froze the [code and protocol](anchor-lock.json). Commit 4ba36a3 sealed the [128 Hebrew questions](anchor-hebrew.tsv) and [digest](anchor-data.sha256) before scoring. Seven normalized overlaps were excluded from the primary comparison. The authoring process and metrics follow the earlier study below. Multiple experiments on the same contracts increase the risk of overestimating generalization. No human independently verified these new labels.

See [raw results](anchor-result.json) for timings (median, p95, maximum in milliseconds). Ranking p95 was 806.9 ms and decision p95 was 2279.4 ms. Qwen handled 31 of 128 questions. The two stages were measured separately to limit memory pressure.


## How to try the optional mode

After the usual project setup, activate the project environment and run `python -m backend.kb.bge_files`. With Ollama running locally, use `ollama pull qwen3.5:9b` (about 7.6 GB in addition to BGE). Check that the model ID starts with `d63f830f28d5`. The application checks the full digest before sending a question. A newer tag may be incompatible. Leave `LEGAL_DESK_EXPERIMENTAL_RETRIEVAL` unset, set `LEGAL_DESK_BGE=semantic` in the server environment and run `python dev.py start`. Unset `LEGAL_DESK_BGE` and restart to restore the default.

The optional filter is specific to the two mock cases. It screens for unsupported details, then accepts clear agreement between the contextual filter and the clause rules. Ambiguous requests go to Ollama on 127.0.0.1:11434 with the normalized question and descriptions of candidate topics. The classifier can select one of those topics or decline. Only actual same-case search hits can supply evidence. A missing or invalid model on this path is a service failure. This mode can put significant memory pressure on a 16 GB Mac when both models are resident.

## Earlier experiments

The [first protocol](support-protocol.md) froze a rules-only candidate before collecting [128 questions](support-hebrew.tsv). On novel wording it kept 29/40 relevant answers in A-101 and 32/39 in B-202, admitting 0/24 and 1/23 unsupported requests respectively. Guarded BGE kept 31/40 and 36/39 and admitted 0/24 and 4/23. The candidate missed both retrieval targets. Including repeats it kept 62/80 and admitted 1/48. Its [results](support-result.json) remain archived. The service does not expose that failed mode.

For the [classifier protocol](semantic-protocol.md), commit 74bdb09 froze the [implementation and inputs](semantic-lock.json) before a separate tool-free Claude Code session received the synthetic contracts and question-writing instructions. Commit 7172bac sealed the [questions](semantic-hebrew.tsv) and [digest](semantic-data.sha256) before scoring. Labels were checked against the source clauses by AI, without independent human review. Six normalized case and query pairs overlapped other rows or older data. The primary analysis uses the remaining 122. Fresh wording can still express familiar intents.

A retrieval hit means a relevant passage survives in the top three before version expansion. Leading accuracy checks the governing source after resolution. Any selected seed on an unsupported question counts as a false admission even if the final answer would abstain. The modes share rankings. No previous challenge was scored again, including the four earlier false admissions. These small synthetic samples do not establish a general error rate or measure live answer quality.

## Classifier comparison

This study **failed** the zero-admission criterion. On [fresh inputs](semantic-result.json) guarded BGE kept 35/39 and 35/38, admitting 2/23 and 1/22. Semantic classification kept 37/39 and 37/38 (94.9% and 97.4%), admitting 0/23 and 2/22. Raw Hit@3 was 77/77. Leading sources matched filtered counts and lineage passed 11/11. The new errors at lines 118 and 125 concern a duty to give reasons and a phone benefit. Neither clause supplies those facts. Including repeats the classifier retained 77/80 and admitted 2/48 versus 73/80 and 4/48 for guarded BGE.

On a 16 GB M1 Pro, median and p95 ranking times were 618 and 894 ms. Decision times were 0.3 and 2182 ms, with 21 calls to Qwen (median 2105 ms, maximum 10.8 seconds). The evaluation released BGE before classification. Service latency can differ.
