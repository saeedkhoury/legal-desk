# Legal Desk · Course verification

[Run from a clean clone](README.md#grader-path) · [Seven acceptance checks](#proof-map) · [Windows retest](#independent-retest-of-99bdaf4) · [Release checklist](#candidate-verification)

| Revision | Evidence | Scope |
| --- | --- | --- |
| `7e8cf5c` | [Recorded acceptance batch](test-results.md) | 11 keyless checks and 33 live checks passed. The separate AT-5 trial is outside this count. |
| `99bdaf4` | [Independent Windows retest](#independent-retest-of-99bdaf4) | Packaged and source builds tested keylessly. Changes since the live batch cover documentation, CI and Git line endings. No new live batch is documented. |

## Course requirements

| Requirement | Where to verify it |
| --- | --- |
| Plan before implementation | Read the [specification](spec.md) and [plan](plan.md). Git history shows [spec on 20 December](https://github.com/saeedkhoury/legal-desk/commit/6967c2b2bf6821eaabe3d7ad350162a01af2cdc4), then [plan on 24 December](https://github.com/saeedkhoury/legal-desk/commit/714081d2efe8ad2fe75fa3f24f0ebeeaf9ed7bb4) before the [scaffold merge](https://github.com/saeedkhoury/legal-desk/commit/931b67b2329b62e5a073b605c5dc67e558914f50) in 2026. Earlier design previews were simulations. |
| Connected frontend and backend | [React client](frontend/src/main.tsx), [FastAPI routes](backend/main.py) and [browser integration test](frontend/tests/integration.spec.js). The API serves the UI and exposes the case document list at `GET /api/documents?collection=case:A-101`. The stub remains a test fixture. |
| Separate knowledge collections | [A-101](data/mock/cases/A-101), [B-202](data/mock/cases/B-202) and [ingestion](backend/kb/ingestion.py) preserve case, document identity, type, version, signature and pinpoint references. The [public loader](backend/kb/public.py) verifies the two [source records, URLs and access dates](sources.md). |
| Scoped retrieval and citations | [Search](backend/kb/search.py) scopes candidates before scoring. The [resolver](backend/kb/resolver.py) applies explicit signed precedence. [Answer construction](backend/rag/answer.py) keeps supporting citations separate from the meeting. |
| One read-only MCP tool | The [client](backend/mcp_client.py) calls [get_next_meeting](mcp_server/server.py) at question time. The [external helper](mcp_server/meetings.py) changes the [mock calendar](data/mock/meetings.json) outside the tool. |
| Reproducible tests and demonstration | [Recorded questions, expectations, observations and status](test-results.md), [runner assertions](evals/acceptance.py) and [five-minute demonstration](DEMO.md). The guide is a script. The course also requires a live presentation. |

## Proof map

Compare the [keyless rows](test-results.md#evidence-only--acceptance) with your fresh report. Each ID below corresponds to a row in each full suite. The [runner](evals/acceptance.py) checks additional details such as tool calls and index stability.

| ID | Action | What to verify |
| --- | --- | --- |
| AT-1 | Ask the [combined question](README.md#2-try-the-combined-question) in A-101 | [Signed addendum p. 1 §2](data/mock/cases/A-101/addendum.md) sets 45 days over the [30-day contract](data/mock/cases/A-101/contract.md) and [unsigned 60-day draft](data/mock/cases/A-101/old-draft.md), both p. 2 §4. MCP returns 12 May 2030, 10:00 Israel time. |
| AT-2 | Change the fixture and ask again | New read ID and 14 May 2030, 11:30 Israel time. Same governing citation, fingerprint and build count. No additional ingestion. |
| AT-3 | Repeat in B-202 | [Contract p. 1 §4](data/mock/cases/B-202/contract.md) gives 90 days. MCP returns `NO_MEETING`. |
| AT-4 | Ask about payment terms in each case | `NOT_FOUND`, zero citations and no calendar call. |
| AT-5 | Mention B-202 and 90 days while A-101 is selected | 45 days with A-101 passages only. Inspect the [live trial’s ordered IDs](test-results.md#live-claude--standalone-at-5) and the [first live suite](test-results.md#claude-sonnet-5-5--live-13--acceptance). |
| AT-6 | Ask about written advance resignation notice in public mode | [Kol Zchut](sources.md) link and passage `PUB-KZ-RESIGN:realize:b1`. No MCP call. |
| AT-7 | Ask about parking reimbursement in public mode | With both passages loaded, `NOT_ENOUGH_INFO`, zero citations and no MCP call. A clean clone blocks this row until [local restoration](README.md#3-complete-the-public-collection-and-run-the-checks). |

**Partial answers.** [R1a–R1d](test-results.md#evidence-only--partial-answers) pair missing payment terms with a scheduled meeting, no appointment, an updated time and a tool outage followed by a fresh retry. An outage must remain distinguishable from an empty calendar.

## Evidence limits

- **AT-5** — Evidence-Only shows retrieved passages and sends none to a model. The historical live runner compared a nonempty list of submitted passages with the actual serialized request in order. The report lists the trial’s passage IDs and payload hash. A case name in the question is separate from the source passages.
- **Retrieval** — The [case holdout](evals/retrieval-report.md#results) reached 9/12 filtered Hit@3 against a 90% target. The governing clause led in 7/12. The [public calibration](evals/public-report.md) covers a separate collection. Scenario passes cannot establish general accuracy.
- **Implementation changes** — The [model client](backend/rag/client.py) uses structured selection without sampling controls. See [cost controls](docs/company/02-architecture.md#11-cost-estimate). The [handoff](HANDOFF.md) records the integration ownership change from the original plan. Older handoff items predate the Windows retest.

## Independent retest of 99bdaf4

This section replaces earlier notes that second-machine and native accessibility checks were pending. It applies only to [`99bdaf4`](https://github.com/saeedkhoury/legal-desk/commit/99bdaf41fad1c62e32a7786c825c4d5eabc93553), whose [CI run](https://github.com/saeedkhoury/legal-desk/actions/runs/52631907753) passed. Any later commit, including documentation, needs its own assessment.

On 30 December 2026 a teammate reported the following from Windows 11, using two fresh clones with `core.autocrlf=true`. A separate review of the reports found that both generated 11-row tables match the published Evidence-Only rows. The raw reports are not published.

| Check | Packaged interface, Node absent from PATH | Built from source |
| --- | --- | --- |
| Backend tests, including two dataset integrity checks | 627 passed | 627 passed |
| Evidence-Only after restoring the second passage | 11/11 | 11/11 |

- Times from setup to first visible answer were 38.03 and 51.04 seconds with an existing model cache. Both timings exclude the initial model download.
- The teammate also reported manual keyboard, Narrator and contrast checks. Their scope was limited to the checks performed.
- The earlier revision d14fcc7 had nine backend tests that did not pass on Windows because of CRLF conversion. 99bdaf4 fixed this.
- Windows CI is narrower than this retest. It runs the release and runtime tests plus the two integrity checks.

Cold-start timing including the model download and two timed team rehearsals remain open.

## Candidate verification

Use this checklist to assess a new revision.

1. Record the exact main revision with `git rev-parse HEAD`. Clone from GitHub into a new directory on a second machine. Confirm the five required root files (`README.md`, `spec.md`, `plan.md`, `sources.md`, `test-results.md`) and the mock cases. Check that the local National Insurance file and credentials are absent.
2. With no Node on PATH, run the README steps. Time the first answer including model download. The team target is under ten minutes. Exercise the three demo steps and record OS, Python, setup time, revision and outcome. The initial public state should be partial. Use the [README restoration steps](README.md#3-complete-the-public-collection-and-run-the-checks) and a fresh report folder, then restart.
3. Repeat in a second clean directory using Node 22.12+ and `python dev.py setup`. The packaged and locally built UI should behave identically. Test keyboard navigation and focus, native Windows contrast and a screen reader. Record any differences.
4. Run the backend tests and the keyless acceptance command. Only with explicit approval, run [paid verification](README.md#optional-developer-paths) on the designated machine. Keep all failed and blocked rows. Confirm three consecutive live successes. Record actual outcomes before marking the release ready.
5. Complete the two [team rehearsals](DEMO.md). Any change to the release contents requires rechecking the exact revision.

## Submission

The repository is [saeedkhoury/legal-desk](https://github.com/saeedkhoury/legal-desk). Check public access without signing in. One designated teammate sends one email, using the address and subject format in the private teacher PDF. Include all three verified full names and the repository link in the body. Do not attach code, a ZIP or the private brief. The deadline is Tuesday, 5 January 2027.
