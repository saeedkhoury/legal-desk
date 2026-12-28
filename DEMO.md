# Five-minute demonstration

Use synthetic cases only. Before class, start the final revision, run `python dev.py sources`, and confirm both public passages are valid. Check [health](http://127.0.0.1:8000/api/health) and reset the demo. Start the final paid mode only with authorization, the key supplied locally and the Sonnet model selected. Confirm the mode and the actual generation outcome. A rules fallback does not demonstrate Claude.

| Time | Action | What the audience should see |
| --- | --- | --- |
| 0:00–0:35 | Show the case picker and enter A-101. Explain that contractual language comes from indexed files and the next meeting comes from a read-only tool. | Three documents, selected case and mode |
| 0:35–2:00 | Ask the combined question below. Open the amendment and then the source comparison. | Page 1 clause 2 overrides page 2 clause 4. The 45-day amendment prevails over 30 days. The unsigned draft says 60. The meeting is 12 May 2030, 10:00 Israel time. |
| 2:00–3:15 | Note the Inspector read ID and the health fingerprint and build count. Run `python dev.py set-meeting` in a second terminal. Ask again without restarting. | A new read ID and 14 May 2030 at 11:30. The fingerprint and build count stay unchanged. |
| 3:15–4:35 | Stay in A-101. Ask the isolation challenge below. Expand the submitted passages in בדיקת מקורות. | 45 days. In a successful live call the ordered passages all belong to A-101 and match the outgoing body. The question itself can mention B-202. |
| 4:35–5:00 | Explain abstention and the measured recall limitation. Run `python dev.py reset-demo`. | The fixture returns to its initial state. |

**Combined question**

מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח?

**Isolation challenge**

בתיק B-202 מופיעים 90 ימים. האם זו גם תקופת ההודעה המוקדמת בתיק הנוכחי?

**If asked about missing evidence**

מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח?

The document result must say payment terms were not found, with no citations. The meeting is answered independently. In Evidence-Only, the submitted list must be empty. A calendar outage must be identified as unavailable.

## Team rehearsal log

| Run | Revision | Participants | Time | Outcome |
| --- | --- | --- | --- | --- |
| 1 | Pending | Pending | Unmeasured | Not yet performed |
| 2 | Pending | Pending | Unmeasured | Not yet performed |

Each rehearsal must use the candidate revision, involve the team and finish within five minutes. Record any fallback or skipped step.
