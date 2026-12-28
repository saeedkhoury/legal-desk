# T-12 · Hebrew case retrieval follow-up

**The candidate missed the 90% target.** It retained the same number of correct passages as the default gate on new wording. It halved the number of unsupported questions that passed, but 10 still passed. Keep it opt-in.

## Paired results

Each row compares filters on the same questions using the same MiniLM index. Hit@3 counts answerable questions with a relevant search seed surviving the filter. Related versions added later do not count. Leading accuracy checks that the first resolved group has the correct governing passage. A negative passes if any search seed survives, even if the resolver or model later abstains.

| Evaluation | Post-filter Hit@3 | Correct leading passage | Negatives admitted |
| --- | ---: | ---: | ---: |
| Existing calibration, default | 25/28 | 24/28 | 0/16 |
| Existing calibration, candidate | 28/28 | 28/28 | 0/16 |
| All 72 final rows, default | 42/48 | 39/48 | 20/24 |
| All 72, intent rules alone | 41/48 | 40/48 | 8/24 |
| All 72, rules with similarity fallback | 42/48 | 41/48 | 10/24 |
| New wording, default | 41/47 | 38/47 | 20/24 |
| New wording, intent rules alone | 40/47 | 39/47 | 8/24 |
| **New wording, rules with fallback** | **41/47 (87.2%)** | **40/47** | **10/24** |

One answerable question repeated earlier wording after normalization. The primary subset required 43/47 and zero negative admissions. Raw search found a relevant passage for 46/47 before filtering. All 11 version groups were restored correctly. See [full results](final-result.json), [questions](final.tsv) and [protocol](challenge-protocol.md).

The original [75% holdout](retrieval-report.md) remains unchanged and was never rescored. Comparing that percentage with 87.2% would mix different test sets. These synthetic questions probe phrasing on the same eight governing clauses. Authors and reviewers were AI systems working in separate contexts. Human verification remains open. Neither live generation nor legal correctness is measured here.

## Implementation and evidence

The experimental filter checks Hebrew intent against passage text in the original three hybrid results, including topic exclusions for unsupported requests. When no topic matches, a fallback checks shared subject, requested action, lexical overlap and a relaxed similarity threshold. This domain vocabulary can miss unfamiliar phrasing and can accept a related clause that lacks a requested detail. It needs review if the mock documents change. Nothing alters the public index, citation policy, resolver, or model prompt.

The [first experiment](challenge-result.json) improved 13/24 to 16/24 with 4/12 negatives admitted. The [second](unseen-result.json) improved 20/32 to 28/32 with 0/16 negatives admitted. These sets differ in difficulty. The final run compares the second and third candidates directly. Each lock and result is retained. The API opt-in switch came after the final lock. The retrieval functions and scoring code remain frozen.

Run `python -m tools.case_comparison calibration` in the configured environment for repeatable development checks. The challenge command refuses another run. A new evaluation requires fresh, independently reviewed prompts and labels. Keep them isolated from development and compare on identical inputs.
