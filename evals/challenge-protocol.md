# T-12 follow-up · paired Hebrew challenge

Keep the original evaluation and all 20 spent holdout rows sealed. Develop using the existing 44 calibration rows only. A fresh Claude Code session independently writes 3 Hebrew questions per signed governing clause and 6 near misses per case from the mock corpus. Lock all 36 rows, candidate and scorer before inspecting the questions. Check labels against the corpus before scoring. Keep every row and report any duplicate wording. This is a synthetic phrasing test on familiar topics. A second human has not checked it.

Compare both versions once on identical questions. Count top-three search seeds after filtering, before expansion to related versions. Any member of the target lineage is relevant. Also report the first governing passage, negatives admitted and lineage completeness. Target at least 22 of 24 answerable, zero negatives admitted, 11/11 lineage groups. Record misses even if the target fails. Do not tune on this challenge. Retain the old holdout result regardless of outcome. A future formal estimate requires new independently human-verified questions.

Use the same MiniLM weights and index. The locked command is `python -m tools.case_comparison challenge`. It refuses to overwrite results. Calibration is repeatable with `python -m tools.case_comparison calibration`.
