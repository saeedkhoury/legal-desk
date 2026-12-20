# Saeed · Independent prep packet (S6 / T-05 and planning)

[My log](saeed.md) · [Design handoff](../company/03-design/handoff.md) · [Visual spec](../company/03-design/saeed-visual-spec.md) · [Working draft](spec-draft.md) · [Traceability](../company/01-traceability.md) · [Architecture](../company/02-architecture.md)

**20 December 2026 · Working notes for team review.** Tamer and Lozan have yet to review these proposals. T-42 and T-43 stay with Saeed. Section 2 records the draft review. See section 6 for prototype checks and the handoff to Tamer. Section 5 adds a separate browser check and workload calculation. Section 2.2a records the page 1 partial-answer follow-up and section 7 lists the remaining deliverables.

---

## 1. Studio CSS tokens for Tamer (commit 32ccb9c, file unchanged)

**Measurement scope.** Claude inspected the answer screen in Chrome at 1440 × 871 with device pixel ratio 2. Other screen values below come from Studio CSS or earlier design notes and need confirmation at implementation.

### 1.1 Tokens as shipped

| Token | Home (landing) | Case screens | Note |
| --- | --- | --- | --- |
| `--blue` (accent, links, focus) | `#0b54f0` | `#004fbe` | The case override is `body:not(.landing)`. D-3 chose `#0B54F0`. |
| `--ink` | `#181c21` | `#131c2b` | |
| `--muted` | `#596371` | `#394c65` | |
| `--line` | `#dfe1e6` | `#27436330` | |
| `--edge`, `--pane` | `#788391`, `#f6f7f9` | same | |
| `--side` | `clamp(260px,22.22vw,340px)` | same | 320 px at 1440, giving a 302 px sidebar after insets |
| `--pad`, `--unit` | `clamp(30px,3.35vw,55px)`, `clamp(20px,1.68vw,25px)` | same | |

Reference radii: sidebar 34, form 100, send button 63 (circle), source pane 26, dialog 30, tile 18, landing glass 42, case card 20, highlight mark 5. Highlight `#fef8b9`.

### 1.2 Sizes at 1440 for comparison

| Element | Size | Note |
| --- | --- | --- |
| Case question title | 56.16 px | Matches D-1 (about 56). |
| Landing title | 51 px | The visual spec §12 row "Home title 51 px differs" refers to this one, not the case title. |
| Answer question h1 | 40.03 px | |
| Lead (the governing answer) | 31.97 px, weight 750 | |
| Reason / citation link | 26.64 / 26.61 px | |
| Meeting h2 / time | 29.76 / 43.2 px | |
| Composer input | 25.64 px | |
| Nav item / brand | 21.83 px weight 640 / 26.35 px weight 650 | |
| Label | 22.5 px | |

### 1.3 Colours (measured, computed contrast)

| Pair | Ratio | Source |
| --- | --- | --- |
| `#131c2b` on white | 17.09 | computed |
| `#394c65` on white | 8.77 | computed |
| `#004fbe` on white | 7.34 | computed |
| `#0b54f0` on white | 5.93 | computed |
| `#596371` on white | 6.09 | computed |
| Fallback panel `#F6F9FF`: ink / muted / `#004fbe` / border `#40526A` | 16.21 / 8.31 / 6.96 / 7.56 | computed |
| Lead text over the rendered glass background | **16.17 worst case** | measured: text hidden, background pixels sampled in the lead's box, then compared with `rgb(19,28,43)` |
| Current nav label `#003f9f` over its rendered background | **8.06 worst case** | measured the same way |

Not measured: the sidebar body text (the sampled box included the green status dot, so that result is discarded), the nav pill against the sidebar, focus-ring contrast over glass, and any screen other than the answer screen.

### 1.4 Focus (final cascade, measured)

- `button:focus-visible, select:focus-visible`: 3 px solid `var(--blue)`, offset 3 px. Home is `#0B54F0`, case screens `#004FBE`.
- `form:focus-within`: shadow `0 0 0 1.7px #2471dc, 0 0 0 5px #428eff14`. `#portal form:focus-within, .find:focus-within`: 2 px `#1454cd`, offset 2 px.
- **Gap:** `h1:focus, .paper:focus {outline:none}`. Anything that moves focus programmatically to the answer heading or the document page shows no indicator. Either keep focus where the user pressed or add a visible indicator (see 1.7).

### 1.5 Case accent versus home accent (joint decision, pending)

The case screens run darker and bluer than D-3, and the design handoff already lists this as unsettled.
- Keep Studio’s home accent `#0B54F0` and case accent `#004FBE` pending joint review. The case accent measures 7.34:1 on white and 6.96:1 on the fallback panel. Preserve the separate form focus rings in §1.4.
- Check both palettes on the rendered glass before sharing a component across screens.

### 1.6 Hebrew font (joint decision, pending)

**Measured.** The case body stack computes to `-apple-system, "system-ui", Heebo, Arial, sans-serif`. The landing screen uses `Heebo, Arial, sans-serif`. The sidebar brand uses `-apple-system, system-ui, Arial`. The select uses `Arial, Heebo, sans-serif`. The document page uses `Georgia, "Times New Roman", serif` at 28.55 px. Heebo is embedded in the file with its licence.

**Pending.** Check the actual rendered Hebrew font in browser developer tools on both macOS and Windows.

**Proposal for Tamer.** Compare Heebo first against the approved system-first case screen at 1280 × 720 before deciding. Self-host Heebo with its licence, keep `system-ui, Arial, sans-serif` as fallbacks and check that the document serif remains legible.

### 1.7 Live region for the loading-to-answer swap (proposed for Tamer)

The preview has two `role="status"` elements and no `aria-live` for the answer swap.
- Keep one visually hidden `<div role="status" aria-live="polite" aria-atomic="true">` in the DOM from page load, and change only its text. A region created at the moment of change is often not announced.
- Messages, in order: searching ("מחפש בתיק A-101…"), ready (the 45-day answer, the cited source and the meeting date and time, in one sentence), and the missing-versus-failed distinction ("לא נמצא מקור" versus "השירות אינו זמין"). Use `role="alert"` only for a service failure.
- Do not move focus on completion. If Tamer wants focus on the answer, give the target a visible indicator first (1.4).
- Announce the active mode (Evidence-Only or live) when it changes, not on every answer.

### 1.8 D-5 selection bar (finding)

Studio uses a sliding gradient pill and a blue active label at weight 640. Inactive labels use weight 480. The earlier D-5 selection bar is absent. Test the active state with reduced transparency and forced colours. Discuss an underline or bar with Tamer if the selection is hard to distinguish.

### 1.9 Verification status · 20 December

| Check | How | Expected from the CSS | Result |
| --- | --- | --- | --- |
| Reduced motion | DevTools, Rendering, emulate `prefers-reduced-motion: reduce` | No animation, transition or pointer light | Zero active animations and hidden sidebar light. Pointer tracking untested. |
| Reduced transparency | Same panel, `prefers-reduced-transparency: reduce` | Solid `#F6F9FF`, 1 px `#40526A` border, no blur, aurora hidden | ☐ |
| More contrast | Same panel, `prefers-contrast: more` | Same solid fallback | Verified on sidebar and question field |
| Forced colours | Same panel, `forced-colors: active` | Visible focus independent of shadows | Field ring missing. See §6. |
| Keyboard walk | Tab from the page start through every screen | Visible ring on every stop; Enter opens a citation; Escape closes and returns focus | Partial. Input, send, citation and source return checked |
| Screen reader | VoiceOver, Safari or Chrome | Region announces searching, ready, failed | ☐ |
| Browsers and widths | Firefox, Safari, 1024 and 1920 wide | Layout holds | ☐ |
| Projector | The real device | Citation and meeting visible at about 600 px of height | ☐ |

Earlier measurement: answer, citation and meeting were fully visible at 1440×871, 1280×720 and 1280×600 (the composer overhangs by 3 px at 600).

---

## 2. Audit of the working draft (AT-1 to AT-5)

**Sources checked.** The teacher's brief (read from page images, pages 1 to 4, this session), [01-traceability.md](../company/01-traceability.md), [01-prd.md](../company/01-prd.md), [02-architecture.md](../company/02-architecture.md). Line numbers below refer to the draft at commit `e6ca309`. C1–C9 are addressed in the [working draft](spec-draft.md). C10 measurements appear in §6. No approved design file changed.

### 2.1 What agrees

AT-1 to AT-5 align with the first five scenarios in the brief and the traceability rows on questions, values and passage locations (addendum p. 1 §2, contract p. 2 §4, draft p. 2 §4, B-202 p. 1 §4). The `+03:00` offset is right for 12.05.2030 and 14.05.2030 (checked with Python zoneinfo, and it matches the architecture). AT-4 and AT-7 carry NOT_FOUND and NOT_ENOUGH_INFO with no citation, as architecture requires.

### 2.2 Original review and disposition

| # | Line | Correction | Why / reference |
| --- | --- | --- | --- |
| C1 | 4 | Replace the draft note with: Saeed approved the revised design on 19 December and the Studio visual reference on 20 December. Add the instruction to remove the note after review. | The note is stale; the approval trail is in BUILD-STATE.md and the design handoff. |
| C2 | 23 | Add a link to [studio.html](../company/03-design/studio.html) and one clause: original screens for layout, Studio for styling. | Handoff "current visual reference" section. |
| C3 | 6, 10 | Add explicit headings **Problem**, **In scope**, **Out of scope**, **Usage scenarios**. Move the exclusions in line 19 under Out of scope. | Traceability M-18 lists those four sections; today they are implied. |
| C4 | after 15 | Add a mock-data table with the four prescribed passages verbatim and the two meeting fixtures. Verify each against the PDF by eye. | Brief page 2; I read the pages as images, so character-level accuracy is unchecked. |
| C5 | 40 (AT-1) | Add: the addendum amends clause 4; the unsigned draft appears only as an exclusion, never as a source of the answer. | Brief page 2 conflict rule; architecture relations. |
| C6 | 41 (AT-2) | Compare the index fingerprint and `index_builds` in `GET /api/health` before and after the JSON change. Both must remain unchanged. Verify zero ingestion calls separately in the test harness and show a fresh MCP call. | Architecture, index and health endpoint. Traceability M-12. |
| C7 | 42 (AT-3) | Keep the B-202 90-day answer and source. Show `NO_MEETING` without any stale or fabricated appointment. | Brief, pp. 2–3. |
| C8 | 44 (AT-5) | Add: the number 90 is never presented as this case's fact, and the model-bound set contains zero B-202 chunks. | Brief page 3 case-separation test. |
| C9 | 18, 23 | State that the premium interface is a product differentiator, not a brief requirement. | The brief says advanced UI design is not required; the draft should not read as if it were mandatory. |
| C10 | Visual spec §12 | Recheck the landing and case title sizes separately and compare the active navigation indicator with D-5. Keep these as follow-up design questions outside S1. | Sections 1.2 and 1.8. |

### 2.2a Follow-up after the teacher's page 1 partial-answer rule (20 December)

Recorded in the [working draft](spec-draft.md) and the [design handoff](../company/03-design/handoff.md). Nothing here is verified live: **0 of 7 scenarios**, and Studio is simulated only.

- **R1, extra regression (not AT-8):** מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? Both cases: payment missing with no citation, plus the current MCP result. Also checks a changed date, outage with retry, and the meeting kept when the document part is missing.
- **AT-2:** only the external mock changes; a new MCP read; fingerprint and `index_builds` unchanged.
- **AT-5:** nonempty scoped retrieval; read the actual submitted request; retrieved, submitted and excluded kept apart; zero B-202 or public passages.
- **C4 follow-up.** All four draft passages matched the PDF page 2 text after removing whitespace, directional controls and an interleaved table label. Recheck the actual corpus once it exists.
- **R1 preview.** A separate local candidate showed both results in Chrome for A-101 and B-202, including the changed A-101 date, calendar outage and retry. The approved Studio remains unchanged. Tamer's independent review and runtime tests are pending.

### 2.3 Unverified assumptions to keep flagged

- **Sources.** The working draft now omits the unverified access date. Lozan must confirm each page, precise excerpt, actual date and reuse conditions.
- **AT-6.** Check whether the selected passage supports both writing and advance notice. Preserve the source URL and passage identifier.
- **AT-7.** Check the parking question against both complete excerpts. Replace it if either supplies an answer.
- **Hours, freeze, ownership, sender.** The team has not confirmed about 14 hours per person per week, a Wednesday 30 December freeze, T-42 and T-43 transfers or the single sender. The plan keeps them with Saeed.
- **Brief details.** The submission email's address is printed on page 4 of the brief and must not be copied into any repo file.

---

## 3. Fill-in sheets and prompts

### 3.1 L0 source verification (for Lozan to fill; nothing pre-filled)

For each source, open the page in a browser and fill the row. Do not copy a result from this packet.

| Field | Source 1 (Kol Zchut) | Source 2 (BTL) |
| --- | --- | --- |
| Publisher and page title as shown | | |
| URL as opened (copy from the address bar) | | |
| Access date (real day) | | |
| Passage location (heading, bullet number) | | |
| Passage identifier and retrieval steps. Include only material cleared for reuse. | | |
| Reuse terms (page licence or notice) | | |
| Does it exist at the draft's location? (yes / moved / no) | | |

| Test | Question | Expected outcome, written from the verified passages | Passage that supports it | Verified by / date |
| --- | --- | --- | --- | --- |
| AT-6 | האם יש למסור הודעת התפטרות בכתב ומראש? | | | |
| AT-7 | מהו סכום ההחזר החודשי עבור חניה במקום העבודה? | | Check both collected excerpts for support. If neither supports it, expect `NOT_ENOUGH_INFO` and zero citations. | |

Sign-off stays Lozan's. Saeed reconciles it with the draft only after the sheet is returned.

### 3.2 Tamer §5 review checklist

Tamer checks his provisional corpus, which is outside this checkout. Each box is his to tick with evidence.

- ☐ §5 is unused in the A-101 base contract and in the A-101 draft.
- ☐ The draft-only §5 expands to itself alone and returns NOT_FOUND with zero citations.
- ☐ The p. 2 §4 notice clause in the draft is unrenumbered and verbatim.
- ☐ Clause numbering, page markers and document ids match the four prescribed passages.
- ☐ No payment term, extra notice period, meeting date or conflicting amendment exists in any document of either case.
- ☐ Check the six to eight distractor clauses for unintended answers or unrelated clauses sharing a lineage key.
- ☐ The explanation for an unsigned exclusion reads clearly in the Evidence Inspector.
- ☐ Evidence found: file names and line numbers recorded in his own log.

### 3.3 Coordination prompts (drafts, not sent)

Saeed sends these himself. Each asks for a written answer and records nothing as agreed until it comes back.

- **Hours and freeze.** “How many hours can you commit between today and 29 December? Which days are you away, what have you finished, and how much work remains? Can we freeze on 30 December?”
- **Ownership.** "Do you agree to take T-42 (Lozan) and T-43 (Tamer)? Until you confirm, both stay with Saeed."
- **Sender.** "Who sends the single submission email on Monday 4 January? That person also checks that the repository link opens without an access request."
- **Design points (Tamer).** “Please review the home and case accents, compare Heebo first with the current font stack, and recommend the announcement pattern in §1.7. Please include your §5 check.”

---

## 4. Blockers and next actions

| Owner | Blocker | Next |
| --- | --- | --- |
| Lozan | L0 is pending. | Fill 3.1 and return the verified links, passages, reuse notes and expected AT-6 and AT-7 outcomes to Saeed. |
| Tamer | Follow-up and §5 check pending. | Work through 3.2 and the three design points; decide the live-region pattern. |
| Saeed | Only verified L0 blocks S1. | Reconcile AT-6 and AT-7, use the updated draft, prepare root `spec.md` with root-relative links, and have Lozan read the exact draft before a separate one-file commit. Keep C10 with Tamer. |

## 5. Saeed’s cross-check · 20 December 2026

**Scheduling.** The [engineering plan, §1](../company/02-plan.md) uses the earlier split. Applying the [shared UI assignments](../company/02-team-plan.md) moves two hours for T-05 and one for T-60 to Saeed. These are original pre-freeze Core estimates, **before subtracting completed work**.

| Scenario | Saeed | Lozan | Tamer | Total |
| --- | ---: | ---: | ---: | ---: |
| Current assignments | 31 h | 22 h | 19 h | 72 h |
| Only if Lozan takes T-42 and Tamer takes T-43 | 27.5 h | 24.5 h | 20 h | 72 h |

At the proposed 24 h each over 18–29 December, even the transfer scenario puts Saeed 3.5 h over and Lozan 0.5 h over. Before choosing a freeze, each person should subtract finished tasks, re-estimate partial tasks and compare remaining work with actual available hours from today. No transfer or freeze change is confirmed.

**Studio only, commit `32ccb9c`.** In the in-app browser at a measured 1280 × 720 CSS viewport, the A-101 combined question showed 45 days, the signed citation and the meeting. Their lower edges were approximately 251, 380 and 571 px. Document width was 1280 px. Enter on the citation opened the highlighted addendum. Escape returned focus to the signed version, then a second Escape returned it to the citation. On solid `#F6F9FF`, the case search ring `#2471DC` calculates to 4.45:1 and the landing form outline `#1454CD` to 6.26:1. These measurements do not establish contrast over every animated background or test a real model or MCP server.

## 6. Browser findings for Tamer

On 20 December 2026, tested the unchanged [Studio preview](../company/03-design/studio.html) served locally in an isolated Chrome 159 context. These are simulated UI checks. No live model, case index or MCP server was exercised.

| Check | Observation | Next action |
| --- | --- | --- |
| **High priority** · 1280 × 720, forced colours active | Tab to the A-101 question input. It matches `:focus-visible`, but the input and form have no outline. The form has no visible border or shadow. Tab again and Send has a 3 px outline. | Saeed tested a separate local candidate outside Git. The approved `studio.html` is byte-identical and still shows this issue. Recheck open; Tamer to retest in T3. |
| Result heading | The B-202 answer moves focus to the heading with no outline. | Tamer to choose between retaining focus with a persistent status announcement or moving focus with a visible indicator. Avoid duplicate announcements. |
| Reduced motion | The active animation count dropped from one to zero. The sidebar light pseudo-element was hidden. | Check pointer movement and transitions on hardware. |
| More contrast | Both sidebar and question field computed to solid #F6F9FF with #40526A borders and no backdrop filter. The background wall was hidden. | Check reduced transparency independently. |
| C10 · 1440 × 900 | Landing heading 51 px. Case question heading 56.16 px. Active navigation label #003F9F at weight 640, other labels #101E32 at 480. Studio uses a sliding pill in place of the earlier bar. | Keep measurements distinct. Tamer to assess the selection cue under forced colours before changing D-5. |
| Switch during loading | Submitted the combined question in A-101 and immediately selected B-202. B-202 remained empty after the simulated delay. Asking again showed 90 days, p. 1 §4 and no meeting. | Repeat after integration with actual out-of-order responses, including A → B → A. |
| Inspector and public scope | B-202 Inspector identified one simulated passage and one highlight. Switching to public mode removed the mark and displayed the pending source state. | Verify the real submitted list against the captured request after integration. |
| Local preview asset | The local server returned 404 for the default favicon. The Studio page loaded successfully. | Include an application icon in the future shell if desired. |

**Tested proposal for the forced-colours issue.** A temporary style in the isolated tab restored a solid 3 px system-colour outline with a 3 px offset. With forced colours off, the form's computed outline was unchanged. The temporary rule was removed. The approved file hash is unchanged.

```css
@media (forced-colors: active) {
  main form:focus-within {
    outline: 3px solid Highlight;
    outline-offset: 3px;
  }
}
```

**Message for Tamer**

> I reproduced a missing keyboard focus ring on the A-101 question field at 1280 × 720 with forced colours enabled. A temporary system-colour outline restored it. Please check this during your T2 review and tell me how you’d handle focus and announcements when an answer arrives. Please include your §5 evidence and flag anything you couldn't verify. No need to edit the preview.

**Once L0 arrives**, compare both rows in §3.1 with the proposed questions and record any changes to wording or scope. Resolve missing or unsupported evidence before creating the root copy. Ask Lozan to review the exact text and record the reviewed revision. Keep this packet and the personal log out of the S1 commit.

## 7. Remaining deliverables checklist

Due 5 January 2027 (aim for 4 January). Nothing below is confirmed done. Tick only with evidence, and keep keys, private material and the submission address out of the repo.

- ☐ L0 verified by Lozan (links, passages, dates, reuse notes, AT-6 and AT-7 outcomes), then S1 and L1 as separate single-file commits
- ☐ Root `spec.md` and `plan.md`, each read by the next owner
- ☐ Root `README.md` with setup, tested from a clean clone
- ☐ `sources.md` and `test-results.md`, with failures recorded, R1 labelled extra
- ☐ Source code and mock files (meeting fixtures only in the mock service)
- ☐ Run AT-1 to AT-7 in live mode. Report keyless checks separately. The team targets three consecutive successful runs.
- ☐ Rehearsal of AT-1, AT-2 and AT-5, and the three demo segments
- ☐ Confirm one sender and recheck anonymous repository access. Send one email with all full names and one repository link using the subject on page 4. No ZIP or code attachments.
- ☐ Open team decisions answered: hours, 30 December freeze, T-42 and T-43
