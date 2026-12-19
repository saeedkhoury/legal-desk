# Legal Desk · Saeed's visual spec (S6 / T-05)

**Status:** draft for review by Saeed and Tamer · 19 December 2026 · docs-only, nothing implemented.
**Basis:** the three original screens in [original/](original/) and the current [design handoff](handoff.md). The retired editorial mockups, CSS and fonts are not used anywhere in this document.
**Owner:** Saeed leads visual direction, Hebrew typography, layout, tokens and CSS. Tamer leads React behaviour, keyboard, accessibility and integration. Neither has signed this off.

## How to read the numbers

| Label | Meaning |
| --- | --- |
| **Measured** | Read from the PNG pixels with a script (edges, bounding boxes, median colours). Unit is *reference px* unless marked CSS. |
| **Derived** | Arithmetic on measured values, for example converting reference px to CSS px. |
| **Estimated** | A judgement from glyph heights or from looking at the image. Treat as ±15 % until an overlay confirms it. |
| **Proposed** | Not in any reference. A decision for Saeed and Tamer. |

Fingerprints of the references (first 16 hex of SHA-256): 01-question `a9c9ac55b97a7e97`, 02-answer `93b84d61e8397074`, 03-comparison `e90ef8e2717d1a7f`. If a PNG changes, re-measure.

## 1. Reference dimensions and proportions

- **Canvas (measured):** all three PNGs are 1586 × 992, 8-bit RGB. The ratio is 1.599, which is 16:10.
- **Scale (derived):** 1586 ÷ 1440 = 1.1014 and 992 ÷ 900 = 1.1022. So each reference is a **1440 × 900 design drawn at ×1.10**. To get CSS px at 1440 × 900, divide reference px by **1.10**. All CSS values below use that conversion.
- **Orientation (measured):** the sidebar is on the **right**. Content is a single column to its left. The whole canvas is RTL.
- **Canvas colour (measured):** `#fefefe`, effectively white. Use `#FFFFFF`.

| Region | 01 question | 02 answer | 03 comparison | Basis |
| --- | --- | --- | --- | --- |
| Sidebar left edge, x | 1238 | 1230 | 1232 | measured |
| Sidebar width | ≈ 348 | ≈ 356 | ≈ 354 (≈ 22 % of canvas) | measured |
| Sidebar width in CSS at 1440 | ≈ 316 | ≈ 323 | ≈ 322 → **use 320** | derived |
| Sidebar inset from canvas edge | right ≈ 5, top ≈ 5, bottom ≈ 6 | same | same | measured (bbox 5…986) |
| Content column | x 78 → 1188 (1111 wide) | x 91 → 1165 (1075 wide) | x 30 → 1206 (split view) | measured |
| Content column in CSS | ≈ 1009 wide | ≈ 976 wide | n/a | derived |
| Gap from content to sidebar | ≈ 50 | ≈ 65 | ≈ 26 | measured |

**Drift between the references (measured).** The three screens were not drawn from one grid. The sidebar edge moves by 8 px, the top-bar text sits at vertical centres 42, 48 and 37, and the column width differs by 36 px. Do not copy any single screen's pixel position as a rule. Use the recommended CSS values in this document, which sit at the middle of the measured spread.

**Recommended frame (proposed, from the above):** sidebar 320 px, floating panel inset 6 px from the window edge, corner radius 32 px (estimated from the curve), column `max-width` 1010 px with 48 px inline padding, centred in the remaining space.

## 2. Type scale

Hebrew has almost no descenders, so band height ≈ the ascender-to-baseline of ל. Sizes below are **estimated** from the measured band heights (reference px) divided by 1.10. Confidence is ±15 %.

| Role | Where | Band (ref px, measured) | Size at 1440 (estimated) | Weight | Colour (measured) |
| --- | --- | --- | --- | --- | --- |
| Screen title | 01 "שאלה חדשה" | 49 | **≈ 56** (52–60) | 700 | `#1b2026` |
| Question heading | 02 "מהי תקופת…" | 44 | **≈ 40** | 600–700 | `#181a1c` |
| Comparison title | 03 "השוואת גרסאות" | ≈ 40 | **≈ 40** | 700 | `#1c2126` |
| Answer sentence | 02 "תקופת ההודעה… 45 ימים." and the override line | 36 | **≈ 32** | 400, **700 for "45 ימים"** | `#181a1c` |
| Meeting date and time | 02 "10:00  12.05.2030" | 34 (digits only) | **≈ 43** | 500 | `#141618` |
| Subtitle and secondary | 01 "3 מסמכים בתיק A-101", 03 "תקופת ההודעה המוקדמת" | 32 | **≈ 28** | 400 | `#72777d` / `#6d6e71` |
| Prompt row, link, version name | 01 rows, 02 citation and compare links | ≈ 30 | **≈ 27** | 400 (links 500) | `#1b2026` / link `#1156f0` |
| Label | 02 "תשובה מבוססת מקורות" | 24 | **≈ 22** | 400 | `#686767` |
| Caption | 02 "שעון ישראל · MCP" | 27 | **≈ 24** | 400 | `#777879` |
| Sidebar nav label | all | ≈ 28 | **≈ 24** | 400 | `#1b2026`, active `#0b54f0` |
| Status label | "מצב חי" | 17 (letters only) | **≈ 22** | 400 | `#1b2026` |

**Finding to resolve.** The handoff proposes 32 px for the question heading, 20 px for the answer and 16 px for controls. The references are clearly **larger**: the answer line is about 32 px and the date about 43 px. The references match the "large readable Hebrew" and projector decision, so I recommend adopting the table above and retiring the 32 / 20 / 16 proposal. **Needs Saeed's decision (D-1).**

- **Line height (derived):** answer lines are 64 reference px apart for a 36 px band, so line pitch ≈ 58 CSS for ≈ 32 CSS type. That is **line-height ≈ 1.8**. Use 1.8 for the answer, 1.4 for headings, 1.5 elsewhere.
- **Typeface (not determinable from the PNGs).** The Latin and Hebrew glyph shapes look like a neutral humanist sans, close to the system UI face. Proposed: Hebrew-capable system sans stack with Arial fallback, as in the handoff, so no font file ships. A real Hebrew face with weights 400, 500, 700 should be tested for the "45" and the digits. **D-2.**
- **Numerals:** tabular figures for all dates, times and day counts so "45", "30" and "60" align in the version list.

## 3. Spacing and rhythm

Vertical positions in 02 (measured, reference px) and their CSS equivalents (derived):

| Step | Top → bottom (ref) | Gap to next (ref) | Gap in CSS |
| --- | --- | --- | --- |
| Top bar text | 30 → 67 | 81 | 74 |
| Question heading | 148 → 191 | 48 | 44 |
| Label "תשובה מבוססת מקורות" | 239 → 262 | 39 | 35 |
| Answer line 1 | 301 → 336 | 29 | 26 |
| Answer line 2 | 365 → 401 | 38 | 35 |
| Citation link | 439 → 474 | 36 | 33 |
| "השוואת גרסאות" link | 510 → 531 | 69 | 63 |
| Divider (1 px, `#dbdde1`) | 600 | 44 | 40 |
| Meeting label with icon | 644 → 684 | 28 | 25 |
| Date and time | 712 → 745 | 23 | 21 |
| Caption | 768 → 796 | 69 | 63 |
| Composer | 865 → 947 | — | bottom margin ≈ 41 |

**Spacing tokens (proposed, fitted to the measured gaps):** 4 · 8 · 12 · 16 · 24 · 32 · 40 · 48 · 64 px. Block gaps use 24 / 32 / 40 / 64. The 8 px rhythm in the handoff is kept, with a 4 px half-step for icon alignment.

**Screen 01 composition (measured).** Title top 284, subtitle bottom 398, input 444 → 560, first row divider 714, second divider 813. The whole group sits low-centre (it spans 284 → 815, centre 550 of 992). Row pitch is 97–99 reference px, so **≈ 89 CSS px** per prompt row.

## 4. Colour

All measured values are medians of the pixels in the named region.

| Token (proposed name) | Measured | Recommended | Contrast (computed) |
| --- | --- | --- | --- |
| `--canvas` | `#fefefe` | `#FFFFFF` | — |
| `--ink` (headings, body) | `#101419`–`#181a1c` | `#181A1C` | 17.5 : 1 on white |
| `--ink-secondary` | `#686767`, `#6d6e71`, `#72777d` | `#596371` | 6.1 : 1 on white, 5.5 : 1 on sidebar |
| `--ink-placeholder` | `#7c8086` | **`#6B7280`** | measured value is **3.97 : 1, fails AA**; the fix is 4.8 : 1 |
| `--accent` (links, focus, selected) | `#0b54f0`, `#1156f0` (links); `#1777fb`, `#1055f1` (send disc) | `#0B54F0` | 5.9 : 1 on white, 4.8 : 1 on active pill |
| `--accent-fill` (send disc) | `#1777fb` (01), `#1055f1` (02) | `#1055F1` | white on it 5.9 : 1; the 01 value is only 4.1 : 1 |
| `--sidebar` | 01 `#f5f7fb` → `#f2f5fa` → `#f0f3f9`; 02 `#edf1f9` → `#e8f0fb` → `#f5f8fe` | `#EFF4FB` flat | ink on it 14.8 : 1 |
| `--nav-active-fill` | `#dbe8fd` | `#DBE8FD` | accent on it 4.8 : 1 |
| `--row-selected-fill` (03) | `#e4effe` | `#E4EFFE` | accent on it 5.1 : 1 |
| `--pane` (source pane, 03) | `#f6f7f9` | `#F6F7F9` | — |
| `--divider` | `#dbdde1`, `#dfe1e6`, `#e5e7e9` | `#DFE1E6` hairlines | decorative |
| `--highlight` (selected evidence only) | `#fef8b9` | `#FEF8B9` | ink on it 16 : 1 |
| `--status-live` | `#57bb36`, `#3bb630`, `#119f2f` | `#128A2E` (darker) | the reference greens are **2.5–3.5 : 1** on white; a dot is a non-text indicator but must also carry the text label |

**Findings.**
- The handoff's proposed `#065FCE` (5.9 : 1) is a valid accent but darker than every measured blue. The measured links sit at `#0b54f0`–`#1156f0`. I recommend `#0B54F0` (measured, same contrast). **D-3.**
- The handoff's highlight `#FFF1AD` is more saturated than the measured `#fef8b9`. The reference is calmer; keep `#FEF8B9`. Yellow is used **only** on selected evidence, as decided.
- The reference placeholder grey fails AA. This is a deliberate deviation from the picture, and the deviation is required, not optional.
- The sidebar in 02 is bluer than in 01 and 03 (drift). Use one flat colour.

## 5. RTL and numeric alignment

- `<html lang="he" dir="rtl">`. Logical properties throughout (`margin-inline`, `padding-inline`, `inset-inline`), no hard-coded left or right.
- **Isolate every Latin or numeric run** so punctuation does not jump: wrap "A-101", "B-202", "12.05.2030", "10:00", "45", "30", "60" and "MCP" in `<bdi>` or `unicode-bidi: isolate` with `direction: ltr`.
- **Meeting line (02).** Reading order is date first, then time. Visually the date sits at the right and the time to its left, about 40 reference px (≈ 36 CSS px) apart. Keep the date and time in one flex row with a fixed gap so a changed time (14.05.2030 11:30) does not reflow the block.
- **Caption (02).** Logical text is "שעון ישראל · MCP". It displays Hebrew at the right, the dot, then MCP at the left.
- **Citation line (02).** "תוספת חתומה · עמוד 1 · סעיף 2": the digits 1 and 2 are isolated LTR runs inside the RTL line. The document icon sits at the start (right).
- **Version list (03).** Names are at the right, the day count below each name, and the status at the left end of the row. Numerals are tabular so "45 / 30 / 60" align at the same inline end.
- **Chevrons.** In RTL a forward affordance points **left** (02's "השוואת גרסאות ‹"), and a back affordance points **right** (03's "חזרה לתשובה ›"). The prompt rows in 01 show ">" (pointing right, backward in RTL), which contradicts that. Recommend mirroring them to "‹". **Needs Saeed's decision (D-4).** Decision already recorded: use the Question screen's case-selector «, on every screen.
- **Icons that carry direction must mirror;** the globe, folder, document and calendar do not.

## 6. Components and states

States marked *proposed* are not in any reference.

| Component | Default | Hover | Focus-visible | Active / selected | Disabled / loading / error |
| --- | --- | --- | --- | --- | --- |
| **Sidebar panel** | `#EFF4FB`, radius 32, soft shadow, 320 wide | — | — | — | Collapses below 1024 px (proposed) |
| **Case selector** (A-101 ▾ «) | white pill, 1 px `#DFE1E6`, folder icon at start, « at the end | `#F6F7F9` fill | 3 px ring | — | B-202 listed second (unpictured) |
| **Nav item** | transparent, ink 24 px | `#E8F0FB` | 3 px ring | `#DBE8FD` fill, `aria-current="page"`, label and icon `#0B54F0` (as in 03; 01 and 02 show dark text, **D-5**) | "מידע ציבורי" always enabled, uses the **globe** icon on every screen |
| **Live status** | dot plus text, API-driven | — | — | `LIVE` "מצב חי" green; `EVIDENCE_ONLY` "ללא מודל" neutral (proposed); never a colour-only signal | `LLM_UNAVAILABLE` banner above the composer (proposed) |
| **Top bar** | "תיק A-101", 1 px hairline, panel toggle icon | toggle `#F6F7F9` | ring | — | Order from the start: icon, hairline, label (01 and 03 agree; 02 reverses it) |
| **Question input** (01) | white, **2 px `#0B54F0`** border as drawn (this is the focused look), radius 24, 106 high, send disc 58 at the end | — | the drawn border; keep a second outer ring for projector | — | Unfocused border `#C8CCD0` 1 px (proposed). Empty: send disc `#C5D3F5` and `aria-disabled` |
| **Send disc** | filled `#1055F1`, white arrow, 58 (01) / 48 (02) | `#0B3FC4` | 3 px ring with 2 px white gap | pressed `#0A37AA` | Loading: spinner replaces the arrow, input read-only. Error: inline Hebrew message below the field, input keeps the text |
| **Prompt row** (2 shortcuts) | 89 high, 1 px bottom divider, icon at start (document / calendar), text 27, chevron at the end | `#F6F8FD` | ring inside the row | pressed `#EEF3FC` | Activating sends that single question. The combined demo question is **typed as free text** (decision) |
| **Composer** (02) | white, shadow only, radius ≈ 30, 74 high, placeholder "שאלה חדשה" | — | ring | — | Same as the question input |
| **Answer block** | label, governing sentence (45 ימים bold), override sentence, then links | — | links ring | — | `NOT_FOUND` / `NOT_ENOUGH_INFO`: statement in place of the sentences, **zero** citation links |
| **Citation link** | `#0B54F0` 27 px, doc icon, "תוספת חתומה · עמוד 1 · סעיף 2" | underline | ring | opens source passage | Missing source never renders as a link |
| **Version-compare link** | "השוואת גרסאות ‹", same style | underline | ring | opens 03 | — |
| **"בדיקת מקורות" action** (proposed placement) | text button at the end of the label row, magnifier icon | underline | ring | opens the Inspector (section 7) | Hidden when no evidence exists |
| **Meeting block** | divider above, calendar icon plus "הפגישה הבאה", date and time 43, caption 24 | — | — | — | `NO_MEETING`: "אין פגישה מתוכננת"; `UNAVAILABLE`: "מערכת הפגישות אינה זמינה כרגע" plus a retry button; loading: two skeleton bars of the same size so the layout does not jump |
| **Version row** (03) | 123–131 high, 1 px bottom rule `#E5E7E9` | `#F6F8FD` | ring | selected: `#E4EFFE` fill, radius ≈ 20; status "בתוקף ✓" in accent | statuses "הוחלף ↻" and "לא חתומה" in `--ink-secondary` with an icon so they are not colour-only |
| **Source pane** (03) | `#F6F7F9` panel (600 × 743 ref, ≈ 545 × 675 CSS), white page 550 × 593 ref inside, header with × at the start | × `#E8EAEE` | × has a ring and returns focus | highlight `#FEF8B9` on the exact passage, three rounded line boxes | Pane scrolls to the highlight on open |

**Focus ring (proposed, applies everywhere).** 3 px `#0B54F0` with a 2 px white gap, visible on white, on the pale sidebar and on blue fills. Never removed. Returns focus to the opening control on close, as decided.

## 7. Evidence Inspector (separate page, proposed layout)

Opens from the answer's evidence attribution, uses the **03 comparison layout**, and is a separate screen from version comparison. It shows exactly what was sent to the model, in payload order.

**Regions (RTL, so the list is at the start / right):**

```
┌─ top bar: [⌑] │ תיק A-101 ───────────────────────────────────────────┐
│  ‹ חזרה לתשובה                                                          │
│                                                                          │
│   ┌── פאנל קטע נבחר (left, ≈ 51 %) ──┐   ┌── רשימת קטעים (right, ≈ 49 %) ──┐
│   │ ×    תוספת חתומה                 │   │  בדיקת מקורות                      │
│   │      עמוד 1 · סעיף 2             │   │  4 קטעים · נשלחו למודל             │
│   │ ┌───────────────────────────┐    │   │  ✓ התאמה מלאה למטען               │
│   │ │  תוספת להסכם              │    │   │ ┌───────────────────────────────┐ │
│   │ │  ░░ הטקסט המסומן ░░        │    │   │ │ 1  תוספת חתומה       נשלח     │ │
│   │ └───────────────────────────┘    │   │ │    עמוד 1 · סעיף 2 · ציון 0.91│ │
│   │  היקף: תיק A-101                 │   │ ├───────────────────────────────┤ │
│   │  גרסה: חתומה · בתוקף              │   │ │ 2  חוזה מקורי        נשלח     │ │
│   │  ציון שליפה: 0.91                 │   │ │ 3  טיוטה (לא חתומה)  נשלח     │ │
│   │  התאמה למטען: זהה ✓               │   │ └───────────────────────────────┘ │
│   │  ▸ פרטים טכניים                   │   │                                    │
│   └──────────────────────────────────┘   └────────────────────────────────────┘
└──────────────────────────────────────────────────────────────────────────┘
```

The sketch is illustrative: scores, counts and the chunk list are sample values, and the bidi rendering of a code block may mirror some lines.

- **Left pane (selected chunk):** document title, "עמוד · סעיף", the passage with `--highlight` on the selected sentence, then a metadata list: **scope** (case or public), **document**, **version**, **signing status**, **retrieval score**, **payload match** ("זהה למה שנשלח"). Raw chunk ids and hashes sit behind a collapsed "פרטים טכניים" disclosure, **not** in the reading flow.
- **Right list:** one row per chunk in the exact order sent. Selected row `#E4EFFE`. Each row shows document, page and clause, status chip, and score, with a clear "נשלח" or "לא נשלח" marker.
- **Summary line:** counts, and one sentence stating whether the payload matches.
- **Evidence-Only mode (no model):** the summary reads "לא נוצרה תשובה — מוצגים קטעים שנשלפו" and the chunk markers read "נשלף" and not "נשלח". Retrieved is never presented as sent.
- **Empty (`NOT_FOUND`):** "לא נמצאו קטעים מתאימים בתיק A-101", with no list.
- **Keyboard:** Tab reaches the list, Arrow keys move the selection, Enter opens a chunk, **Escape or "חזרה לתשובה" closes and returns focus** to "בדיקת מקורות".
- **Narrow width:** sidebar collapses, the pane stacks above the list at full width, and the back button stays labelled.

## 8. Visual acceptance checklist (1280 × 720 and 1440 × 900)

Compare the running screen against the original PNG scaled by ÷1.10, side by side, then tick each item. Positions below are CSS px, **derived** from the measured references.

**At 1440 × 900**
- [ ] Sidebar 320 ± 8 px wide, on the right, floating with radius.
- [ ] The question heading, the "45 ימים" sentence, the override sentence and the citation link are all visible. Citation link bottom ≈ 430 px.
- [ ] "השוואת גרסאות" link bottom ≈ 482 px.
- [ ] Meeting date and time visible, bottom ≈ 676 px. Caption bottom ≈ 723 px.
- [ ] Composer fully visible, 785 → 860 px, not overlapping the caption.
- [ ] No horizontal scroll.

**At 1280 × 720**
- [ ] The reference geometry at 1:1 does **not** fit: the caption bottom (≈ 723 px) and the composer (785 px) fall below the fold. So the compact rules apply.
- [ ] Compact rules (proposed): cut top padding and the larger block gaps (63 → 40, 44 → 32) by about 15 %. Target: citation link bottom ≤ 400, date and time bottom ≤ 610, caption ≤ 650 px. These targets are proposed, not yet checked against a layout.
- [ ] Sidebar narrows to ≥ 280 px, the column stays ≥ 560 px.
- [ ] **Citation and meeting visible without scrolling.**
- [ ] The composer sits in normal flow below the meeting and scrolls into view. It is **not** sticky over the meeting.
- [ ] No horizontal scroll, no clipped Hebrew.

**At both sizes**
- [ ] Yellow appears only on selected evidence.
- [ ] Public information uses the globe icon on every screen. The case selector uses « on every screen.
- [ ] Placeholder text is ≥ 4.5 : 1. All text is ≥ 4.5 : 1 and large text ≥ 3 : 1.
- [ ] Focus ring visible on every interactive element, in tab order, and returned correctly on close.
- [ ] No raw status codes (`FOUND_CONFLICT_RESOLVED`, ids, hashes) in the main reading flow.
- [ ] The mode label is driven by the API status, not hard-coded. The "sample" label lives in the gallery frame only.
- [ ] The passage shown is the teacher's verbatim text, not the screenshot wording (section 9).

## 9. Differences from the screenshots that must not reach the build

1. **Passage wording.** 03 shows "תקופת ההודעה המוקדמת תהיה 45 ימים. במקרה של סתירה תגבר הוראה זו." The prescribed addendum text is "תיקון לסעיף 4 בחוזה: תקופת ההודעה המוקדמת תהיה 45 ימים. במקרה של סתירה, הוראה זו גוברת." Use the prescribed text, verbatim.
2. **Override sentence.** "התוספת החתומה גוברת על סעיף 4 בחוזה המקורי." is rendered by code from the resolver result. It is never model-written.
3. **Live badge.** "מצב חי" and the green dot are layout only. The label and colour come from the real API status.
4. **Icons.** Public information is a bank in 02, an "i" in 03 and a globe in 01. Use the globe. The selector chevron is « in 01 and 03 but » in 02. Use «.
5. **Sample label.** No "sample" strip inside the product.
6. **Unpictured states** are for Tamer's review: loading, retry, missing evidence, no meeting, MCP unavailable, B-202, public results, Evidence-Only. Section 6 gives starting values for them, marked proposed.

## 10. Decisions for Saeed

| # | Decision | Recommendation |
| --- | --- | --- |
| D-1 | Adopt the measured type scale (title ≈ 56, answer ≈ 32, date ≈ 43) and retire 32 / 20 / 16 | Adopt, after one overlay check |
| D-2 | Hebrew typeface | System stack with Arial fallback first. Test one packaged Hebrew face for digits only if the overlay shows mismatch |
| D-3 | Accent `#0B54F0` (measured) in place of `#065FCE` | Adopt `#0B54F0` |
| D-4 | Mirror the 01 prompt-row chevrons from ">" to "‹" | Mirror |
| D-5 | Active nav item: blue label (03) or dark label (01, 02) | Blue label on pale fill |
| D-6 | Placement of "בדיקת מקורות" in the answer label row | End of the label row |

## 11. What is not verified

- No overlay of a built screen against the PNGs has been done, because nothing is built.
- Type sizes are estimated from glyph heights. Fonts, weights and the sidebar corner radius could not be read from the PNGs.
- Hover, focus, pressed, disabled, loading and error states are proposed. None appears in a reference.
- The Evidence Inspector, B-202 view, Evidence-Only view and public results view have no reference screen.
- Real-device checks at 1280 × 720 (browser toolbar height, projector) are still to do. A real 720 px screen leaves about 600 px of viewport.
- Lighthouse, screen-reader and keyboard walks wait for a built page.
- Tamer's review (T2) and Lozan's source verification (L0) are not recorded here and not assumed.
