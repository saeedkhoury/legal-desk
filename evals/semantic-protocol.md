# Local semantic classification · final T-12 test

The [rule-only attempt](support-result.json) missed both per-case retrieval targets. This follow-up replaces the rule-only decision with a local constrained classifier. Development can use the original calibration set and separate unit tests. Do not score or tune on previous challenge samples. This is the final candidate in this comparison. Publish all results, including failures.

## Freeze

Commit the runtime, evaluator, model identity, corpus hashes and protocol before requesting new questions. A separate tool-free Claude Code session receives the synthetic documents and an authoring brief only. Request ten questions for each of eight signed governing provisions, including direct, paraphrased, practical and indirect requests, plus 24 unsupported questions per case. Include 16 near misses per case. Review labels against sources and seal all 128 rows before scoring. Report both the full set and novel wording. Keep difficult items. Remove only repeated normalized case/query pairs from the primary comparison, including overlaps with all former sets.

## Success criterion

Require at least 30 fresh supported and 18 fresh unsupported requests **per case**. Both A-101 and B-202 must retain a relevant top-three search seed on at least 90% of fresh supported questions and admit zero fresh unsupported questions. Also report all unsupported admissions including duplicates, raw hits, correct leading sources, lineage integrity and latency. A failure in either case fails the target. No reruns to improve the result.

Pair against the previous guarded BGE mode with identical rankings. An unsupported admission is any selected search seed before version expansion, even if a later step abstains. The classifier cannot supply a passage or alter ranks. Each question is classified independently. A model or transport error invalidates the run and cannot count as rejection. Keep the mode experimental, even on a passing sample. The two synthetic contracts cannot establish real-world reliability or substitute for review by people.

Explicit exclusions apply first. Accept the leading candidate directly if the contextual gate and clause checker agree. Otherwise Qwen selects one of the retrieved topics or UNSUPPORTED. Score each distinct input once with BGE, retain rankings in memory and release BGE before the classification pass. Record ranking, decision and classifier call times separately. These are stage measurements, not end-to-end service times.
