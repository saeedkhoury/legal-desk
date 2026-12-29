# Course release checklist

The [README](README.md) launches the application. Root [spec.md](spec.md) and [plan.md](plan.md) retain the original reviewed planning commitments. This page records implementation differences and outstanding verification. No final release tag or submission has been made.

| Evaluation area | Implementation and evidence |
| --- | --- |
| Scope and execution | The real API replaces the historical scaffold. The original stub is available only as a test fixture. FastAPI serves the React bundle. The approved document list extension is `GET /api/documents?collection=case:A-101`. |
| Retrieval and citations | [Retrieval report](evals/retrieval-report.md), [public calibration](evals/public-report.md), and [browser integration checks](frontend/tests/integration.spec.js). The case relevance gate has a known recall limitation. |
| Independent calendar | A separate loopback MCP process reads a fresh fixture on every meeting question. The [runner](evals/acceptance.py) checks read IDs, changed time, ingestion and outage recovery. |
| Missing information | AT-4 covers both cases. AT-7 requires both public passages. R1 reports missing terms and calendar status separately. See [actual results](test-results.md). |
| Generation | The app uses the Messages API with a JSON schema and renders validated sources. Sampling controls are omitted for current model compatibility. [Cost record](docs/company/02-architecture.md#11-cost-estimate). |
| Independent development | Saeed took over integration after Tamer verified the corrected labels. The assignment table in the original plan records the earlier split. See [handoff](HANDOFF.md). |

## Candidate verification

1. Record the exact main revision with `git rev-parse HEAD`. Clone from GitHub into a new directory on a second machine. Confirm the five required root files and the mock cases. Check that the local National Insurance file and credentials are absent.
2. With no Node on PATH, run the README steps. Time the first answer including model download. Target under ten minutes. Exercise the three demo steps and record OS, Python, setup time, revision and outcome. The initial public state should be partial. Follow [sources.md](sources.md) to restore the second passage and restart.
3. Repeat in a second clean directory using Node 22.12+ and `python dev.py setup`. The packaged and locally built UI should behave identically. Test keyboard navigation and focus, native Windows contrast and a screen reader. Record any differences.
4. Run the backend tests and the keyless acceptance command. On the authorized final machine only, run paid verification as documented in the README. Keep all failed and blocked rows. Confirm three consecutive live successes. Record actual outcomes before marking the release ready.
5. Complete the two [team rehearsals](DEMO.md). Any change to the release contents requires rechecking the exact revision.

## Submission

The repository is [saeedkhoury/legal-desk](https://github.com/saeedkhoury/legal-desk). Check public access without signing in. One designated teammate sends one email, using the address and subject format in the private teacher PDF. Include all three verified full names and the repository link in the body. Do not attach code, a ZIP or the private brief. The deadline is Tuesday, 5 January 2027.

The [verified batch](test-results.md) passed on 7e8cf5c with one Evidence-Only run and three live Sonnet runs. Outstanding evidence includes a non-author second-machine run, native accessibility checks and team rehearsal times. Automation cannot certify those human checks.
