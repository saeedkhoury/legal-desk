# Legal Desk

A Hebrew RTL assistant for checking case documents and upcoming meetings. Saeed approved the [revised design](docs/company/03-design/saeed-visual-spec.md) on 19 December 2026. Lozan verified the sources privately. The [specification](spec.md) and [implementation plan](plan.md) are on main. This scaffold serves examples for UI and test development. `dev.py start` also runs the real meeting server, but `/api/ask` stays an example stub with no documents, index, MCP call, API key or model until T-43 connects them.

## Run the example API

Use Git, Python 3.12 and uv in a clean clone of the scaffold. Use `python3.12` or Windows `py -3.12` in place of `python` if needed.

```sh
python dev.py setup
python dev.py test
python dev.py start
```

Setup installs locked dependencies in .venv and a local Git pre-push hook. It refuses to overwrite custom hooks. Open [health](http://127.0.0.1:8000/api/health) and [the interactive API](http://127.0.0.1:8000/docs). In POST /api/ask choose an example, then Try it out and Execute. For R1 try this request.

```json
{"collection":"case:A-101","question":"מהם תנאי התשלום בהסכם ומתי הפגישה הבאה עם הלקוח?"}
```

Expect missing payment information and a separate scheduled meeting. Responses marked `is_stub` are examples even when simulating LIVE with `X-Stub-Generation: live`. Use [the contract tests](tests/test_api.py) for exact inputs. Stop with Ctrl+C. The Studio preview below runs separately.

Before pushing a committed branch, run `python dev.py scan-secrets`. The manual check compares against freshly fetched origin/main. The hook checks outgoing branch updates to origin, using main for new branches. An empty range, unsupported ref, shallow history or failed read blocks the push. Review files manually too. This pattern scan cannot detect every secret or private document.

## Meeting server (MCP)

`python dev.py start` now runs the meeting server on 127.0.0.1:8765 next to the API, and Ctrl+C stops both. Run it alone with `python dev.py mcp`. It exposes one read-only tool, `get_next_meeting(case_id)`, and reads `data/mock/meetings.json` again on every call. Set `LEGAL_DESK_MEETINGS_FILE` or `LEGAL_DESK_MCP_PORT` to use another file or port. The backend client reads `LEGAL_DESK_MCP_URL`. The example API does not call it yet: T-43 connects it.

Change the meeting from outside the tool, with the server still running:

```sh
python dev.py set-meeting   # AT-2: A-101 moves to 14.05.2030 11:30
python dev.py reset-demo    # restore the starting state from meetings.initial.json
```

Use `--file` to edit a copy instead, and `--case`, `--at "YYYY-MM-DD HH:MM"` or `--none` for other changes. Times are Israel time, and the offset comes from the time zone.

## Planned release behavior

Live mode will send questions and submitted passages to Claude. Use fictional data only.

### Public sources

A clean installation starts with the Kol Zchut passage alone, so the public collection is incomplete. AT-7 also needs the National Insurance passage, which cannot be stored in Git.

1. Open its link in [sources.md](sources.md) and go to פיטורים → הודעה מוקדמת של המעסיק על הפיטורים.
2. Copy the first bullet through its final full stop, unchanged.
3. Create `data/public/local/btl-dismiss-notice-b1.md`. Start it with front matter that has `passage_id: "PUB-BTL-DISMISS:notice:b1"` and `retrieved:` with today's date, then paste the bullet on the next line. See sources.md for the exact layout.
4. Run `python dev.py sources`, then restart.

The command checks both passages against their recorded hashes, regenerates `sources.md` and reports which passages loaded, which are missing and which need a new human check. Keep the local file out of Git. The public index and public mode arrive with T-31.

## Design references

**[Start here](START-HERE.md)** · [Current assignments and prompts](HANDOFF.md) · [Seven scenarios](spec.md)

| Question | Answer | Compare |
| --- | --- | --- |
| [![Question](docs/company/03-design/original/01-question.png)](docs/company/03-design/original/01-question.png) | [![Answer](docs/company/03-design/original/02-answer.png)](docs/company/03-design/original/02-answer.png) | [![Compare](docs/company/03-design/original/03-comparison.png)](docs/company/03-design/original/03-comparison.png) |

Saeed approved the S6 design on 24 December 2026. Open [frontend/preview.html](frontend/preview.html) locally from the full checkout in Chrome. The page loads local styles and fonts and uses simulated answers without a server or API key. See [the walkthrough and integration notes](frontend/S6.md), [original Studio](docs/company/03-design/studio.html) and [design decisions](docs/company/03-design/handoff.md).
