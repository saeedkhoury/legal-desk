# Legal Desk · UI review · T-05

[Open the original gallery](original/index.html) · [Return your review](../../../START-HERE.md)

Saeed identified a mismatch in the latest preview. Use these three original images for layout, hierarchy and function. For visual styling, the current reference is the [Liquid Glass Studio preview](studio.html) approved on 20 December 2026 (see the section below). Earlier editorial mockups and measurements are retired. The dark gallery and thumbnails are presentation controls. Studio opens in A-101. Use דף הבית to reach case search.

| Screen | Preserve | Review before implementation |
| --- | --- | --- |
| [Question](original/01-question.png) | Pale right sidebar, layers mark, visible A-101 selector, three destinations, bottom mode label, generous white space, two prompt rows and blue submit arrow | Keep free text and the combined demo question available. Changing case or switching to public clears the old result. |
| [Answer](original/02-answer.png) | Bold 45 days, signed addendum citation, comparison link, divider and independent MCP meeting, bottom composer | Keep both facts and the citation visible at 1280 × 720 and 1440 × 900. Provide a separate link to the exact model evidence. Re-query after a fixture change. |
| [Comparison](original/03-comparison.png) | Right-hand version list and left-hand source pane, blue selection, yellow passage highlight | Cite addendum p. 1 §2, original p. 2 §4 and draft p. 2 §4. Distinguish 45 effective, 30 replaced and 60 unsigned using words. Return focus to the originating link. |

## Current visual reference · Liquid Glass Studio (20 December 2026)

Saeed approved the refined **[Liquid Glass Studio preview](studio.html)** on 20 December 2026. It is the current visual reference for surfaces, colour and finish. It is a **simulated design prototype only**. Every document, answer, date and status in it is hard-coded. It calls no model, retrieval, MCP tool or server, and it stores nothing.

**Run it locally.** No install, key or network is needed. From a checkout of `main`, open `docs/company/03-design/studio.html` in Chrome (double-click it, or run `open docs/company/03-design/studio.html` on macOS). To serve it instead, run `python3 -m http.server 8000 --bind 127.0.0.1 --directory docs/company/03-design` and open `http://127.0.0.1:8000/studio.html`. The file opens in case A-101. Press **דף הבית** in the case header to reach the home screen. The file is self-contained. The Heebo font is embedded and its SIL Open Font License 1.1 text is kept inside the file. It is a byte-for-byte copy of the approved preview (SHA-256 `f443bc44bcb782f89597f0a2297fb14fbd53dae81fed5b25abcb7ca76df0a4f3`).

| Area | What the prototype shows |
| --- | --- |
| Home and case search | **דף הבית** with a case search labelled חיפוש לפי מספר תיק. It matches A-101 and B-202 ignoring case, dashes and spaces, shows לא נמצא תיק מתאים when nothing matches, and opens the case on Enter when one match remains. The question field has a source picker (A-101, B-202, מידע ציבורי) and the two shortcuts. Free text works. |
| Sidebar | Fixed to the right, translucent, with the case selector, three destinations (שאלות בתיק, מסמכי התיק, מידע ציבורי) and the mode status at the bottom. It collapses, and below 1024 px it becomes an overlay. |
| Question field | Glass field with a blue send button. The placeholder follows the scope. Input is limited to 500 characters. |
| Answer | 45-day answer, the override sentence, a citation button per source, **השוואת גרסאות**, **בדיקת מקורות** at the end of the label row, and the meeting block with its date and time. |
| Comparison, documents, inspector | Right-hand version list and left-hand source pane with one highlighted passage. The inspector page is separate from the comparison and states that it is a simulation. |
| Demo dialog | **מצב הדגמה** lets a presenter run the combined question, B-202, a missing source, a meeting-date change, a calendar outage and Evidence-Only. These are prototype controls, not product features. |

**Reduced motion, transparency and contrast.** The file declares fallbacks for `prefers-reduced-motion` (animations, transitions and the pointer light are removed), `prefers-reduced-transparency` and `prefers-contrast: more`. The last two replace the glass with solid `#F6F9FF` panels, a 1 px `#40526A` border, no blur and no background wall. Computed contrast on that fallback panel: body text `#131C2B` 16.21:1, muted text `#394C65` 8.31:1, case accent `#004FBE` 6.96:1, border 7.56:1 (non-text needs 3:1). There is no `forced-colors` rule. These fallbacks were read from the CSS and calculated. They were not emulated in a browser.

**What stays.** The three original screens still define the RTL layouts: pale sidebar on the right, question, answer with a separate meeting, and the split comparison. Every functional and accessibility requirement in this handoff stays in force: free text and the combined demo question, a separate MCP meeting, a separate Evidence Inspector, the teacher's exact passages, live status from the API, isolated identifiers and dates, keyboard operation, visible focus and focus return. The spec's proportions, type scale, spacing, RTL and numeric rules still apply.

**What this supersedes.** Only the styling of the surfaces:

| Original three screens | Now |
| --- | --- |
| Flat opaque white canvas and plain pale sidebar fill | Glass sidebar, question field and dialog over a soft gradient. The sidebar has a 34 px radius. The evidence pane keeps the document on white |
| Spec §4 fills, shadows and radii for those panels | Take the values from the prototype. Spec §12 lists them |
| Accent `#0B54F0` everywhere (D-3) | Home keeps `#0B54F0`. Case screens use `#004FBE`. See "To settle" |

The prototype's visible **מצב הדגמה** badge and dialog are prototype controls. In the build the status badge comes from the real API (live or Evidence-Only) and there is no demo dialog.

**Checked in Chrome on 20 December 2026** (the copy in this repository, opened from disk). No console errors. Case search, single-match Enter and the free-text combined question worked. On the answer screen the 45-day answer, the citation and the meeting date and time are all inside the viewport at 1440 × 871, 1280 × 720 and 1280 × 600, with no horizontal overflow. At 1280 × 600 the composer overhangs by 3 px. With real key presses, Enter on the citation opens the comparison with the addendum highlighted once, the first Escape closes the source pane and the second Escape returns to the answer with focus on the citation. Focus ring is a 3 px solid outline.

**To settle (Saeed and Tamer).**
1. **Accent.** D-3 chose `#0B54F0`. The prototype's case screens use `#004FBE` (7.34:1 on white against 5.93:1). Use the approved Studio case accent for links and check focus contrast separately against the rendered surface.
2. **Typeface.** D-2 chose a self-hosted licensed Hebrew sans. The prototype embeds Heebo (OFL), but the case-screen font stack lists the system font first, so Heebo applies only where the system font lacks a glyph. Decide whether the build puts Heebo first.
3. **Live regions.** There is no `aria-live` region for the loading-to-answer swap. Tamer decides the live-region pattern.

**Status.** The approved `studio.html` stays byte-identical (SHA-256 above) and is simulated only. **0 of 7 acceptance scenarios (AT-1 to AT-7) are verified live.** Saeed tested a separate local candidate outside Git for the mixed payment-and-meeting question and for focus under forced colours. It is not the approved copy and nothing here approves it. Runtime checks and Tamer's rechecks stay pending.

**Not verified.** Reduced-motion, reduced-transparency and contrast fallbacks in a browser. Firefox and Safari: the refractive blur is applied only when the user agent contains Chrome. Performance of the blur and displacement effects. Narrow screens below 1024 px (the brief is desktop only). The real Evidence Inspector: the prototype lists three passages without scores, payload match or metadata, so the inspector requirement below stands. The wording of the prototype's passages other than the addendum is not checked against the course brief.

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

Make the answer’s evidence attribution a keyboard-accessible action labelled בדיקת מקורות. Open a separate inspector using the comparison layout. List the exact passages sent to the model in payload order on the right. Select one to read it on the left. Include case or public scope, document, version, signing status, page, clause, score and payload match. Distinguish retrieved passages, submitted passages and exclusions. Explain each exclusion. A draft sent for comparison still appears in the submitted list even though it cannot govern the answer. In a scoped case every submitted passage carries that case ID, and the list is read from the actual request, never from retrieval. When generation was skipped, distinguish retrieved evidence from anything actually sent: zero submitted and no positive verification badge. Escape or חזרה לתשובה restores focus. Keep the comparison link dedicated to the three versions.

On a short desktop viewport prioritize the answer, citation and meeting. Allow the composer to scroll into view without covering the meeting. Check the built version at both target sizes and with browser controls visible.

## Unpictured states

T2 covers loading, retry, missing evidence, no meeting, MCP unavailable, B-202, public results and Evidence-Only. Preserve valid document results on tool failure. Never show a live badge based on a screenshot or show a previous case while waiting. Isolate identifiers and dates in LTR spans. Test Tab, Enter, Escape, visible focus and return after implementation.

These are static references. Mock text, sample dates, icons and mode labels illustrate layout. Use the [acceptance matrix](../01-traceability.md) and verified fixtures for content. Prior keyboard and layout results do not transfer. Saeed’s visual direction is settled. T2 review received. Runtime checks remain open.

## Partial answers (teacher page 1)

Question: מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? This is an extra regression, R1, defined in the [working draft](../../handoffs/spec-draft.md). It is not AT-8.

- **Two independent parts.** The document part and the meeting part each show a result or an explicit missing or failed state. One never hides or replaces the other.
- **Document part missing.** Payment terms are absent from both cases. Show an explicit statement that no source was found (לא נמצא מקור), no invented term and no citation. If the model call was skipped, show zero submitted passages and no verification badge. If the model abstained, keep the actual submitted passages visible and show zero citations.
- **Meeting part, current each time.** A-101 shows the MCP result with Israel time. After only the external mock changes, a repeat shows the new date. B-202 shows an explicit no-meeting state, not an error.
- **Outage.** Show a service error (השירות אינו זמין) with retry and no earlier time. The document part stays. After retry succeeds, show the current result.
- **Both directions.** A tool outage keeps a supported document answer. A missing document part keeps a supported meeting.

Treat these bullets as the requirement. The approved Studio is simulated and unchanged, and the separate local candidate is untracked, so neither proves them.

## Corpus review for T1 and T-11

The four Hebrew excerpts in Tamer’s report match page 2 of the brief. His provisional files were outside this checkout. Verify the actual files before ingestion against [architecture §4.1](../02-architecture.md). Require stable IDs, numeric versions, boolean signed values, explicit amendment targets and same-case draft_of links.

| Starting passage | Expected expansion within the selected case |
| --- | --- |
| A-101 contract p. 2 §4, amendment p. 1 §2 or draft p. 2 §4 | Exactly these three passages. Signed 45 overrides 30. Unsigned 60 is excluded as authority. |
| A-101 original communications §3 | No unrelated training text. |
| A-101 draft training text | Use §5 only after checking it is unused in the base contract and draft. Expand to itself alone, return NOT_FOUND with zero citations and explain the unsigned exclusion. |
| B-202 contract p. 1 §4 | Only B-202 evidence. Return 90 days and show no scheduled meeting on the combined query. |

Keep the required draft notice at p. 2 §4. Never renumber it. Keep all meeting values in the separate MCP fixture.
