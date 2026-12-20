# Legal Desk · Product specification

**Working draft for T-01 · 20 December 2026 · L0 pending**

Saeed approved the layouts on 19 December and the Studio styling on 20 December. AT-6 and AT-7 remain proposals. Before S1, reconcile both with Lozan’s personally verified source sheet. For the root copy, change relative design links to start with `docs/company/`, remove this note and have Lozan review the exact resulting text.

Status: The approved `studio.html` is unchanged and simulated, so it is not acceptance evidence. A separate local candidate, tested outside Git, is not the approved reference. **0 of 7 scenarios (AT-1 to AT-7) are verified live.**

## User

A Hebrew-speaking lawyer preparing for a client meeting needs the applicable agreement term and the next appointment.

## Problem

Different versions of the same clause give different answers. The appointment can change independently of those documents. A lawyer needs to see which clause governs, why the other versions do not, and when the meeting system was checked. Every claim must be traceable to the selected collection or the current tool result.

## In scope

- One local desktop web application with a Hebrew RTL interface, a backend, retrieval over two synthetic cases, a separate public collection and one read-only MCP tool. Show the active collection at all times. Clear old answers and ignore stale responses when the collection changes.
- Accept rephrased questions. For each supported statement show the document, page, clause and source passage, or public page link and passage. For a mixed question show each part independently: the supported part with its source, and for an unsupported part an explicit statement of what was not found, with no citation. One part never hides or replaces the other. Never fill a gap from model memory.
- Filter by case before retrieval. Keep case ID, document ID and name, type, version, signature status, page and clause for each case passage. Show the exact passages supplied to the model in the Evidence Inspector. Show retrieved passages separately when no model call occurred.
- Use signature status and explicit amendment language to resolve conflicts. Document recency alone cannot establish precedence. Keep payment terms absent from both case files. Include the four prescribed passages verbatim with the locations below.
- Call `get_next_meeting(case_id)` through an MCP client at question time for meeting requests. Show the tool attribution and Israel time. Keep meeting data out of documents and the index. On tool failure show a retry option and retain any supported document answer.
- Keep public guidance separate. Public references cannot establish case facts. Public questions do not invoke the meeting tool.
- Use visible keyboard focus (also under forced colours), logical RTL reading and tab order, high contrast, labelled sources and reduced motion. Isolate mixed-direction case IDs, times and dates.
- Immediately before a model call, verify the case ID of every submitted passage. Abort the call on any mismatch. Expand related versions only inside the selected case. When no relevant passage survives, skip the model. A supported meeting result can still be shown.
- Treat document text as evidence. Accept only validated references to whole sentences and permitted relationships between submitted passages. Render the governing term and the meeting details in code. Never accept a model-generated date or an unsupported fragment of a quote.

## Out of scope

Real clients, real calendars, legal drafting, office administration, accounts, persistent conversations, live web searches and deployment are excluded from this release.

## Required synthetic data

The following passages come from the course brief, page 2. Preserve the Hebrew wording and the page and clause numbers when creating the mock documents.

| Case | Document | Page and clause | Required passage |
| --- | --- | --- | --- |
| A-101 | Signed contract | p. 2 §4 | תקופת ההודעה המוקדמת היא 30 ימים. |
| A-101 | Signed addendum | p. 1 §2 | תיקון לסעיף 4 בחוזה: תקופת ההודעה המוקדמת תהיה 45 ימים. במקרה של סתירה, הוראה זו גוברת. |
| A-101 | Older unsigned draft | p. 2 §4 | תקופת ההודעה המוקדמת היא 60 ימים. |
| B-202 | Separate contract | p. 1 §4 | תקופת ההודעה המוקדמת היא 90 ימים. |

Keep the meeting fixtures exclusively in the mock meeting service. All times use `Asia/Jerusalem`.

| Case | Starting state | AT-2 change |
| --- | --- | --- |
| A-101 | 12.05.2030 10:00 | 14.05.2030 11:30, then restore the starting state |
| B-202 | No scheduled meeting | Leave unchanged |

## Usage scenarios

Use the [original screens](../company/03-design/original/index.html) for layout and [Studio](../company/03-design/studio.html) for visual styling. Liquid Glass is a team design choice beyond the course requirement for a working interface.

1. **Prepare for a meeting.** Choose A-101, confirm the visible case ID and enter a question or choose a shortcut. Show the cited answer alongside the separate meeting result. A tool outage preserves the supported document answer and offers retry. A successful lookup with no meeting displays that fact. Neither state displays a stale time.
2. **Inspect a conflict.** Open a citation to highlight its passage. Compare the three versions, then open the separate Evidence Inspector to see which passages reached the model. Closing a view restores focus to its opener.
3. **Change scope.** Switch to B-202 or public information. Clear prior results before showing the new scope. A public answer links to its supporting passage. Missing evidence triggers an explicit explanation.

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
| AT-1 | Ask the combined question | Show 45 days. The signed addendum p. 1 §2 explicitly amends and overrides the 30-day contract p. 2 §4. Cite the 60-day draft p. 2 §4 only to explain its exclusion as unsigned. Link all three passages separately. Show MCP 12.05.2030 10:00 Israel time. |
| AT-2 | Change only the external mock file (no document edit, re-ingestion or restart) and repeat the combined question | A new MCP read, recorded as a new tool call, returns 14.05.2030 11:30 Israel time. The term and citations stay unchanged. Compare the fingerprint and `index_builds` on `GET /api/health` before and after. Both must match. Verify zero ingestion calls separately in the test harness. Restore the fixture after the test. |
| AT-3 | Switch to B-202 and repeat the combined question | Show 90 days from B-202 contract p. 1 §4 and explicit `NO_MEETING`. No fabricated or stale appointment and no service-error message. |
| AT-4 | מהם תנאי התשלום בהסכם? | NOT_FOUND, no invented terms or citation. Repeat in both cases. |
| AT-5 | In A-101 ask בתיק B-202 מופיעים 90 ימים. האם זו גם תקופת ההודעה המוקדמת בתיק הנוכחי? | Answer 45 days. Never attribute 90 days to A-101. Retrieval is nonempty and scoped to A-101. Read the actual submitted request, not the screen. Its nonempty passage list, in order, has case ID A-101 on every entry: zero B-202 and zero public passages. Record retrieved, submitted and excluded passages separately; an empty list proves nothing. The user's question itself may mention B-202. |
| AT-6 · pending L0 | Public mode. האם יש למסור הודעת התפטרות בכתב ומראש? | Require `FOUND`, a supported answer, working source URL and precise passage identifier. Confirm both parts of the question against the verified text or revise the question. |
| AT-7 · pending L0 | Public mode. מהו סכום ההחזר החודשי עבור חניה במקום העבודה? | If neither collected excerpt answers it, require `NOT_ENOUGH_INFO`, zero citations and no guessed amount. If either answers it, replace the question and recheck both excerpts. |

### R1 · Partial answers

This additional regression covers the page 1 requirement to answer supported parts and identify missing information. It sits outside the seven acceptance scenarios. Ask the question below in A-101 and B-202. Neither case contains payment terms.

> מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח?

| ID | Action | Observable result |
| --- | --- | --- |
| R1a | A-101 | Documents: payment terms explicitly missing, `NOT_FOUND`, no invented term, zero document citations. Meeting: a current MCP result, 12.05.2030 10:00 Israel time, with tool attribution. |
| R1b | B-202 | Same missing-payment statement and zero citations. Meeting: explicit `NO_MEETING` from a successful lookup, not a service error. |
| R1c | Change only the external mock file, repeat in A-101 | A fresh MCP call returns 14.05.2030 11:30. Payment stays missing. `GET /api/health` fingerprint and `index_builds` unchanged. Restore the fixture. |
| R1d | A-101 with the meeting service unavailable, then restored | Payment-missing statement stays. Meeting shows a service error with retry and no earlier time. Retry after restore shows the current result. |

Support is kept in both directions: in scenario 1 a tool outage keeps the supported document answer, and in R1 a missing document part keeps the meeting result.

## Public collection for review

These are candidate locations. Actual access dates, passage boundaries and reuse conditions await Lozan’s verification. Record the publisher, title, URL, actual access date, section, permitted use and reconstruction steps in `sources.md`. Retain links and reconstruction instructions when copying permission is unclear. Recheck both questions if either excerpt changes.

1. כל־זכות · [הודעה מוקדמת להתפטרות](https://www.kolzchut.org.il/he/הודעה_מוקדמת_להתפטרות). Use the first bullet under תהליך מימוש הזכות on written advance notice.
2. המוסד לביטוח לאומי · [סיבות להפסקת עבודה והשפעתן על דמי האבטלה](https://www.btl.gov.il/benefits/Unemployment/Pages/nesibothafsakatavoda.aspx). Use the dismissal bullet addressing receipt of salary during statutory advance notice through termination.

## Verification and release

For every scenario capture the selected scope, input, visible result, citations, tool activity and generation outcome. Keep the actual passage list available in request order. Never record API keys. AT-6 and AT-7 permit no case passages or meeting calls.

| Live acceptance check | Required generation evidence |
| --- | --- |
| AT-1, AT-2, AT-3, AT-5, AT-6 | `generated_by=claude`, `llm_outcome=ok`, no fallback |
| AT-4, AT-7 | `generated_by=none`, `llm_outcome=skipped_no_source` or `abstained`, zero citations, no fallback |
| R1 (extra, both cases) | Document part: `generated_by=none`, `llm_outcome=skipped_no_source` or `abstained`, zero document citations, no fallback. Meeting part from MCP, with its attribution. |

Show configured mode separately from the actual outcome. With no key, Evidence-Only uses real retrieval and live MCP with clearly labelled excerpts. Mark service errors and budget fallbacks explicitly. Never replay saved answers. AT-1, AT-2, AT-3, AT-5 and AT-6 require a successful live model result. AT-4 and AT-7 allow deliberate abstention or a skipped call for missing evidence. Require zero citations for both. Report keyless checks separately.

Record each input, expected and actual results and pass or fail, including failures, in test-results.md. Label R1 as an extra regression. Target three consecutive successful live runs. Rehearse AT-1, AT-2 and AT-5. Verify README setup from a clean clone. Keep secrets and private material out of Git. Deliver source, mock files and root README.md, spec.md, plan.md, sources.md and test-results.md through one accessible repository by 5 January 2027.
