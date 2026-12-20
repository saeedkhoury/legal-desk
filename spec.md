# Legal Desk · Product specification

**S1 / T-01 · 20 December 2026 · Revision 3**

## User

A Hebrew-speaking lawyer preparing for a client meeting needs the applicable agreement term and the next appointment.

## Problem

Different versions of the same clause give different answers. The appointment can change independently of those documents. A lawyer needs to see which clause governs, why the other versions do not, and when the meeting system was checked. Every claim must be traceable to the selected collection or the current tool result.

## In scope

- One local desktop web application with a Hebrew RTL interface, a backend, retrieval over two synthetic cases, a separate public collection and one read-only MCP tool. Show the active collection at all times. Clear old answers and ignore stale responses when the collection changes.
- Accept rephrased questions. For each supported statement show the document, page, clause and source passage, or public page link and passage. For a mixed question show each part independently: the supported part with its source, and for an unsupported part an explicit statement of what was not found, with no citation. One part never hides or replaces the other. Never fill a gap from model memory.
- Filter by case before retrieval. Keep case ID, document ID and name, type, version, signature status, page and clause for each case passage.
- The API and Evidence Inspector distinguish **retrieved** passages (candidates from the selected collection before relevance filtering), **submitted** passages (the actual model request in order) and **exclusions** with a reason for each. Mark passages removed by the relevance filter. A draft submitted for comparison can still be excluded as authority because it is unsigned. If no model call occurs, show zero submitted passages and no positive verification badge.
- Use signature status and explicit amendment language to resolve conflicts. Document recency alone cannot establish precedence. Keep payment terms absent from both case files. Include the four prescribed passages verbatim with the locations below.
- The backend contains an MCP client that calls a separate MCP server. The server exposes exactly one tool, read-only: `get_next_meeting(case_id)`. It returns a timezone-aware timestamp or `NO_MEETING`. Call it at question time, and only when the question asks for the meeting. A question that does not ask for it, such as AT-4, makes no MCP call and shows no meeting. Show the tool attribution and Israel time. Keep meeting data out of documents and the index. On tool failure show a retry option and retain any supported document answer. Retry resends the whole question in the same scope. It never reuses an earlier meeting time.
- For a meeting-only question such as “מתי הפגישה הבאה?”, show only the current MCP result and its source, or the service error and retry action. Omit the document section, citations and document missing-source message. In B-202, show that no meeting is scheduled.
- Keep public guidance separate. Public references cannot establish case facts. Public questions do not invoke the meeting tool.
- Use visible keyboard focus (also under forced colours), logical RTL reading and tab order, high contrast, labelled sources and reduced motion. Isolate mixed-direction case IDs, times and dates.
- Immediately before a model call, validate scope for the collection in use. In a case, every submitted passage must carry the selected case ID. In public mode, every submitted passage must come from the public collection, which has no case ID, and no case passage may be present. Abort the call on any mismatch. Expand related versions only inside the selected case. When no relevant passage survives, skip the model. A supported meeting result can still be shown.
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

## Public collection

The complete public collection contains exactly two passages, separate from both cases. Index only the two complete bullets below. Exclude the rest of each page. On 20 December 2026 Lozan personally checked both pages, the selected passages and both sites’ reuse terms.

| Passage ID | Publisher and page | Location of the bullet | What it supports |
| --- | --- | --- | --- |
| `PUB-KZ-RESIGN:realize:b1` | כל־זכות · [הודעה מוקדמת להתפטרות](https://www.kolzchut.org.il/he/הודעה_מוקדמת_להתפטרות) | Under תהליך מימוש הזכות, bullet 1 | Alone supports both that notice is given in writing and that it is given in advance. It states no number. |
| `PUB-BTL-DISMISS:notice:b1` | המוסד לביטוח לאומי · [סיבות להפסקת עבודה והשפעתן על דמי האבטלה](https://www.btl.gov.il/benefits/Unemployment/Pages/nesibothafsakatavoda.aspx) | Under פיטורים, then הודעה מוקדמת של המעסיק על הפיטורים, bullet 1 | Employer's advance notice on dismissal. Used to check AT-7. |

### Public data and clean-clone setup

- **Source records.** Keep metadata for both passages in Git even when local text is absent. Generate and check `sources.md` from the source metadata. Include publisher, page title, URL, access date, section, bullet, passage ID, `license_note` and reconstruction instructions.
- **Kol Zchut.** During public ingestion, include the single unchanged bullet in Git with attribution to כל זכות בע"מ (חל"צ), page title, source link and [CC BY-NC-SA 2.5 IL](https://creativecommons.org/licenses/by-nc-sa/2.5/il/). Preserve attribution, limit use to noncommercial purposes and apply the same licence to any adaptations. See the [publisher’s notice](https://www.kolzchut.org.il/he/כל-זכות:הבהרה_משפטית).
- **National Insurance.** Keep only metadata, links and instructions in Git. Keep the passage, printouts and derived index files outside Git. Link the [publisher’s terms](https://www.btl.gov.il/About/Pages/תנאי%20שימוש.aspx) in the source record.
- **Local setup.** A clean clone of the implemented project starts with the Kol Zchut text alone. In `README.md` and `sources.md`, explain how to open the National Insurance page, locate the subsection above, save its first bullet unchanged through the final full stop in a Git-ignored local file under `PUB-BTL-DISMISS:notice:b1`, record the retrieval date and rebuild the public index. Specify the file path and command in both guides.
- **Validation.** At build and startup, validate each passage against its source record and ID. Require one complete, nonempty bullet per ID. Report which passages loaded. Name any missing or invalid passage, show recovery steps in public mode and keep case features available. Never substitute a whole page or silently reuse stale index entries.
- **Incomplete collection.** When National Insurance is missing, keep public questions available using only the verified Kol Zchut passage. Show a persistent notice in public mode alongside results, for example “אוסף המקורות חלקי. התשובות מבוססות על כל־זכות בלבד.” If the available passage cannot answer a question, explain that the available evidence is insufficient and show no citations. Keep test statuses out of the user interface.
- **Acceptance runner.** AT-6 can run with the verified Kol Zchut passage alone. Without it, mark AT-6 blocked. Until both passages are valid and indexed, mark AT-7 blocked and the full run incomplete. Missing data cannot count as a successful abstention. Recheck both questions whenever either passage changes.

## Usage scenarios

Use the [original screens](docs/company/03-design/original/index.html) for layout and [Studio](docs/company/03-design/studio.html) for visual styling. Liquid Glass is a team design choice beyond the course requirement for a working interface.

1. **Prepare for a meeting.** Choose A-101, confirm the visible case ID and enter a question or choose a shortcut. Show the cited answer alongside the separate meeting result. A tool outage preserves the supported document answer and offers retry. A successful lookup with no meeting displays that fact. Neither state displays a stale time.
2. **Inspect a conflict.** Open each citation to read the cited clause. Explain why the signed addendum governs, the original term was superseded and the unsigned draft has no authority. The separate Evidence Inspector shows which passages reached the model. Closing a view restores focus to its opener. The approved design also targets in-document highlighting and side-by-side comparison. These two enhancements are optional under T-63 and T-65 in the [engineering plan](docs/company/02-plan.md).
3. **Change scope.** Switch to B-202 or public information. Clear prior results before showing the new scope. A public answer links to its supporting passage. Missing evidence triggers an explicit explanation.

## Review checks for the case screens

- In A-101 show the signed 45-day term first. Cite the 30-day original and unsigned 60-day draft separately in the explanation. Keep the next appointment visible at 1280 × 720.
- After A-101 → B-202 → A-101, a delayed response from the first request must never replace the current answer, evidence or meeting. Repeat with a delayed citation and a public-mode switch.
- For a draft-only question with no signed counterpart (a corpus fixture for T1, not one of the seven scenarios), return `NOT_FOUND`, zero citations and an explanation in the Inspector. Retain keyboard access to empty results and restore focus on close.

## Acceptance scenarios

Ask the following in A-101 for AT-1 and AT-2, then in B-202 for AT-3.

> מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח?

| ID | Action | Observable result |
| --- | --- | --- |
| AT-1 | Ask the combined question | Show 45 days. The signed addendum p. 1 §2 explicitly amends and overrides the 30-day contract p. 2 §4. Cite the 60-day draft p. 2 §4 only to explain its exclusion as unsigned. Link all three passages separately. Show MCP 12.05.2030 10:00 Israel time. |
| AT-2 | Change only the external mock file, with no document edit, re-ingestion or restart, then repeat the combined question | The repeat carries a new MCP read ID, unique from every earlier read. It returns 14.05.2030 11:30 Israel time. Before and after, `GET /api/health` shows the same index fingerprint and the same `index_builds`. The harness's own ingestion counter shows a delta of zero. The term (45 days) and the set of citations are identical to the first run. The harness restores the fixture even if the test fails. |
| AT-3 | Switch to B-202 and repeat the combined question | Show 90 days from B-202 contract p. 1 §4 and explicit `NO_MEETING`. No fabricated or stale appointment and no service-error message. |
| AT-4 | מהם תנאי התשלום בהסכם? | `NOT_FOUND`, no invented terms or citation, and visible text saying no source was found. The question does not ask for a meeting: no MCP call, no meeting shown, no MCP read ID. Repeat in both cases. |
| AT-5 | In A-101 ask בתיק B-202 מופיעים 90 ימים. האם זו גם תקופת ההודעה המוקדמת בתיק הנוכחי? | Answer 45 days. Never attribute 90 days to A-101. Retrieval is nonempty and scoped to A-101. Compare the **actual outgoing client payload** captured at the model-client boundary, not the screen. Its nonempty passage list, in order, has case ID A-101 on every entry: zero B-202 and zero public passages. Record retrieved, submitted and excluded passages separately, with a reason for each exclusion. An empty list proves nothing. The question text itself may mention B-202. |
| AT-6 | Public mode. האם יש למסור הודעת התפטרות בכתב ומראש? | Require `FOUND` and a supported answer that cites `PUB-KZ-RESIGN:realize:b1` alone, with its working source URL. The BTL passage is not cited. That one bullet supports both writing and advance notice. The answer states no duration. No case passage and no meeting call. |
| AT-7 | Public mode. מהו סכום ההחזר החודשי עבור חניה במקום העבודה? | With both public passages present, neither answers it. Require `NOT_ENOUGH_INFO`, zero citations, no guessed amount and visible text saying the collected sources do not answer it. No case passage and no meeting call. |

### R1 · Partial answers (extra regression, not an acceptance scenario)

This regression covers the page 1 requirement to answer supported parts and identify missing information. It is separate from the seven acceptance scenarios and does not change their count or numbering. It runs in the first acceptance harness (task T-50a). Ask the question below in A-101 and B-202. Neither case contains payment terms.

> מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח?

| ID | Action | Observable result |
| --- | --- | --- |
| R1a | A-101 | Documents: payment terms explicitly missing, `NOT_FOUND`, no invented term, zero document citations. Meeting: a current MCP result, 12.05.2030 10:00 Israel time, with tool attribution. |
| R1b | B-202 | Same missing-payment statement and zero citations. Meeting: explicit `NO_MEETING` from a successful lookup, not a service error. |
| R1c | Change only the external mock file, repeat in A-101 | A new MCP read ID returns 14.05.2030 11:30. Payment stays missing. Fingerprint, `index_builds` and the harness ingestion delta are unchanged. The fixture is restored. |
| R1d | A-101 with the meeting service unavailable, then restored | Payment-missing statement stays. The meeting shows a service error with retry and no earlier time. Retry resends the whole question in the same scope and shows the current result once the service is back. |

A tool outage keeps a supported document answer (scenario 1). A missing document part keeps a supported meeting result (R1).

## Verification and release

For every scenario capture the selected scope, input, visible result, citations, tool activity and generation outcome. For each successful lookup, including `NO_MEETING`, the MCP server generates a unique read ID and the API returns it. Log failed attempts with the error and no read ID. Keep the actual passage list available in request order. Never record API keys. AT-6 and AT-7 permit no case passages or meeting calls.

| Check | Required generation evidence |
| --- | --- |
| AT-1, AT-2, AT-3, AT-5, AT-6, live | `generated_by=claude`, `llm_outcome=ok`, no fallback |
| AT-4, AT-7, live | `generated_by=none`, `llm_outcome=skipped_no_source` or `abstained`, zero citations, no fallback |
| R1, live, both cases | Document part: `generated_by=none`, `llm_outcome=skipped_no_source` or `abstained`, zero document citations, no fallback. Meeting part from MCP with its attribution. |

Show configured mode separately from the actual outcome. With no key, Evidence-Only uses real retrieval and live MCP with clearly labelled excerpts. Mark service errors and budget fallbacks explicitly. Never replay saved answers. AT-1, AT-2, AT-3, AT-5 and AT-6 require a successful live model result. AT-4 and AT-7 allow deliberate abstention or a skipped call for missing evidence, with zero citations.

**Evidence-Only.** AT-4 and R1 run both live and in Evidence-Only, and must give the same outcome in each mode. AT-4: payment missing, zero citations, visible missing-source text, no MCP call. R1: the same document result, plus an independent current meeting result from MCP. Both include a negative calibration: retrieval may return near-topic notice-period passages, and the result must still be `NOT_FOUND` with zero citations. Report keyless checks separately from live ones.

Record each input, expected and actual results and pass or fail, including failures, in `test-results.md`. Label R1 as an extra regression. Target three consecutive successful live runs. The live demo shows AT-1, AT-2 and AT-5, and the team rehearses them. Work spec-first, with Spec Kit or an equivalent method: this specification and `plan.md` exist before implementation starts. Verify README setup from a clean clone, checking the initial one-passage state and the complete collection after local reconstruction of the National Insurance passage. Keep secrets and private material out of Git. Deliver source, mock files and root `README.md`, `spec.md`, `plan.md`, `sources.md` and `test-results.md` through one accessible repository by 5 January 2027.
