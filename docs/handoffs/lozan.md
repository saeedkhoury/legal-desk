# Lozan Amer · Public sources, MCP and acceptance tests

[Shared workflow](../../HANDOFF.md) · [Team plan §5.2](../company/02-team-plan.md) · [Acceptance matrix](../company/01-traceability.md)

**Current task · L0 / T-30a · Research only.** No code, ingestion or push now. Saeed needs the source sheet before finalizing the specification.

## Do now

1. Open both candidates. Have Lozan personally verify the links and passages. Record the actual access date, publisher, page title, URL, section, passage boundary and reuse conditions. If copying permission is unclear, supply a link and precise local reconstruction instructions. Never claim a human checked a page until confirmed.
2. Candidate A is [כל־זכות · הודעה מוקדמת להתפטרות](https://www.kolzchut.org.il/he/הודעה_מוקדמת_להתפטרות). Check the first bullet under תהליך מימוש הזכות for written advance notice.
3. Candidate B is [המוסד לביטוח לאומי · סיבות להפסקת עבודה והשפעתן על דמי האבטלה](https://www.btl.gov.il/benefits/Unemployment/Pages/nesibothafsakatavoda.aspx). Locate the dismissal passage on paid statutory notice up to termination. Keep it separate from the case files.
4. Validate AT-6 against the chosen excerpt. Proposed question — האם יש למסור הודעת התפטרות בכתב ומראש? Provide the expected answer, working source URL and precise passage.
5. Validate AT-7 against **every selected passage**. Proposed question — מהו סכום ההחזר החודשי עבור חניה במקום העבודה? Expect NOT_ENOUGH_INFO with zero citations. Replace the question if the collection answers it.
6. Give Saeed one row per source and one per test with the evidence above. List unresolved checks explicitly. Review S1 when Saeed supplies it.

## Next assignments in dependency order

- L1 / T-02 only after S1 on main · Write root plan.md covering data flow, document structure, case filtering, MCP contract, work order and tests for each stage. Tamer reviews. Give everyone the verified one-file planning commit ID once authorized and landed.
- L3a / T-51 after T1 · Prepare labelled cases, negatives and conflict checks for Saeed. L2 / T-20–22 after S2 · Build the single read-only meeting tool, client and external change/reset helper. Verify no meeting differs from service failure.
- L3b / T-50a after T-21, T-22, T-51 and the API stub · Run AT-1–5 with isolated fixtures and actual payload checks. Give Saeed the failures and reproduction steps.
- L4 / T-30–31 · Build the separate public collection and sources.md, then calibrate with T-11. L5 / T-50b and T-63 · Complete all seven tests and citation viewer after their dependencies. Keep live and keyless results separate.
- L6 / T-70–71 · Finalize setup instructions and actual results including failures. Rehearse DS-2, change the meeting and prove the index stayed unchanged.

## Work log · newest first

**19 December · Starting position** — Two candidates and two questions proposed. Human verification and reuse review pending. Next action is opening candidate A. Use the [closing template](../../HANDOFF.md) for each new entry.
