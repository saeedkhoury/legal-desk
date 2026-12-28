# Hebrew field routing audit

On fresh Hebrew wording, field routing retained 32/38 relevant results for A-101 and 34/38 for B-202. It admitted 3/43 unsupported requests. This missed the combined target.

| Mode | Case | Raw Hit@3 | Filtered Hit@3 | Correct leading source | Unsupported admitted |
|---|---|---|---|---|---|
| Guarded BGE | A-101 | 38/38 | 32/38 | 32/38 | 2/20 |
| Guarded BGE | B-202 | 38/38 | 33/38 | 33/38 | 3/23 |
| Field routing | A-101 | 38/38 | 32/38 | 32/38 | 0/20 |
| Field routing | B-202 | 38/38 | 34/38 | 34/38 | 3/23 |

Across fresh questions the filter retained 66/76. Including repeats it retained 70/80 and admitted 3/48. Lineage passed 11/11. See [raw results](fields-result.json).

### Unsupported questions admitted

- B-202 · line 107 · אילו פרטים על הלקוח חובה למלא בדוח הטיפול?
- B-202 · line 113 · מה יקרה לי אם בטעות נתתי גישה לרשומות למישהו שלא הוסמך?
- B-202 · line 128 · כמה זמן הפסקת הצהריים, והאם היא על חשבון המעסיק?

## Method and limitations

The mode maps Hebrew requests to the kinds of facts in these two synthetic cases. It keeps only the highest matching candidate within the three results already ranked by BGE, then resolves related versions. It uses neither Ollama nor an answer model for this decision. It can miss indirect requests, confuse context with intent or accept a question that mentions the right subject while asking for a missing detail. Keep the default for general use.

Commit ff16717 froze the [code](fields-lock.json) and [protocol](fields-protocol.md). A tool-free Claude Code session received the synthetic contracts and writing instructions. After AI label checks against the clauses, commit 73a15fd sealed the [128 questions](fields-hebrew.tsv) and [digest](fields-data.sha256) before scoring. Nine normalized case and query overlaps were excluded from the primary analysis. Both methods shared BGE scores. Hit@3 measures relevant search evidence before version expansion. Leading accuracy checks the resolved governing source. Any retained seed for an unsupported question counts as an admission even when generation would abstain.

This was one test of the frozen implementation after several [earlier experiments](semantic-report.md) informed development. Exact wording checks do not remove paraphrases. AI-authored questions about the same small set of clauses are correlated. No independent human adjudication or live answer-quality testing was performed. Do not use historical samples for retuning or claim earlier errors individually fixed. The next check should use independently authored and labeled Hebrew questions.
