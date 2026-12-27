# Case evaluation set (T-51)

`cases.jsonl` holds 64 labelled questions over the two mock cases in
`data/mock/cases`. T-12 uses the calibration rows to tune retrieval and the
relevance threshold. The holdout rows are run once, at the end, and are never
used for tuning.

`tests/test_evals.py` checks every row against the corpus, so a label that
points at a missing or wrong passage fails CI.

## Contents

| Case  | positive | conflict | draft_only | negative | partial (R1) | Total |
| ----- | -------: | -------: | ---------: | -------: | -----------: | ----: |
| A-101 |       14 |        6 |          2 |       10 |            1 |    33 |
| B-202 |       20 |        0 |          0 |       10 |            1 |    31 |

44 rows are calibration and 20 are holdout (31%).

## Fields

One JSON object per line, UTF-8, no blank lines.

| Field | Meaning |
| --- | --- |
| `id` | Stable ID: case, kind letter (P, C, D, N, R) and a number, e.g. `A101-C03`. |
| `group_id` | Paraphrases of one question share a group. A group is never split across calibration and holdout. |
| `collection` | `case:A-101` or `case:B-202`. The question is asked inside this case only. |
| `question` | The full question as the user types it. |
| `document_query` | The part answered from documents. For meeting questions the meeting part is removed; otherwise it equals `question`. |
| `kind` | `positive`, `conflict`, `draft_only`, `negative` or `partial`. |
| `asks_meeting` | `true` when the question also asks about the next meeting (answered by MCP, not retrieval). |
| `expected_status` | The answer status the spec requires for this kind. |
| `relevant` | Chunk IDs that answer the question, including passages the answer must reject. |
| `governing` | The signed chunk the answer must rely on, or `null`. |
| `excluded` | Passages that must appear in the excluded list, each with its reason. |
| `split` | `calibration` or `holdout`. |
| `origin` | `new`, or the spec scenario the wording comes from (`AT-1`, `AT-3`, `AT-4`, `AT-5`, `R1`). |
| `labelled_by` | Who wrote the label. |
| `checked_by` | Who independently verified it. Stays `null` until Tamer checks that row. |

## Kinds and expected behaviour

| Kind | Expected status | What a correct answer does | Measured by |
| --- | --- | --- | --- |
| positive | `FOUND` | Cites the governing passage. | hit@3 on `relevant`, citation correctness |
| conflict | `FOUND_CONFLICT_RESOLVED` | Uses the addendum (45 days). Lists the contract (`SUPERSEDED`) and draft (`UNSIGNED_EXCLUDED`) as excluded. | hit@3, governing choice, exclusion reasons |
| draft_only | `NOT_FOUND` | The only source is the unsigned draft, so nothing is submitted. The draft is listed as `UNSIGNED_ONLY`. | correct refusal, exclusion reason |
| negative | `NOT_FOUND` | No passage passes the relevance threshold. Nothing is cited. | false-answer rate |
| partial | `NOT_FOUND` for the document part | Says the payment terms are not found and still gives the meeting from MCP. | refusal plus meeting present |

hit@3 is measured on retrieval output, before lineage expansion.

## Labelling rules

- Labels name chunk IDs as they appear in `data/mock/cases` (`DOC:pPAGE:cCLAUSE`).
- Every label stays inside its own case. Questions that mention the other case are there to test that it is ignored.
- The governing passage is always signed.
- Negative and partial rows have empty `relevant`, `governing` and `excluded`.
- `checked_by` is filled only after the checker has verified that row. It must differ from `labelled_by`.

## Changing the set

Do not move rows between calibration and holdout after T-12 starts. To add a
paraphrase, give it the group and split of its original. Run
`uv run python dev.py test` after any change.
