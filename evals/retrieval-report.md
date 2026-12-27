# Case retrieval experiment (T-12)

27 December 2026 · Saeed · Protocol in [architecture §7](../docs/company/02-architecture.md#7-retrieval-experiment-pre-registered-runs-only-after-the-specmd-and-planmd-commits)

**The gate blocks every negative but rejects too many real questions.** On the holdout, search put a correct passage in the top three for all 12 answerable questions. After the relevance gate only 9 of 12 (75%) kept one. The target is 90%. No candidate met every criterion, so the protocol's fallback was adopted and this limit is recorded.

## Results

Calibration rows were used for tuning. The holdout was scored once, after the settings were frozen, and only totals were output.

| Measure | Target | Calibration (44 rows) | Holdout (20 rows) | Holdout verdict |
| --- | --- | ---: | ---: | --- |
| Hit@3 before the gate | ≥ 90% | 28/28 (100%) | 12/12 (100%) | Met |
| Hit@3 after the gate | ≥ 90% | 25/28 (89.3%) | 9/12 (75.0%) | **Not met** |
| Negatives that pass the gate | 0 | 0/16 | 0/6 | Met |
| Complete version groups, from each of the 11 clauses | 100% | 11/11 | same check | Met |
| Question embedding, median and slowest | ≤ 200 ms | 5.5 ms, 9.2 ms | 3.8 ms, 4.5 ms | Met |
| Model download | ≤ 1 GB | about 0.25 GB | same model | Met |

Calibration negatives include the two R1 rows, which repeat the AT-4 payment question. By case, hit@3 after the gate was 12/14 for A-101 and 13/14 for B-202 on calibration, then 5/6 and 4/6 on the holdout.

Two further totals were defined before the freeze. They are not pass criteria, but they predict what users will see.

| Measure | Calibration | Holdout |
| --- | ---: | ---: |
| The first selected topic has the correct governing clause | 24/28 (85.7%) | 7/12 (58.3%) |
| The resolver status matches the label | 41/44 | 18/20 |

**A wrong clause can lead an answer.** Five holdout questions did not lead with the correct governing clause, yet only two rows had a wrong status. So at least three questions returned a found status led by the wrong clause. Evidence-Only quotes the first selected topic, so it would show that clause. The gate measures relevance and does not fix the order.

## Selected settings

| Setting | Value |
| --- | --- |
| Model | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, through `fastembed` 0.10.0 |
| Model source | `Qdrant/paraphrase-multilingual-MiniLM-L12-v2-onnx-Q`, revision `faf4aa42` |
| Passage text | Without the metadata header |
| Search | Hybrid ranking, top 3 |
| Gate | meaning + 1.5 × wording ≥ 0.7379, **and** wording ≥ 0.04 |

Meaning is the cosine similarity. Wording is the character 3-gram overlap. The settings are in [relevance.py](../backend/kb/relevance.py) and apply to the case collections only. T-31 calibrates the public gate separately.

## Candidates on calibration

Each row shows the best gate that lets no negative through.

| Candidate | Header | Before gate | After gate |
| --- | --- | ---: | ---: |
| MiniLM dense ranking | No | 28/28 | 25/28 |
| **MiniLM hybrid ranking** | **No** | **28/28** | **25/28** |
| MiniLM dense ranking | Yes | 28/28 | 24/28 |
| MiniLM hybrid ranking | Yes | 28/28 | 24/28 |
| Lexical only | Either | 28/28 | 19/28 |
| mpnet-base, dense and hybrid | Not run | Excluded by size | Excluded by size |

- **How the gate was chosen.** The sweep tried nine wording weights from 0 to 3 for each MiniLM variant. It kept the most answers, then the widest margin. The threshold sits midway between the strongest negative and the weakest kept answer.
- **The gate form was chosen on calibration.** The protocol does not name one. With meaning alone, MiniLM without the header kept 21/28. The weighted sum was added after seeing the calibration scores and before any holdout scoring.
- **Dense and hybrid tied.** Both rankings go through the same gate. The protocol's fallback selects the best hybrid.
- **The wording floor is the fallback's overlap requirement.** It is half the overlap of the weakest kept answer and changed no calibration result.
- **89.3% is the ceiling for these scores.** Three calibration answers score no higher than some negative on both meaning and wording. A gate that rises with both scores cannot keep them without letting that negative in.

## Deviations and limits

- **mpnet was not measured.** The official file is 1,110,059,084 bytes, above the 1 GB limit, although `fastembed` lists it as 1.0 GB. Its download was stopped. Nothing here says how well mpnet retrieves.
- **A smaller quantized mpnet was not measured either.** The publisher offers a 279 MB file. It is not a registered candidate and its download did not finish.
- **The samples are small.** The approximate 95% range is 73% to 96% for 25/28 and 47% to 91% for 9/12. Paraphrases share groups, so the real uncertainty is wider. Zero of 6 negatives does not prove a zero error rate.
- **Hit@3 before the gate is easy here.** Case A-101 has seven passages and B-202 has four.
- **The holdout is used up.** Do not tune against these totals. Any retuning needs new, independently checked questions for its final assessment.
- **No live model or acceptance scenario ran.** These are retrieval results on one Apple M1 Pro. Loading and downloading the model are not part of the embedding time.

## Freeze and reproduction

| Record | SHA-256 |
| --- | --- |
| Dataset, `evals/cases.jsonl` | `e587579f17beeb78dbcea83d1ff89137962d969dfe612a777004e7ebd344129d` |
| Freeze seal in [retrieval-settings.json](retrieval-settings.json) | `fc943c9200d8521943c302150f9a9dfc9f629e7b5ad4acf7e48d261157e5de23` |
| Result file, [retrieval-holdout.json](retrieval-holdout.json) | `6785aa5fe9a384f7bbdb7340391d65fdcfa46805cfbeba7f3f0612d405d74925` |

The seal covers the settings, dataset, index, model files and code. The holdout command checks all of them, claims its single run before reading a holdout row and refuses to run again.

`uv run python -m tools.retrieval_eval calibrate` repeats the calibration table. It reads calibration rows only and downloads the model on first use.
