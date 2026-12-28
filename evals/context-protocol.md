# T-12 · Final contextual comparison

The [first BGE experiment](bge-result.json) remains archived, with 54/64 after filtering and 4/32 negatives admitted. Do not reuse its prompts for scoring or calibration. This is a second, separate experiment, informed by that failure. No further candidate rounds. All comparisons including misses will be published.

## Method fixed before new questions

The same quantized model scores each selected-case clause preceded by a short Hebrew topic description. An additional case-specific description lists unavailable topics. A separate Claude Code session saw only the synthetic corpus when drafting these descriptions. The integrator has seen earlier challenge rows. Neither descriptions nor the unavailable-topic list are evidence. Reject stale descriptions on source changes.

On the 44 calibration examples, the smallest positive margin over the unavailable-topic score was about 1.0 and the highest negative margin was about −0.5. Require at least +0.25, raw logit at least −4, and a gap of at most 2 from the top clause. Retain explicit exclusions for common unsupported constraints. Return at most three candidates and restore same-case versions only after the gate.

## Sample and decision

Freeze code before another tool-free Claude Code session writes a separate balanced sample of 96 Hebrew questions from the four mock documents alone. Eight per signed governing clause, split across straightforward, paraphrased, practical and indirect wording. Include 16 unsupported requests per case, mixing near misses and unrelated topics. Review against the documents and seal all labels before one run. Do not change labels or prune misses after scoring.

Compare the production default, original BGE and contextual BGE on identical inputs. Use the same metrics and deployment criteria as the [initial protocol](bge-protocol.md), including at least 90% post-filter Hit@3 on fresh answerable questions, no unsupported admissions and complete lineage. Exclude normalized prior wording including the first BGE set and duplicates within this sample from primary metrics. Report full totals too. Preserve the default if any criterion fails. Machine-authored evaluation on familiar topics cannot establish general legal accuracy or satisfy a separate human label review.
