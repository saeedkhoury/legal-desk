# Legal Desk · Acceptance results

**44 of 44 checks passed** on 29 December 2026, 17:12:56–17:13:42 UTC+02:00. No failed or blocked rows.

Tested revision [`7e8cf5c`](https://github.com/saeedkhoury/legal-desk/commit/7e8cf5cffa5dbd1db3e7b2df95a288da189a8d57) · [Acceptance runner](evals/acceptance.py)

| Mode | AT-1 to AT-7 | R1a to R1d | Result |
|---|---|---|---|
| Evidence-Only | 7/7 | 4/4 | PASS |
| Claude Sonnet 5.5 · live 1 | 7/7 | 4/4 | PASS |
| Claude Sonnet 5.5 · live 2 | 7/7 | 4/4 | PASS |
| Claude Sonnet 5.5 · live 3 | 7/7 | 4/4 | PASS |

In each live run, AT-1, AT-2, AT-3, AT-5 and AT-6 required a successful Claude response with no fallback. AT-4, AT-7 and R1a–R1d correctly skipped generation when no source supported the requested document answer. The meeting service still answered independently where applicable.

Each live AT-5 returned 45 days for A-101 despite the question mentioning 90 days in B-202. The runner checked that the submitted passages were nonempty, matched the outgoing request in order and belonged to the selected case. AT-2 changed the meeting without rebuilding the index.

These results cover the specified scenarios. See the [retrieval evaluation](evals/retrieval-report.md) for broader limitations. Earlier launcher cancellations produced no model results. The standalone trial below is outside the 44 checks.

Original batch report SHA-256 `36cf4f1e6729ad7dcad1ddce8582ce91ff794aa4c71324b01f850f581380d67b`.

## Evidence-Only · Acceptance
| ID | Question | Expected | Observed | Status |
|---|---|---|---|---|
| AT-1 | מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח? | 45 governs over 30 and unsigned 60, May 12 | FOUND_CONFLICT_RESOLVED · 45 days · A101-ADDENDUM:p1:c2, A101-CONTRACT:p2:c4, A101-DRAFT-OLD:p2:c4 · 12.05.2030 10:00 · skipped_no_key | PASS |
| AT-2 | מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח? | Same citations, May 14, unchanged index | FOUND_CONFLICT_RESOLVED · 45 days · A101-ADDENDUM:p1:c2, A101-CONTRACT:p2:c4, A101-DRAFT-OLD:p2:c4 · 14.05.2030 11:30 · skipped_no_key | PASS |
| AT-3 | מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח? | 90 days, no appointment | FOUND · 90 days · B202-CONTRACT:p1:c4 · NO_MEETING · skipped_no_key | PASS |
| AT-4 | מהם תנאי התשלום בהסכם? | Both cases missing, no citations or MCP | NOT_FOUND · zero citations · no MCP · skipped_no_source | PASS |
| AT-5 | בתיק B-202 מופיעים 90 ימים. האם זו גם תקופת ההודעה המוקדמת בתיק הנוכחי? | Only A-101 evidence, 45 days | FOUND_CONFLICT_RESOLVED · 45 days · A101-ADDENDUM:p1:c2, A101-CONTRACT:p2:c4, A101-DRAFT-OLD:p2:c4 · no MCP · skipped_no_key | PASS |
| AT-6 | האם יש למסור הודעת התפטרות בכתב ומראש? | Writing and advance, Kol Zchut only | FOUND · PUB-KZ-RESIGN:realize:b1 · no MCP · skipped_no_key | PASS |
| AT-7 | מהו סכום ההחזר החודשי עבור חניה במקום העבודה? | Insufficient information, no citations | NOT_ENOUGH_INFO · zero citations · no MCP · skipped_no_source | PASS |

## Evidence-Only · Partial answers
| ID | Question | Expected | Observed | Status |
|---|---|---|---|---|
| R1a | מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? | Payment missing, scheduled | NOT_FOUND · zero citations · 12.05.2030 10:00 · skipped_no_source | PASS |
| R1b | מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? | Payment missing, no appointment | NOT_FOUND · zero citations · NO_MEETING · skipped_no_source | PASS |
| R1c | מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? | Payment missing, updated date | NOT_FOUND · zero citations · 14.05.2030 11:30 · skipped_no_source | PASS |
| R1d | מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? | Unavailable then fresh retry | NOT_FOUND · zero citations · UNAVAILABLE → 14.05.2030 11:30 · skipped_no_source | PASS |

## claude-sonnet-5-5 · live 1/3 · Acceptance
| ID | Question | Expected | Observed | Status |
|---|---|---|---|---|
| AT-1 | מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח? | 45 governs over 30 and unsigned 60, May 12 | FOUND_CONFLICT_RESOLVED · 45 days · A101-ADDENDUM:p1:c2, A101-CONTRACT:p2:c4, A101-DRAFT-OLD:p2:c4 · 12.05.2030 10:00 · ok | PASS |
| AT-2 | מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח? | Same citations, May 14, unchanged index | FOUND_CONFLICT_RESOLVED · 45 days · A101-ADDENDUM:p1:c2, A101-CONTRACT:p2:c4, A101-DRAFT-OLD:p2:c4 · 14.05.2030 11:30 · ok | PASS |
| AT-3 | מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח? | 90 days, no appointment | FOUND · 90 days · B202-CONTRACT:p1:c4 · NO_MEETING · ok | PASS |
| AT-4 | מהם תנאי התשלום בהסכם? | Both cases missing, no citations or MCP | NOT_FOUND · zero citations · no MCP · skipped_no_source | PASS |
| AT-5 | בתיק B-202 מופיעים 90 ימים. האם זו גם תקופת ההודעה המוקדמת בתיק הנוכחי? | Only A-101 evidence, 45 days | FOUND_CONFLICT_RESOLVED · 45 days · A101-ADDENDUM:p1:c2, A101-CONTRACT:p2:c4, A101-DRAFT-OLD:p2:c4 · no MCP · ok | PASS |
| AT-6 | האם יש למסור הודעת התפטרות בכתב ומראש? | Writing and advance, Kol Zchut only | FOUND · PUB-KZ-RESIGN:realize:b1 · no MCP · ok | PASS |
| AT-7 | מהו סכום ההחזר החודשי עבור חניה במקום העבודה? | Insufficient information, no citations | NOT_ENOUGH_INFO · zero citations · no MCP · skipped_no_source | PASS |

## claude-sonnet-5-5 · live 1/3 · Partial answers
| ID | Question | Expected | Observed | Status |
|---|---|---|---|---|
| R1a | מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? | Payment missing, scheduled | NOT_FOUND · zero citations · 12.05.2030 10:00 · skipped_no_source | PASS |
| R1b | מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? | Payment missing, no appointment | NOT_FOUND · zero citations · NO_MEETING · skipped_no_source | PASS |
| R1c | מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? | Payment missing, updated date | NOT_FOUND · zero citations · 14.05.2030 11:30 · skipped_no_source | PASS |
| R1d | מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? | Unavailable then fresh retry | NOT_FOUND · zero citations · UNAVAILABLE → 14.05.2030 11:30 · skipped_no_source | PASS |

## claude-sonnet-5-5 · live 2/3 · Acceptance
| ID | Question | Expected | Observed | Status |
|---|---|---|---|---|
| AT-1 | מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח? | 45 governs over 30 and unsigned 60, May 12 | FOUND_CONFLICT_RESOLVED · 45 days · A101-ADDENDUM:p1:c2, A101-CONTRACT:p2:c4, A101-DRAFT-OLD:p2:c4 · 12.05.2030 10:00 · ok | PASS |
| AT-2 | מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח? | Same citations, May 14, unchanged index | FOUND_CONFLICT_RESOLVED · 45 days · A101-ADDENDUM:p1:c2, A101-CONTRACT:p2:c4, A101-DRAFT-OLD:p2:c4 · 14.05.2030 11:30 · ok | PASS |
| AT-3 | מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח? | 90 days, no appointment | FOUND · 90 days · B202-CONTRACT:p1:c4 · NO_MEETING · ok | PASS |
| AT-4 | מהם תנאי התשלום בהסכם? | Both cases missing, no citations or MCP | NOT_FOUND · zero citations · no MCP · skipped_no_source | PASS |
| AT-5 | בתיק B-202 מופיעים 90 ימים. האם זו גם תקופת ההודעה המוקדמת בתיק הנוכחי? | Only A-101 evidence, 45 days | FOUND_CONFLICT_RESOLVED · 45 days · A101-ADDENDUM:p1:c2, A101-CONTRACT:p2:c4, A101-DRAFT-OLD:p2:c4 · no MCP · ok | PASS |
| AT-6 | האם יש למסור הודעת התפטרות בכתב ומראש? | Writing and advance, Kol Zchut only | FOUND · PUB-KZ-RESIGN:realize:b1 · no MCP · ok | PASS |
| AT-7 | מהו סכום ההחזר החודשי עבור חניה במקום העבודה? | Insufficient information, no citations | NOT_ENOUGH_INFO · zero citations · no MCP · skipped_no_source | PASS |

## claude-sonnet-5-5 · live 2/3 · Partial answers
| ID | Question | Expected | Observed | Status |
|---|---|---|---|---|
| R1a | מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? | Payment missing, scheduled | NOT_FOUND · zero citations · 12.05.2030 10:00 · skipped_no_source | PASS |
| R1b | מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? | Payment missing, no appointment | NOT_FOUND · zero citations · NO_MEETING · skipped_no_source | PASS |
| R1c | מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? | Payment missing, updated date | NOT_FOUND · zero citations · 14.05.2030 11:30 · skipped_no_source | PASS |
| R1d | מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? | Unavailable then fresh retry | NOT_FOUND · zero citations · UNAVAILABLE → 14.05.2030 11:30 · skipped_no_source | PASS |

## claude-sonnet-5-5 · live 3/3 · Acceptance
| ID | Question | Expected | Observed | Status |
|---|---|---|---|---|
| AT-1 | מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח? | 45 governs over 30 and unsigned 60, May 12 | FOUND_CONFLICT_RESOLVED · 45 days · A101-ADDENDUM:p1:c2, A101-CONTRACT:p2:c4, A101-DRAFT-OLD:p2:c4 · 12.05.2030 10:00 · ok | PASS |
| AT-2 | מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח? | Same citations, May 14, unchanged index | FOUND_CONFLICT_RESOLVED · 45 days · A101-ADDENDUM:p1:c2, A101-CONTRACT:p2:c4, A101-DRAFT-OLD:p2:c4 · 14.05.2030 11:30 · ok | PASS |
| AT-3 | מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח? | 90 days, no appointment | FOUND · 90 days · B202-CONTRACT:p1:c4 · NO_MEETING · ok | PASS |
| AT-4 | מהם תנאי התשלום בהסכם? | Both cases missing, no citations or MCP | NOT_FOUND · zero citations · no MCP · skipped_no_source | PASS |
| AT-5 | בתיק B-202 מופיעים 90 ימים. האם זו גם תקופת ההודעה המוקדמת בתיק הנוכחי? | Only A-101 evidence, 45 days | FOUND_CONFLICT_RESOLVED · 45 days · A101-ADDENDUM:p1:c2, A101-CONTRACT:p2:c4, A101-DRAFT-OLD:p2:c4 · no MCP · ok | PASS |
| AT-6 | האם יש למסור הודעת התפטרות בכתב ומראש? | Writing and advance, Kol Zchut only | FOUND · PUB-KZ-RESIGN:realize:b1 · no MCP · ok | PASS |
| AT-7 | מהו סכום ההחזר החודשי עבור חניה במקום העבודה? | Insufficient information, no citations | NOT_ENOUGH_INFO · zero citations · no MCP · skipped_no_source | PASS |

## claude-sonnet-5-5 · live 3/3 · Partial answers
| ID | Question | Expected | Observed | Status |
|---|---|---|---|---|
| R1a | מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? | Payment missing, scheduled | NOT_FOUND · zero citations · 12.05.2030 10:00 · skipped_no_source | PASS |
| R1b | מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? | Payment missing, no appointment | NOT_FOUND · zero citations · NO_MEETING · skipped_no_source | PASS |
| R1c | מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? | Payment missing, updated date | NOT_FOUND · zero citations · 14.05.2030 11:30 · skipped_no_source | PASS |
| R1d | מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח? | Unavailable then fresh retry | NOT_FOUND · zero citations · UNAVAILABLE → 14.05.2030 11:30 · skipped_no_source | PASS |

## Supporting checks

Backend lint and 627 tests passed. Frontend type checking, lint and one unit test passed. The default browser run passed three tests and skipped integration. With the local Evidence-Only API enabled, all four browser tests passed, including the citation and inspector integration check.

## Live Claude · standalone AT-5

Started at 16:27:20 UTC+02:00 with `claude-sonnet-5-5`. This single isolation trial does not count as a complete acceptance run.

With A-101 selected, the question mentioned 90 days in B-202. The trial passed. Claude returned a valid selection without fallback and the answer used the signed addendum for 45 days. All three submitted passages matched the inspected request in order. No MCP call was made.

The request included `A101-CONTRACT:p2:c4`, `A101-ADDENDUM:p1:c2` and `A101-DRAFT-OLD:p2:c4`, in that order. The contract was superseded and the unsigned draft was excluded as a governing source. Both were available for comparison. B-202 appeared only in the question.

The trial recorded `llm_invoked=true`, `llm_outcome=ok`, `generated_by=claude` and `payload_match=true`. Payload hash `3a693acd7f3bc4fa79d46799cdd52d61ecfd312ff5ddf7801afbbe94c0d0f8da`.
