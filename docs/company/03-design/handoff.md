# Legal Desk · UI review · T-05

[Open the original gallery](original/index.html) · [Return your review](../../../START-HERE.md)

Saeed identified a mismatch in the latest preview. Use these three original images for visual decisions. Earlier editorial mockups and measurements are retired. The dark gallery and thumbnails are presentation controls. The app starts at the white surface.

| Screen | Preserve | Review before implementation |
| --- | --- | --- |
| [Question](original/01-question.png) | Pale right sidebar, layers mark, visible A-101 selector, three destinations, bottom mode label, generous white space, two prompt rows and blue submit arrow | Keep free text and the combined demo question available. Changing case or switching to public clears the old result. |
| [Answer](original/02-answer.png) | Bold 45 days, signed addendum citation, comparison link, divider and independent MCP meeting, bottom composer | Keep both facts and the citation visible at 1280 × 720 and 1440 × 900. Provide a separate link to the exact model evidence. Re-query after a fixture change. |
| [Comparison](original/03-comparison.png) | Right-hand version list and left-hand source pane, blue selection, yellow passage highlight | Cite addendum p. 1 §2, original p. 2 §4 and draft p. 2 §4. Distinguish 45 effective, 30 replaced and 60 unsigned using words. Return focus to the originating link. |

## Approved visual decisions

Tamer returned T2 against `51bd681`. The [revised visual specification](saeed-visual-spec.md) covers the six design choices, the Hebrew AT-1 answer and the Inspector. The original PNGs stay unchanged. Saeed approved the revised design on 19 December 2026.

| Area | Working choice |
| --- | --- |
| Type | Start at 56 px title, 40 px question, 32 px answer and 43 px meeting at 1440 × 900. Compare a self-hosted Hebrew sans with the originals. |
| Controls | Blue #0B54F0 actions, darker #1055F1 send button, #788391 control outlines, 3 px focus ring with 2 px separation. Keep yellow for the selected passage. |
| Navigation | Mirror the prompt arrows for RTL. Use blue active text, a selection bar and a programmatic current-page label. |
| Evidence | Place בדיקת מקורות at the end of the attribution row. Keep it separate from השוואת גרסאות. Never infer submission from retrieval. |

## Decisions for Saeed and Tamer

**19 December 2026 · Saeed selected the exact three original screens.** Preserve the pictured layout, typography, proportions, icons and interaction hierarchy. The numeric styling suggestions above are estimates. Compare future renders side by side against the originals at the same width. Use functional controls and real case data. Never embed a screenshot as the working app.

Tamer recommends retaining all four interaction choices.

1. Keep the two original shortcuts and put the combined question in the demo script.
2. Use the comparison split view for versions and a separate evidence action for model passages.
3. Standardize the public icon on the globe from the question screen and use text next to every status.
4. At narrow widths, let the sidebar collapse and the source pane open full width with a labelled return button.

## Details resolved for implementation

Use the Question screen globe and case-selector chevrons throughout. Keep sample labels in the gallery frame. Use the course passages verbatim in the build, including the amendment to clause 4. The highlighted mock sentence is illustrative. Derive live status from the API.

Make the answer’s evidence attribution a keyboard-accessible action labelled בדיקת מקורות. Open a separate inspector using the comparison layout. List the exact passages sent to the model in payload order on the right. Select one to read it on the left. Include case or public scope, document, version, signing status, page, clause, score and payload match. When generation was skipped, distinguish retrieved evidence from anything actually sent. Escape or חזרה לתשובה restores focus. Keep the comparison link dedicated to the three versions.

On a short desktop viewport prioritize the answer, citation and meeting. Allow the composer to scroll into view without covering the meeting. Check the built version at both target sizes and with browser controls visible.

## Unpictured states

T2 covers loading, retry, missing evidence, no meeting, MCP unavailable, B-202, public results and Evidence-Only. Preserve valid document results on tool failure. Never show a live badge based on a screenshot or show a previous case while waiting. Isolate identifiers and dates in LTR spans. Test Tab, Enter, Escape, visible focus and return after implementation.

These are static references. Mock text, sample dates, icons and mode labels illustrate layout. Use the [acceptance matrix](../01-traceability.md) and verified fixtures for content. Prior keyboard and layout results do not transfer. Saeed’s visual direction is settled. T2 review received. Runtime checks remain open.

## Corpus review for T1 and T-11

The four Hebrew excerpts in Tamer’s report match page 2 of the brief. His provisional files were outside this checkout. Verify the actual files before ingestion against [architecture §4.1](../02-architecture.md). Require stable IDs, numeric versions, boolean signed values, explicit amendment targets and same-case draft_of links.

| Starting passage | Expected expansion within the selected case |
| --- | --- |
| A-101 contract p. 2 §4, amendment p. 1 §2 or draft p. 2 §4 | Exactly these three passages. Signed 45 overrides 30. Unsigned 60 is excluded as authority. |
| A-101 original communications §3 | No unrelated training text. |
| A-101 draft training text | Use §5 only after checking it is unused in the base contract and draft. Expand to itself alone, return NOT_FOUND with zero citations and explain the unsigned exclusion. |
| B-202 contract p. 1 §4 | Only B-202 evidence. Return 90 days and show no scheduled meeting on the combined query. |

Keep the required draft notice at p. 2 §4. Never renumber it. Keep all meeting values in the separate MCP fixture.
