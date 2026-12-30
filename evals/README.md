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

## Pre-run split correction

The previous grouping separated two identical B-202 retrieval inputs. Before
any T-12 run, group by retrieval intent within each case and keep identical
normalized document queries in one split even across cases. Retain the original
text, labels and row order. Group storage separately from sharing in A-101.
Keep B-202 recipient address separate from delivery channel. Shared clauses
can still occur in both splits. This measures generalization to questions
within a fixed corpus, not performance on unseen clauses.

| Split | A-101 / B-202 | Positive | Conflict | Negative | Partial | Draft only |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Calibration | 23 / 21 | 24 | 4 | 14 | 2 | 0 |
| Holdout | 10 / 10 | 10 | 2 | 6 | 0 | 2 |

Each case contributes 14 calibration and 6 holdout answerable rows.
A-101 has 8/2 negatives and B-202 has 6/4. All four payment inputs stay
in calibration. Both draft-only queries stay in holdout together with the
identical B-202 negative input. Report absent strata as N/A. Count duplicate
retrieval inputs separately from the end-to-end scenarios. Do not treat
the payment pairs as independent retrieval evidence.

After independent verification and the checked_by patch, record the final
commit and dataset SHA-256. Tune only on calibration in a fresh session
without this curation history. Freeze settings before scoring holdout once.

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
| `checked_by` | Who independently verified it. Stays `null` until the independent reviewer checks that row. |

## Kinds and expected behaviour

| Kind | Expected status | What a correct answer does | Measured by |
| --- | --- | --- | --- |
| positive | `FOUND` | Cites the governing passage. | hit@3 on `relevant`, citation correctness |
| conflict | `FOUND_CONFLICT_RESOLVED` | Uses the addendum (45 days). Lists the contract (`SUPERSEDED`) and draft (`UNSIGNED_EXCLUDED`) as excluded. | hit@3, governing choice, exclusion reasons |
| draft_only | `NOT_FOUND` | The only source is the unsigned draft, so nothing is submitted. The draft is listed as `UNSIGNED_ONLY`. | correct refusal, exclusion reason |
| negative | `NOT_FOUND` | No passage passes the relevance threshold. Nothing is cited. | false-answer rate |
| partial | `NOT_FOUND` for the document part | Show missing payment terms and zero document citations in both cases. R1a (A-101) expects SCHEDULED on 12 May 2030 at 10:00 Israel time with the baseline fixture. R1b (B-202) expects NO_MEETING. Both require a successful MCP read and a read ID. | document refusal and correct meeting state |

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
