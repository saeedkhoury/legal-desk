# Multilingual reranker experiment · T-12

Freeze the model revision, scoring and deployment code before commissioning the evaluation questions. Only the original 44 calibration rows may inform model selection. Do not inspect or score old challenge questions. Check prior wording mechanically for overlap.

## Fresh sample

A new Claude Code session without file tools receives only the four synthetic contracts and an authoring brief. Request eight natural Hebrew questions per signed governing clause (direct questions, paraphrases, practical situations and indirect wording) and 16 unsupported near misses per case. No meetings. Check the 96 labels against the corpus before the single run. Do not remove ambiguous examples or misses. The independent review here is machine review. Human verification remains separate.

## Decision

Run the current default and BGE on identical inputs. Require at least 90% post-filter Hit@3 among answerable questions, 100% lineage completeness, and zero unsupported questions admitted. Primary sample excludes normalized duplicate wording within each case across all former sets and within this batch. Report the full sample too. Require at least 48 novel answerable and 24 novel unsupported questions. This measures new wording on familiar clauses, not new cases.

Use the previous scorer unchanged. A hit requires a relevant search seed before related versions are restored. Count the entire governing lineage as relevant. Report raw top-three coverage and the first resolved governing passage separately. Record median, p95 and maximum total retrieval latency excluding startup. Calibration and synthetic results must remain separate. Keep any failed run, and keep the new mode opt-in if a criterion fails. Do not change the model after opening this test.

## Locked candidate

Use the quantized multilingual BGE reranker v2 M3 in [bge_files.py](../backend/kb/bge_files.py). Score all passages of the selected tiny collection independently. Preserve hybrid order for ties, take three, require logit at least −3.25 and within 2.0 of best, apply topic exclusions, then restore related versions. The score passed to the inspector is a raw logit. Choose these constants using calibration only. The weakest relevant leader was about −2.3, the strongest unsupported result outside the known notice exception was about −4.3. The floor splits this gap approximately. The two-point window is a heuristic. A known risk is high topical similarity for unsupported requests.

The project has previously published synthetic questions about the same topics. The old wording may be familiar to the integrator, but the new set will only be commissioned after the candidate commit. Neither the old holdout nor any past challenge is scored again. Compare the original default and BGE with the public search path unchanged.
