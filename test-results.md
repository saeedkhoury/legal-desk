# Legal Desk · Acceptance
2026-12-28T09:57:39+02:00
Evidence-Only checks retrieval, isolation and real MCP. It cannot prove a live answer or an outbound model payload.
Live Claude acceptance has not been run.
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
