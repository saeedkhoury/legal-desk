# Legal Desk

**Which notice period applies, and when is the next client meeting?** Legal Desk answers both parts of a Hebrew question from two independent sources. Open the signed clause to check the decision. Change the mock calendar and ask again to see the time change while the citation stays the same.

This local course prototype uses two fictional cases and a separate public collection. **Evidence-Only** runs retrieval and a read-only MCP calendar without an API key. The packaged React interface needs no Node.js.

[Run locally](#grader-path) · [Seven course checks](RELEASE.md#proof-map) · [Recorded results](test-results.md) · [Specification](spec.md) · [Plan](plan.md) · [Public sources](sources.md)

## Grader path

Start in the root of a fresh Git clone of [saeedkhoury/legal-desk](https://github.com/saeedkhoury/legal-desk). Use **Python 3.12** and [uv](https://docs.astral.sh/uv/getting-started/installation/). Check `python --version` and `uv --version`. If your Python command differs, substitute `python3.12` on macOS/Linux or `py -3.12` on Windows for `python` in the **dev.py** commands. Allow internet access for setup and the first local embedding model download.

### 1. Start in Evidence-Only

Use the block for your shell to clear inherited settings in **each terminal** used for the demo. This affects only the current shell. Use synthetic data throughout. Check that ports 8000 and 8765 are free before launching.

```sh
# macOS or Linux
unset ANTHROPIC_API_KEY LEGAL_DESK_BGE LEGAL_DESK_EXPERIMENTAL_RETRIEVAL
unset LEGAL_DESK_MEETINGS_FILE LEGAL_DESK_MCP_URL LEGAL_DESK_MCP_PORT
```

```powershell
# Windows PowerShell
Remove-Item Env:ANTHROPIC_API_KEY, Env:LEGAL_DESK_BGE, Env:LEGAL_DESK_EXPERIMENTAL_RETRIEVAL -ErrorAction SilentlyContinue
Remove-Item Env:LEGAL_DESK_MEETINGS_FILE, Env:LEGAL_DESK_MCP_URL, Env:LEGAL_DESK_MCP_PORT -ErrorAction SilentlyContinue
```

Run these commands from the clone root. Setup syncs the locked Python environment and adds a Git pre-push check. Continue to startup only if setup succeeds.

```sh
python dev.py setup --prebuilt
python dev.py start
```

Open [Legal Desk](http://127.0.0.1:8000/) when ready. Check [health](http://127.0.0.1:8000/api/health) for `EVIDENCE_ONLY` and MCP `REACHABLE`. A **partial public collection** is expected on first launch. Both cases work before restoration.

### 2. Try the combined question

Select **A-101** and paste the course question.

> מה תקופת ההודעה המוקדמת לפי ההסכם בתיק, ומתי הפגישה הבאה עם הלקוח?

| Inspect | Expected result |
| --- | --- |
| Open the first citation | **45 days** from the [signed addendum](data/mock/cases/A-101/addendum.md), page 1 §2. It explicitly overrides the contract. |
| Expand **מקורות והשוואת גרסאות** | Page 2 §4 shows **30 days** in the original contract and **60** in the unsigned draft. |
| Read the meeting and open **בדיקת מקורות** | **12 May 2030, 10:00** Israel time. Note the MCP read ID and the health page’s `index_fingerprint` and `index_builds`. Zero passages sent to a model is expected in this mode. |

**Change just the meeting.** Leave the app running. In a second terminal at the clone root, repeat the shell cleanup above. Use only a disposable demo clone. Both helpers write to the meetings file and reset replaces its entire contents.

1. Run `python dev.py set-meeting`. Ask the same question again without restarting.
2. Look for **14 May 2030, 11:30**, a new read ID and the same 45-day citation. Refresh health. Both index values should be unchanged.
3. Run `python dev.py reset-demo` to restore the fixture. Switch to **B-202** and repeat the question for **90 days** and no scheduled meeting.

Stop the app with **Ctrl+C** in the first terminal. Leave it stopped for the next step.

### 3. Complete the public collection and run the checks

Git includes the Kol Zchut passage. Under the project's reuse decision, Git holds only the National Insurance record, link and hash. **AT-7 remains blocked until both passages load.**

1. Open the National Insurance page linked in [sources.md](sources.md). Find **פיטורים**, then **הודעה מוקדמת של המעסיק על הפיטורים**.
2. Create the missing folder `data/public/local/`. Save a UTF-8 file named `btl-dismiss-notice-b1.md` there. Leave the tracked file one directory above untouched.
3. Use the four header lines below, replacing the date with your retrieval date. Replace the last line with **only the first bullet**, unchanged through its final full stop, on one line without the list marker. Keep this ignored file local and never republish its text.

```text
---
passage_id: "PUB-BTL-DISMISS:notice:b1"
retrieved: YYYY-MM-DD
---
[first bullet]
```

Use a **new, writable folder outside the clone** for each attempt. Run the folder command separately. If it fails, choose a fresh path in all three commands before continuing. Keep the output flags even when following other guides. Omitting them overwrites the tracked reports.

```sh
mkdir ../legal-desk-review-1
```

With the new folder in place, run both checks from the clone root.

```sh
python dev.py sources --sources ../legal-desk-review-1/sources.md
python dev.py acceptance --output ../legal-desk-review-1/results.md
```

| Printed collection status | Keyless acceptance with default settings |
| --- | --- |
| `complete` and two `loaded` lines | **11 PASS**, exit 0. Seven course tests plus four partial-answer checks. |
| `partial` with only Kol Zchut loaded | **10 PASS, AT-7 BLOCKED**, exit 2 if everything else passes. |

Read the console status even when `sources` exits 0. It also succeeds for a partial collection. If a hash differs, recheck the page, path and formatting. Leave the check blocked if the text has changed. Missing Kol Zchut blocks both public checks.

Acceptance starts isolated services with temporary meetings. Exit 1 indicates failure and 2 indicates incomplete coverage. Keep failed and blocked reports. Compare your rows with the [recorded keyless results](test-results.md#evidence-only--acceptance). Restart with `python dev.py start` to see the restored collection in the UI.

## What the evidence covers

The [seven checks](RELEASE.md#proof-map) cover precedence, calendar freshness, missing answers, case isolation and public citations. For AT-5, keep A-101 selected and ask the [isolation question](DEMO.md). Inspect the retrieved passages. The [recorded live trial](test-results.md#live-claude--standalone-at-5) shows the ordered outgoing IDs. A keyless run sends no model request.

The [historical batch](test-results.md) passed 11 keyless and 33 live checks on `7e8cf5c`. See [Windows retest and limits](RELEASE.md#independent-retest-of-99bdaf4) for `99bdaf4`. These scenarios measure specific behaviors. On the [original retrieval holdout](evals/retrieval-report.md#results), filtering retained a relevant top-three passage for **9 of 12** answerable questions, below the 90% target. The correct governing clause ranked first for only 7 of 12 questions. Check the citation, especially for a new phrasing.

## Troubleshooting

- **Startup** — Check access to Hugging Face on first use. A populated cache supports `HF_HUB_OFFLINE=1`. If a port is busy, identify its owner before proceeding. Avoid connecting to an unrelated running instance.
- **Calendar** — An unavailable tool differs from a successful lookup with no meeting. Check [service health](http://127.0.0.1:8000/api/health) and the [API docs](http://127.0.0.1:8000/docs).
- **Setup** — Existing custom hooks can stop setup. Preserve them and use a clean clone. Run `python dev.py scan-secrets` before pushing a feature commit.

<details>
<summary>Manual Python fallback when uv is unavailable</summary>

Create `.venv` with `python -m venv .venv` using Python 3.12 (or `py -3.12 -m venv .venv` on Windows). Activate the environment and run the following from the repository root, then run `python dev.py start` and continue with the combined question. For this install use `python` after activation, or `.venv\Scripts\python.exe` in its place on Windows. Do not use `py -3.12` or `python3.12` here, because they can install outside `.venv`.

```sh
python -c "import subprocess,sys,tomllib,pathlib; p=tomllib.loads(pathlib.Path('pyproject.toml').read_text()); subprocess.check_call([sys.executable,'-m','pip','install',*p['project']['dependencies'],*p['dependency-groups']['dev']])"
```

Prefer the locked uv path. The manual install skips the lockfile and pre-push hook.

</details>

## Optional developer paths

- **Backend** — `python dev.py test` runs lint and backend tests.
- **Source UI** — With Node 22.12+ and npm, use `python dev.py setup` in place of packaged setup. It installs and builds the frontend. In `frontend/`, run `npm run lint`, `npx playwright install chromium` and `npm test`. For integration, start the keyless app and set `LEGAL_DESK_KEYLESS_UI=1` for the test command. The [design preview](frontend/preview.html) is simulated.
- **Paid live mode** — Only with approval, supply `ANTHROPIC_API_KEY` privately in the shell before startup. The document question, selected passages and metadata go to Anthropic. Use mock data only. Keep keys out of files, screenshots and chat. The default is `claude-haiku-5-5`. Check for fallback on each answer. See [cost controls](docs/company/02-architecture.md#11-cost-estimate).
- **Paid acceptance** — With explicit authorization, the key and `LEGAL_DESK_MODEL=claude-sonnet-5-5`, use `python dev.py acceptance --live --output ../legal-desk-live-results.md` with a fresh output filename. This requests one keyless and three live runs.

<details>
<summary>Retrieval design and optional experiments</summary>

The app scopes the collection before scoring with multilingual MiniLM and character trigrams. It filters results and expands related versions. Signature and amendment metadata determine precedence. Evidence-Only uses rules. Claude can select validated evidence or abstain. MCP supplies the time independently.

Leave the experimental settings unset for grading. For optional BGE modes, run `python -m backend.kb.bge_files` in the activated project environment first. Select one setting and restart. Clear it and restart to return to defaults. Each report describes its own sample and limitations.

| Optional setting | Recorded result |
| --- | --- |
| `LEGAL_DESK_BGE=context` | [Multilingual reranker](evals/bge-report.md) reached 90.3% filtered Hit@3 and admitted 5/32 unsupported requests. |
| `LEGAL_DESK_BGE=guarded` | [Hebrew rejection checks](evals/guard-report.md) retained 52/57 relevant results and admitted 4/44 unsupported requests. |
| `LEGAL_DESK_BGE=fields` | [Field routing](evals/fields-report.md) retained 32/38 for A-101 and 34/38 for B-202, with 3/43 unsupported requests admitted. |
| `LEGAL_DESK_EXPERIMENTAL_RETRIEVAL=1` | [Separate filter experiment](evals/retrieval-followup.md) retained 41/47 and admitted 10/24 unsupported requests. No BGE setup needed. |

</details>

[Release checklist](RELEASE.md) · [Demo guide](DEMO.md) · [Architecture](docs/company/02-architecture.md)
