# Legal Desk

A local Hebrew assistant for lawyers working with two fictional cases. Ask a contract question and a calendar question in one sentence. Open the signed clause behind the answer, inspect the evidence, or switch to a separate public collection.

[Specification](spec.md) · [Plan](plan.md) · [Sources](sources.md) · [Test results](test-results.md) · [Demo guide](DEMO.md)

## Run in three steps

Start in a Git clone. Install Python 3.12 and [uv](https://docs.astral.sh/uv/getting-started/installation/) first. For example, run `python -m pip install uv` and ensure `uv --version` works. On macOS use `python3.12` and on Windows use `py -3.12` if needed. Internet access is needed for dependencies and the first local embedding model download.

1. Run `python dev.py setup --prebuilt`. This installs the locked Python environment and a Git pre-push secret check. The packaged React interface requires no Node installation. To rebuild from source instead, use Node 22.12+ with npm and run `python dev.py setup`.
2. Choose a mode. Leave `ANTHROPIC_API_KEY` unset for **Evidence-Only**. For paid live calls, supply it through your local shell environment before starting. Live mode sends the document question, selected passages and their metadata to Anthropic. Keep keys out of files, screenshots and chat. Use mock material only.
3. Run `python dev.py start`. When the servers are ready, open [Legal Desk](http://127.0.0.1:8000/). Stop both with Ctrl+C. The API and MCP listen on loopback at ports 8000 and 8765. [API documentation](http://127.0.0.1:8000/docs) and [service status](http://127.0.0.1:8000/api/health) are available while running.

If uv cannot be installed, create `.venv` with `python -m venv .venv`. Activate the environment and run the following from the repository root, then use step 3.

```sh
python -c "import subprocess,sys,tomllib,pathlib; p=tomllib.loads(pathlib.Path('pyproject.toml').read_text()); subprocess.check_call([sys.executable,'-m','pip','install',*p['project']['dependencies'],*p['dependency-groups']['dev']])"
```

Prefer the locked uv path. A manually created environment lacks the pre-push hook.

## Try the combined question

Select A-101 and ask **מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח?**

The signed amendment specifies 45 days. Open the comparison to see why the original 30-day provision and unsigned 60-day draft do not govern. The calendar reads the meetings file independently. In a second terminal run `python dev.py set-meeting`, ask again and check the new time. Run `python dev.py reset-demo` to restore the demonstration fixture. B-202 has a 90-day provision and no meeting.

The application selects the collection before scoring. It combines a local multilingual MiniLM embedding with character trigrams, filters candidates and expands related versions. Signature and amendment metadata determine precedence. Evidence-Only quotes sources by rules. Claude can select whole sentences and validated relationships or abstain. The model cannot write the calendar time. Open בדיקת מקורות to distinguish retrieved, submitted and excluded passages. An empty submitted list is expected in Evidence-Only.

**Known retrieval limitation.** The [frozen experiment](evals/retrieval-report.md) found relevant passages in the top three for 12 of 12 answerable holdout questions. Filtering retained 9 of 12, below the 90% target. The correct governing topic ranked first for only 7 of 12. Always inspect citations. The application is a course prototype for synthetic records.

**Optional field routing.** After the BGE setup below, set `LEGAL_DESK_BGE=fields` before starting the server. Leave the other experimental filter unset. Unset the variable and restart to restore the default. On fresh Hebrew wording, field routing retained 32/38 relevant results for A-101 and 34/38 for B-202. It admitted 3/43 unsupported requests. This missed the combined target. [Audit and limitations](evals/fields-report.md).

**Optional Hebrew rejection checks.** With the BGE setup below, set `LEGAL_DESK_BGE=guarded` and restart. On the same fresh questions, filtered retrieval held at 52/57 (91.2%) while unsupported admissions fell from 5/44 to 4/44. [Comparison and limits](evals/guard-report.md).

**Optional multilingual reranker.** After setup, run `python -m backend.kb.bge_files` in the activated project environment and set `LEGAL_DESK_BGE=context` before startup. Leave the other experimental filter unset. The reranker achieved 90.3% filtered Hit@3 on fresh answerable Hebrew questions but admitted evidence for 5/32 unsupported requests. See [setup, results and limitations](evals/bge-report.md).

**Experimental Hebrew filter.** Set `LEGAL_DESK_EXPERIMENTAL_RETRIEVAL=1` before starting the server to try it. Unset the variable and restart to restore the default. On a separate paired test, both retained 41/47 relevant results. The experiment admitted 10/24 unsupported requests versus 20/24 for the default. See the [comparison and limitations](evals/retrieval-followup.md).

## Public information

A clean clone includes the verified Kol Zchut passage. National Insurance allows no text in this repository under the project’s reuse decision. The app displays a partial collection notice and AT-7 is blocked until the second passage is present.

Open the National Insurance link in [sources.md](sources.md). Under פיטורים and הודעה מוקדמת של המעסיק על הפיטורים, copy only the first bullet through its final full stop. Create `data/public/local/btl-dismiss-notice-b1.md` with the following structure. Replace the date and placeholder with the actual retrieval date and unmodified text.

```text
---
passage_id: "PUB-BTL-DISMISS:notice:b1"
retrieved: YYYY-MM-DD
---
[first bullet]
```

Run `python dev.py sources` and restart. Both passages must match their reviewed hashes. If verification fails, inspect the source again. Keep the local file out of Git. An unavailable Kol Zchut record blocks both public tests.

## Verification

[Recorded results](test-results.md) cover the Evidence-Only baseline and three consecutive live Claude Sonnet 5.5 runs on 7e8cf5c. All 44 checks passed.

- `python dev.py test` runs lint and backend tests. CI includes an isolated real MCP process with a deterministic test encoder. The old example server is isolated under `backend.stub`.
- `python dev.py acceptance --output local-results.md` starts separate processes with temporary meeting data, real embeddings and no key. Keep the output option to preserve the published report. Exit 0 means the requested checks passed, 1 indicates failure, 2 indicates incomplete coverage. Evidence-Only cannot certify live model behavior.
- For approved paid final verification only, set `LEGAL_DESK_MODEL=claude-sonnet-5-5` and provide a key in the environment. Run `python dev.py acceptance --live --output local-live-results.md` for one keyless run and three live runs. The default development model is `claude-haiku-5-5`. [Budget details](docs/company/02-architecture.md#11-cost-estimate) cover the per-user ledger at `~/.legal-desk/spend.json`. Failed, invalid or over-budget generations show explicit fallback states.
- Frontend developers run `npm ci`, `npm run lint`, `npm run build`, `npx playwright install chromium` and `npm test` in `frontend/`. For real integration start the keyless server first, then set `LEGAL_DESK_KEYLESS_UI=1` for the test command.
- The [standalone design preview](frontend/preview.html) contains simulated controls. Use the running app for evaluation.

## Troubleshooting

If the first start stalls, check access to Hugging Face and wait for the model to finish downloading. With a warm model cache, `HF_HUB_OFFLINE=1` permits offline startup. Free occupied ports before restarting. A calendar outage produces an explicit unavailable state. A missing key still permits real retrieval and live calendar reads. If Git has a custom hook, setup preserves it. Integrate the scan manually or use a new clone. Use `python dev.py scan-secrets` before pushing a feature commit.

See [release checks](RELEASE.md), [team handoff](HANDOFF.md) and [architecture](docs/company/02-architecture.md) for current limitations and verification steps.
