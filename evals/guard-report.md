# Rejection of unsupported Hebrew requests · T-12

The additional Hebrew checks rejected one more unsupported request on the fresh sample. Both methods retained relevant evidence on 52/57 answerable questions (91.2%) and led with the correct governing source on 52/57. Four false admissions remain. The result meets the aggregate comparison target, but the sample is too small to establish a reliable improvement on future questions. Keep this mode optional.

| Fresh measure | Contextual BGE | Guarded BGE |
|---|---:|---:|
| Raw Hit@3 | 57/57 | 57/57 |
| Filtered Hit@3 | 52/57 | 52/57 |
| A-101 filtered | 25/28 | 25/28 |
| B-202 filtered | 27/29 | 27/29 |
| Correct leading source | 52/57 | 52/57 |
| Unsupported requests rejected | 39/44 (88.6%) | 40/44 (90.9%) |
| Unsupported requests admitted | 5/44 | 4/44 |
| Correct leading source or correct rejection | 91/101 | 92/101 |

A-101 reached 89.3% and B-202 reached 93.1%. Counts are aggregate and do not establish identical decisions on each row. Admission means a passage survived the filter. It does not tell us whether a language model would have produced an unsupported answer.

## How to verify the comparison

- The [protocol](guard-protocol.md) and [code and source hashes](guard-lock.json) were committed before a separate Claude Code session authored [112 questions](guard-hebrew.tsv) from the four synthetic documents without access to project tools. Codex reviewed the labels against the documents and sealed the [input hash](guard-data.sha256) before scoring. No human label review is claimed.
- The [paired evaluator](../tools/guard_evaluation.py) reused identical local model scores across both methods. It checked the prior data only for overlap and integrity. Seven supported and four unsupported questions repeated normalized wording in the same case. Fresh wording still covers familiar subjects.
- [Full results](guard-result.json) retain those questions. Both methods had 64/64 raw hits and 59/64 filtered hits and correct leaders. False admissions fell from 5/48 to 4/48. The shared lineage check passed 11/11. The original calibration split yielded 28/28 filtered hits, 28/28 correct leaders and 0/16 unsupported admissions with the new mode.
- The earlier 75% holdout remains closed. Do not reuse this sample to tune the filter. Independent human evaluation on new questions is still needed. No paid generation was evaluated.

## Run locally

Follow [BGE setup](bge-report.md#trying-the-experiment), then set `LEGAL_DESK_BGE=guarded` before starting the app. Keep `LEGAL_DESK_EXPERIMENTAL_RETRIEVAL` unset. Use `context` to select the comparator or unset both variables and restart for the default.

The check looks for requested details absent from these cases, including access expiry, ownership and technical requirements. It can recover a rejected top passage when its raw model score is nonnegative and a separate topic check supports it. This logic is specific to the mock contracts. Revisit it when the corpus changes. Original source text remains the only case evidence.
