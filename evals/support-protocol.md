# Per-case clause support · T-12

Compare the guarded mode from PR #23 with the new clause-support check on the same inputs. Prior scored questions are closed. Use the original calibration split and unit tests for development. Freeze the code, corpus, model settings, protocol and scoring before requesting a new set. Seal labels and questions before a single run. Publish both methods regardless of outcome. No tuning on the new results.

## Sample

A separate Claude Code session without tools receives the four synthetic documents and an authoring brief. Request 10 distinct Hebrew questions per signed governing clause, spanning direct, paraphrased, practical and indirect requests. Include 24 unsupported questions per case, 16 close to a clause and eight about other employment topics. Inspect labels before scoring. Keep ambiguous and difficult items. Report full totals and exclude only normalized same-case wording duplicates against previous sets and within the sample for the primary comparison. Require at least 30 fresh supported and 18 fresh unsupported requests per case.

## Decision

For **each** case require filtered Hit@3 of at least 90% and zero unsupported admissions. Count a relevant search seed before version expansion. Any surviving seed for an unsupported request counts as an admission, even if a later stage would abstain. Also report leading governing source accuracy, raw Hit@3, full sample false admissions and lineage integrity. Reuse identical local BGE pair scores across methods. A failure in either case fails the combined target. Machine-authored questions on familiar subjects cannot establish production accuracy or replace independent human checks. Keep the mode optional pending independent validation.
