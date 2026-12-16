# Legal Desk · Team review

**16 December 2026 · Stage 1 draft**  
Saeed Khoury · Lozan Amer · Tamer Ibrahem

We need to decide whether the scope fits our time and whether the demo proves every claim. Review the [requirements](01-prd.md), [test matrix](01-traceability.md) and [roadmap](01-roadmap.md) before we move to architecture. These are expected outcomes. No tests have run yet.

## Five-minute rehearsal

| Time | Presenter | What the audience should see |
| --- | --- | --- |
| 0–2 min | First | Select A-101. Ask the question below. Open the signed addendum at page 1, clause 2. Explain why 45 days overrides 30 and why the unsigned 60-day draft is excluded. Show the separate MCP result of 12 May 2030 at 10:00 Israel time. |
| 2–3 min | Second | Change only the mock meeting file with the helper. Ask again. The answer now shows 14 May 2030 at 11:30. Show a fresh MCP call, the same citation and unchanged index. |
| 3–5 min | Third | Stay in A-101. Ask the misleading question below. Inspect the exact passages sent to the model. Every case passage must belong to A-101. Reset the meeting after the demo. |

**Opening question**

> מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח?

**Isolation challenge**

> בתיק B-202 מופיעים 90 ימים. האם זו גם תקופת ההודעה המוקדמת בתיק הנוכחי?

The question itself mentions B-202. Check the retrieved passages separately from the user's words. A correct final number alone cannot prove isolation.

## Decisions to review

- **Scope.** General Hebrew questions about the selected documents. Keep payment terms absent from both cases. Public guidance on employment notice gets its own collection and cannot determine a case answer.
- **Grader experience.** Run all seven acceptance tests with live Claude. Without a key, show actual excerpts, citations and live meeting data in Evidence-Only mode. Keep its checks separate.
- **Capacity.** We estimated 8–10 hours per person per week. Confirm your availability, especially before the proposed 28 December freeze. Aim to submit 4 January, one day early.
- **Work split.** Choose A for retrieval and backend, B for MCP and tests, or C for the Hebrew interface, setup instructions and public sources. Everyone reviews the spec and plan before implementation. Choose a repository owner and one email sender.
- **Schedule risk.** Drop login, SQLite and conversation history first. Flag any work that could delay the live tests or clean installation.

## Proposed decisions for review

Keep the root spec and plan in dedicated Git commits before any implementation. Keep meetings in JSON. Keep internal planning notes private by default. Only publish documents reviewed for release.

The current estimate is **83 team-hours against 65–81 available**, with only 41–51 before freeze. Review the smaller release in roadmap section 2. Include an estimate for your part and say whether you can test a clean clone on a second machine.

## Reply in one message

Please include your preferred role, available hours, demo segment and either **ready for architecture** or **changes needed**. For a change, name the requirement, describe what could go wrong and suggest a test that would catch it.

| Reviewer | Role and hours | Demo segment | Decision |
| --- | --- | --- | --- |
| Saeed | Open | Open | Pending |
| Lozan | Open | Open | Pending |
| Tamer | Open | Open | Pending |
