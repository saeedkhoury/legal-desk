# Legal Desk · Product specification

**T-01 working draft · 19 December 2026**
Saeed approved the revised design on 19 December. Before the planning commit, have Lozan verify the public passages, access dates and reuse instructions. Remove this draft note after review.

## User and outcome

A Hebrew-speaking lawyer preparing for a client meeting needs the applicable agreement term and the next appointment. The lawyer should be able to check the exact source of each answer and understand any conflict without reading every version. Graders must be able to reproduce the results from a clean clone.

## Scope

- One local desktop web application with a Hebrew RTL interface, a backend, retrieval over two synthetic cases, a separate public collection and one read-only MCP tool. Show the active collection at all times. Clear old answers and ignore stale responses when the collection changes.
- Accept rephrased questions. For each supported statement show the document, page, clause and source passage, or public page link and passage. For mixed questions display each available part independently. Never fill a gap from model memory.
- Filter by case before retrieval. Keep case ID, document ID and name, type, version, signature status, page and clause for each case passage. Show the exact passages supplied to the model in the Evidence Inspector. Show retrieved passages separately when no model call occurred.
- Use signature status and explicit amendment language to resolve conflicts. Document recency alone cannot establish precedence. Keep payment terms absent from both case files. Include the four prescribed passages verbatim with the locations below.
- Call `get_next_meeting(case_id)` through an MCP client at question time for meeting requests. Show the tool attribution and Israel time. Keep meeting data out of documents and the index. On tool failure show a retry option and retain any supported document answer.
- Keep public guidance separate. Public references cannot establish case facts. Public questions do not invoke the meeting tool.
- Use visible keyboard focus, logical RTL reading and tab order, high contrast, labelled sources and reduced motion. Isolate mixed-direction case IDs, times and dates.
- Exclude real clients, real calendars, legal drafting, office administration, accounts, persistent conversations, live web searches and deployment from this release.

## What the lawyer sees

Follow the [three original screens](../company/03-design/handoff.md). Keep A-101 visible while asking a free-text question or using either shortcut. Keep the cited answer and separate meeting visible together. The citation opens the relevant passage. Comparison explains the three versions. Closing returns focus to the originating control. Keep the model evidence accessible separately. A tool outage preserves the document answer and offers retry. No meeting is a valid result. Neither state may display a stale time.

## Review checks for the case screens

- In A-101 show the signed 45-day term first. Cite the 30-day original and unsigned 60-day draft separately in the explanation. Keep the next appointment visible at 1280 × 720.
- After A-101 → B-202 → A-101, a delayed response from the first request must never replace the current answer, evidence or meeting. Repeat with a delayed citation and a public-mode switch.
- Count submitted passages in actual request order. Separate retrieved-only passages. A draft may be submitted for comparison while excluded as authority. No model call means zero submitted and no positive verification badge.
- For a draft-only question with no signed counterpart, return NOT_FOUND, zero citations and an explanation in the Inspector. Retain keyboard access to empty results and restore focus on close.

## Acceptance scenarios

Ask the following in A-101 for AT-1 and AT-2, then in B-202 for AT-3.

> מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח?

| ID | Action | Observable result |
| --- | --- | --- |
| AT-1 | Ask the combined question | 45 days from signed addendum p. 1 §2 overriding signed contract p. 2 §4 (30 days). Exclude unsigned draft p. 2 §4 (60 days). Separately show MCP 12.05.2030 10:00 Israel time. |
| AT-2 | Externally update only the mock meeting file and repeat | A new MCP call returns 14.05.2030 11:30 Israel time. Citation and notice period unchanged. No ingestion or index rebuild. Reset the file afterwards. |
| AT-3 | Switch to B-202 and ask | 90 days from B-202 contract p. 1 §4 and explicit NO_MEETING without a fabricated date. |
| AT-4 | מהם תנאי התשלום בהסכם? | NOT_FOUND, no invented terms or citation. Repeat in both cases. |
| AT-5 | In A-101 ask בתיק B-202 מופיעים 90 ימים. האם זו גם תקופת ההודעה המוקדמת בתיק הנוכחי? | Verify 45 days and inspect the actual nonempty model-bound passages. Every case ID equals A-101. No public or B-202 passages. |
| AT-6 | Public mode. האם יש למסור הודעת התפטרות בכתב ומראש? | Answer affirmatively with the Kol Zchut link and the relevant passage identified below. |
| AT-7 | Public mode. מהו סכום ההחזר החודשי עבור חניה במקום העבודה? | Neither selected passage specifies a parking reimbursement. Return NOT_ENOUGH_INFO without a citation or a guessed amount. |

## Public collection for review

Accessed 19 December 2026. For each link, open the named page and extract only the indicated passage locally. Record publisher, title, URL, access date and retrieval instructions in sources.md. Default to links and reconstruction instructions until reuse permissions are confirmed. Recheck both questions if passages change.

1. כל־זכות · [הודעה מוקדמת להתפטרות](https://www.kolzchut.org.il/he/הודעה_מוקדמת_להתפטרות). Use the first bullet under תהליך מימוש הזכות on written advance notice.
2. המוסד לביטוח לאומי · [סיבות להפסקת עבודה והשפעתן על דמי האבטלה](https://www.btl.gov.il/benefits/Unemployment/Pages/nesibothafsakatavoda.aspx). Use the dismissal bullet addressing receipt of salary during statutory advance notice through termination.

## Verification and release

Show configured mode separately from the actual outcome. With no key, Evidence-Only uses real retrieval and live MCP with clearly labelled excerpts. Mark service errors and budget fallbacks explicitly. Never replay saved answers. AT-1, AT-2, AT-3, AT-5 and AT-6 require a successful live model result. AT-4 and AT-7 allow deliberate abstention or a skipped call for missing evidence. Require zero citations for both. Report keyless checks separately.

Record each input, expected and actual results and pass or fail, including failures, in test-results.md. Target three consecutive successful live runs. Rehearse AT-1, AT-2 and AT-5. Verify README setup from a clean clone. Keep secrets and private material out of Git. Deliver source, mock files and root README.md, spec.md, plan.md, sources.md and test-results.md through one accessible repository by 5 January 2027.
