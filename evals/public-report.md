# T-31 · Public retrieval calibration

Run `python -m evals.public_check` from the project environment after following
[sources.md](../sources.md). With a missing or invalid passage the experiment
reports BLOCKED. The application can still search Kol Zchut alone.

On 27 December 2026, both verified passages loaded locally. Multilingual
MiniLM-L12-v2 with reciprocal rank fusion over cosine and character trigrams
returned the correct source alone for 7/7 positive prompts. All 12 negatives
were rejected. The maximum warm query time was 104 ms. The two-passage index
has no version families. No case passage enters it.

The positive examples reached at least 0.66 cosine and 0.135 trigram similarity
(rounded). The filter requires 0.62 and 0.12 respectively, plus the relevant
topic. Similarity alone admitted a duration question, so the filter also
rejects unsupported requests for a number, amount, channel or severance.
These Hebrew rules favor abstention and may miss unfamiliar paraphrases.

These are calibration results on [public.json](public.json), with no separate
holdout. They do not prove model generation, the interface, or live acceptance.
The National Insurance passage remains local and is never part of the report.
