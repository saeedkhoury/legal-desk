# Legal Desk · UI review · T-05

[Open the original gallery](original/index.html) · [Return your review](../../../START-HERE.md)

Saeed identified a mismatch in the latest preview. Use these three original images for visual decisions. Earlier editorial mockups and measurements are retired. The dark gallery and thumbnails are presentation controls. The app starts at the white surface.

| Screen | Preserve | Review before implementation |
| --- | --- | --- |
| [Question](original/01-question.png) | Pale right sidebar, layers mark, visible A-101 selector, three destinations, bottom mode label, generous white space, two prompt rows and blue submit arrow | Keep free text and the combined demo question available. Changing case or switching to public clears the old result. |
| [Answer](original/02-answer.png) | Bold 45 days, signed addendum citation, comparison link, divider and independent MCP meeting, bottom composer | Keep both facts and the citation visible at 1280 × 720 and 1440 × 900. Provide a separate link to the exact model evidence. Re-query after a fixture change. |
| [Comparison](original/03-comparison.png) | Right-hand version list and left-hand source pane, blue selection, yellow passage highlight | Cite addendum p. 1 §2, original p. 2 §4 and draft p. 2 §4. Distinguish 45 effective, 30 replaced and 60 unsigned using words. Return focus to the originating link. |

## Proposed styling for Saeed

Use a Hebrew system sans stack with Arial fallback. Start with 32 px question heading, 20 px answer and 16 px controls. Try white canvas, #191C22 text, #596371 secondary text, #065FCE actions, #EFF4FB sidebar and #FFF1AD for quoted text. Use 8 px spacing increments, 12 px field corners and a 2 px focus ring with an offset. These are starting values. Verify contrast, wrapping, keyboard focus and browser zoom in the build.

## Decisions for Saeed and Tamer

**19 December 2026 · Saeed selected the exact three original screens.** Preserve the pictured layout, typography, proportions, icons and interaction hierarchy. The numeric styling suggestions above are estimates. Compare future renders side by side against the originals at the same width. Use functional controls and real case data. Never embed a screenshot as the working app.

Use these defaults for review. Tamer should identify accessibility or course conflicts and explain the smallest necessary adjustment.

1. Keep the two original shortcuts and put the combined question in the demo script.
2. Use the comparison split view for versions and a separate evidence action for model passages.
3. Standardize the public icon on the globe from the question screen and use text next to every status.
4. At narrow widths, let the sidebar collapse and the source pane open full width with a labelled return button.

## Details resolved for implementation

Use the Question screen globe and case-selector chevrons throughout. Keep sample labels in the gallery frame. Use the course passages verbatim in the build, including the amendment to clause 4. The highlighted mock sentence is illustrative. Derive live status from the API.

Make the answer’s evidence attribution a keyboard-accessible action labelled בדיקת מקורות. Open a separate inspector using the comparison layout. List the exact passages sent to the model in payload order on the right. Select one to read it on the left. Include case or public scope, document, version, signing status, page, clause, score and payload match. When generation was skipped, distinguish retrieved evidence from anything actually sent. Escape or חזרה לתשובה restores focus. Keep the comparison link dedicated to the three versions.

On a short desktop viewport prioritize the answer, citation and meeting. Allow the composer to scroll into view without covering the meeting. Check the built version at both target sizes and with browser controls visible.

## Unpictured states

Tamer should outline loading, retry, missing evidence, no meeting, MCP unavailable, B-202, public results and Evidence-Only. Preserve valid document results on tool failure. Never show a live badge based on a screenshot or show a previous case while waiting. Isolate identifiers and dates in LTR spans. Test Tab, Enter, Escape, visible focus and return after implementation.

These are static references. Mock text, sample dates, icons and mode labels illustrate layout. Use the [acceptance matrix](../01-traceability.md) and verified fixtures for content. Prior keyboard and layout results do not transfer. Saeed’s visual direction is settled. Joint interaction review remains open.
