# Legal Desk: Team plan, who does what

**Status: PROPOSAL for the team, updated 2026-12-19.** Saeed requested hands-on UI/UX ownership. Teammate assignments and hours await confirmation. Companion to [02-plan.md](02-plan.md) (task IDs `T-nn` come from there) and [01-team-review.md](01-team-review.md) (the demo script and the open questions).

**Team:** Saeed Khoury · Lozan Amer · Tamer Ibrahem.

Start each session with [HANDOFF.md](../../HANDOFF.md). Use the personal work logs for [Saeed](../handoffs/saeed.md), [Lozan](../handoffs/lozan.md) and [Tamer](../handoffs/tamer.md).

## 1. The idea in one paragraph

Each person owns substantial work. We aim for at least four merged pull requests each. The first two planning commits are direct commits, excluded from that count. The work is split so that each person presents what they built in the live demo, and each person's pull requests are reviewed by a different teammate.

| | Saeed Khoury | Lozan Amer | Tamer Ibrahem |
|:--|:--|:--|:--|
| **Role** | **A**: retrieval, answering, backend, repository owner, **UI/UX and visual styling** | **B**: MCP, public sources, tests, README | **C**: Hebrew corpus, **UI/UX and React**, release checks |
| **Features** | F1 Knowledge Base and retrieval; F3 answering and Evidence-Only mode, F4 visual design and CSS | F2 MCP tool and client; F5 public collection; F6 acceptance runner | F4 Hebrew UI behavior and integration, the mock corpus; the clean-clone test |
| **Planned hours** | 31 (+1 rehearsal) | 28 (+1 rehearsal) | 24 (+1 rehearsal) |
| **First push** | `spec.md` | `plan.md` | mock corpus |
| **Demo segment** | DS-3 isolation and the Evidence Inspector (minutes 3 to 5) | DS-2 meeting update through the helper (minutes 2 to 3) | DS-1 combined answer and the conflict view (minutes 0 to 2) |
| **PRs reviewed by** | Lozan | Tamer | Saeed |

**Why this split.** The roadmap draft gave public sources to role C. We moved them to Lozan because the UI is the biggest block of work and Tamer owns the corpus and shares design with Saeed. If you prefer another split, swap, but keep the rule that each person owns at least one backend-visible deliverable and one demo segment.

Hours are estimates from [02-plan.md](02-plan.md), and the capacity warning there applies in full: the Core scope needs about 72 hours before the freeze against about 34 to 43 available at 8 to 10 hours each (counted from Fri 18 Dec to Sun 27 Dec; about 60 at 14 hours each). **The dates below are targets that this capacity cannot meet unless the team raises its hours or moves the freeze** (the CEO decision in the plan, section 1). Tell us early if you cannot make a date, so the cut order is applied on purpose and not by accident.

### UI/UX ownership · 19 December

**Saeed Khoury and Tamer Ibrahem jointly own UI/UX and design.** This split refines the delivery assignments in the original engineering plan. The original task IDs, dependencies and total estimates stay intact.

| Task | Saeed | Tamer | Joint check |
| --- | --- | --- | --- |
| T-05 · 4 h | 2 h for visual direction, Hebrew typography, spacing, color and layouts | 2 h for interaction patterns, keyboard flow, accessibility and packaging the approved screens | Review all three screens at laptop and projector sizes before approval |
| T-60 · 3 h | 1 h to implement the approved tokens, font styles and RTL layout CSS in S6 | 2 h for the React shell, client, mock mode and stylesheet integration in T3 | Check long Hebrew titles, mixed-direction IDs and times, visible focus and text zoom |
| T-61, T-62, T-64, T-65 | Own the Evidence Inspector and review visual consistency across answers and states | Own React behavior, integration, accessibility, error states and conflict view | Walk through a combined answer, missing data and service failure with Lozan’s citations |

The 3 hours moved from Tamer to Saeed are part of the existing 86 hours including upgrades and rehearsals. Core excludes 2 upgrade hours for Lozan and 3 for Tamer. T-42 and T-43 remain with Saeed unless their transfers are confirmed. Tamer packages the shared design in T2. Saeed authors the styling implementation in S6. For shared work Lozan reviews independently, and neither co-author approves their own work.

## 2. Before your first push (everyone, 15 minutes)

1. **Accept the repository invite** (Saeed sends it, section 7). The repository is public, so you can already read and clone it, but you need write access to push branches.
2. **Clone:** `git clone https://github.com/saeedkhoury/legal-desk.git`
3. **Set your Git identity to match your GitHub account**, or your commits will not count as yours:
   ```
   git config user.name "Your Full Name"
   git config user.email "<the email linked to your GitHub account, or your GitHub noreply address>"
   ```
   After your first commit, check that GitHub shows your avatar next to it.
4. **Read** [01-prd.md](01-prd.md), [02-architecture.md](02-architecture.md) and [02-plan.md](02-plan.md) once, and your own section below.
5. **Reply** in the team chat with: your confirmed role, your real weekly hours, any days you are away before 5 Jan, and whether you can test a clean clone on a second machine.

## 3. Working agreement

- **One feature or task group, one branch, one pull request.** The groups are the pushes in your table in section 5 (for example L2 is T-20 to T-22 in one pull request); every task ID in the group goes in the description's checklist. Branch names: `feat/<name>`, `docs/<name>`, `chore/<name>`.
- **Commit messages:** `<type>: <description>` with the types `feat`, `fix`, `docs`, `test`, `chore`, `refactor`.
- **Review rotation:** Saeed's pull requests are reviewed by Lozan, Lozan's by Tamer, Tamer's by Saeed. The reviewer reads the diff, runs the tests, and leaves written comments. An approval without a comment does not count.
- **Dual review:** every code pull request also gets the Claude review and the Codex inspection described in the pro-build process; the findings go in the pull request description.
- **Merge:** squash merge, after CI is green and the reviewer approves. The author clicks merge, not the reviewer. Squash keeps `main` readable and keeps the author on the commit.
- **Nobody pushes directly to `main`**, except the two planning commits in section 4. Once those two commits exist, Saeed turns on branch protection (section 7).
- **No secrets, ever.** No API key, no real client data, no private file in any commit. The key is an environment variable (`ANTHROPIC_API_KEY`) on your own machine.
- **Secret scan before every push (the repository is already public).** The scan covers **every commit you are about to push, merge commits included**, and **fails closed**: a scanner error, a missing `origin/main`, an empty range or a read failure all mean "do not push". Before the scaffold exists, run this from the repository root (it runs in a subshell, so a failure does not close your terminal) and push only if it ends with `scan clean`:

  ```
  (
    umask 077
    work="$(mktemp -d)" || { echo "no temp dir: do not push"; exit 1; }
    trap 'rm -rf "$work"' EXIT INT TERM
    set -u
    fail() { echo "$1: do not push"; exit 1; }
    git fetch -q origin main            || fail "fetch failed"
    git rev-parse --verify -q origin/main >/dev/null || fail "no origin/main"
    git log -p -m --no-color origin/main..HEAD > "$work/patch" || fail "git log failed"
    [ -s "$work/patch" ] || fail "nothing to scan"
    grep -E '^\+' "$work/patch" > "$work/added"; rc=$?
    [ "$rc" -le 1 ] || fail "grep error"
    pat='sk-ant-[A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|(API_KEY|SECRET|TOKEN|PASSWORD)[A-Za-z_]*[[:space:]]*[:=][[:space:]]*["'"'"']?[A-Za-z0-9/_+=.-]{16,}'
    n="$(grep -cE "$pat" "$work/added")"; rc=$?
    case "$rc" in
      0) fail "possible secret ($n matching lines; inspect with: git log -p -m origin/main..HEAD)";;
      1) echo "scan clean";;
      *) fail "grep error";;
    esac
  )
  ```


  The temporary files live in a private directory (mode 700, created under `umask 077`) that is removed on exit, on error and on interruption; a match reports only a **count**, never the matching line, so a credential is not echoed to the terminal. Each grep's exit status is checked on its own (0 match, 1 no match, 2 or more error), and `-m` makes `git log` print merge commits' diffs, so a secret typed during a conflict resolution is scanned. It matches key shapes and `NAME=value` assignments with a long value, so a document that only says "api key" or names `ANTHROPIC_API_KEY` passes. After the scaffold, `python dev.py setup` installs a pre-push hook that runs `dev.py scan-secrets` on the **exact ranges git hands the hook** (new branches too), reads each new commit's tree and blobs (merge commits included), distinguishes "no match" from "scanner error", and fails closed; CI scans the pull request range again and the release check scans the whole history.
- **Claude spend: $10 in total, split by machine.** Suggested split: $2 for each person's development runs (on the cheaper model) and $4 reserved on one machine (Saeed's) for the final runs, the rehearsals and the demo. Each machine's spend ledger enforces its own allowance. Do not share your key.
- **Pull request size:** one pull request per push in your table below. The two planning commits are the only direct commits to `main`.
- **Say it early.** If a task will slip by more than a day, post it in the chat the same day.

### What counts as an "important push"

A pull request that is **merged to `main`**, authored by you, that delivers one of the numbered tasks in [02-plan.md](02-plan.md), with tests where the task has code. A typo fix does not count. The ledger in section 8 tracks them.

## 4. The two planning commits (the PDF's rule: before any implementation)

The brief requires `spec.md` and `plan.md` to be written before implementation and recorded in Git **in a separate commit**. We make it two commits, in this order, with nothing else in them:

1. **Saeed:** pushes `spec.md` (T-01). The commit changes only that file.
2. **Lozan:** pulls, then pushes `plan.md` (T-02). The commit changes only that file.

Both go straight to `main`, because they come before the branch protection. The first implementation commit (the scaffold) comes after them. A grader can check this order with `git log`, so do not mix other files into either commit.

## 5. Per-person plan

### 5.1 Saeed Khoury · Backend, repository owner and UI/UX co-owner

**You own:** visual direction, typography, layout, design tokens, CSS styling, the retrieval pipeline, the conflict resolver, the Claude integration, Evidence-Only mode, the API and the Evidence Inspector.

| Push | Task | Branch and PR title | Target | Reviewer | Done when |
|:--|:--|:--|:--|:--|:--|
| **S1** | T-01 `spec.md` | direct to `main`: `docs: add spec.md` | Mon 21 Dec | Lozan reads it before pushing | One commit, one file, all the sections the PDF lists |
| **S2** | T-04 scaffold, CI, spec-kit | `chore/scaffold`: `chore: scaffold project, CI and spec-kit` | Tue 22 Dec | Lozan | CI green; `python dev.py setup` and `start` work on your machine |
| **S3** | T-10 to T-12 | `feat/f1-knowledge-base`: `feat: knowledge base ingestion and case-filtered retrieval` | Wed 23 to Thu 24 Dec | Lozan | Lint, isolation and fingerprint tests pass; retrieval report committed; ADR-004 marked Decided |
| **S4** | T-40 to T-43 | `feat/f3-answering`: `feat: conflict resolver, Claude answering, Evidence-Only mode and API` | Thu 24 Dec (target), at the latest Sat 26 | Lozan | AT-1 to AT-5 pass through Lozan's first harness (T-50a) in live mode; keyless mode passes the isolation and conflict checks |
| **S5** | T-64 | `feat/f4-inspector`: `feat(ui): Evidence Inspector` | Sun 27 Dec | Lozan | Displayed object equals the model-bound payload |
| **S6** | T-05 visual design and T-60 styling | `feat/f4-visual-styles` · Hebrew typography, tokens and RTL layout CSS | Design with Tamer before S1. CSS after S2 and T2, ahead of T3 integration | Lozan | Local fonts, RTL layout, focus and contrast match approved screens. Check again with Tamer in T3. |

**Your demo segment (DS-3, minutes 3 to 5):** stay in A-101, ask the misleading B-202 question, open the Evidence Inspector, show that every chunk is from A-101, then reset the demo data.

**Watch out:** you are on the critical path (T-10, T-11, T-40, T-41, T-43). If you are blocked, tell the team on the same day; Tamer can take T-43 and Lozan can take T-42.

### 5.2 Lozan Amer: role B (MCP, public sources, tests, README)

**You own:** the MCP server and client, the meeting helper, the public collection and `sources.md`, the eval sets, the acceptance runner and `test-results.md`, the citation viewer, and the README.

| Push | Task | Branch and PR title | Target | Reviewer | Done when |
|:--|:--|:--|:--|:--|:--|
| **L0** (research, no push) | T-30a | Hand-over notes to Saeed, then reused in L4 | Sat 19 to Sun 20 Dec | Saeed reads it | At least 2 reliable public sources opened by you, with publisher, link, access date and whether republishing is allowed; two public test questions (one answerable, one not). `spec.md` cannot be finalized without it |
| **L1** | T-02 `plan.md` | direct to `main`, after Saeed's: `docs: add plan.md` | Mon 21 Dec | Tamer reads it before pushing | One commit, one file, covers data flow, document structure, search by case, the MCP contract, work order and the test for each step |
| **L2** | T-20 to T-22 | `feat/f2-mcp`: `feat: MCP meeting tool, client and helper` | Wed 23 Dec | Tamer | Tool list shows one tool; stopping the server gives `UNAVAILABLE`; helper changes only `meetings.json` and the index fingerprint does not move |
| **L3a** | T-51 | `feat/f6-evals`: `test: eval sets for the case collections` | Wed 23 Dec (needs the corpus, T1) | Tamer | At least 20 labelled questions and at least 10 negatives per case collection and the conflict set; a second person checked the labels. The public negatives arrive with L4 |
| **L3b** | T-50a | `feat/f6-harness`: `test: first acceptance harness` | Thu 24 Dec (needs L2 and the answering stub) | Tamer | Runs AT-1 to AT-5 on its own free port with its own MCP process and meeting fixture, with the demo MCP server running at the same time; leaves the demo file untouched, also after an interrupted run |
| **L4** | T-30, T-31 | `feat/f5-public-kb`: `feat: public guidance collection and sources.md` | Thu 24 Dec | Tamer | The sources from your L0 notes are ingested as a separate collection; `sources.md` has name, publisher, link and access date; public chunks never reach a case answer |
| **L5** | T-50b, T-63 | `feat/f6-acceptance`: `feat: full acceptance runner and citation viewer` | Sun 27 Dec | Tamer | One command writes `test-results.md` with 7 rows and records, per answer, whether Claude was really invoked; every citation resolves in the UI |
| **L6** | T-70, T-71 | `docs/final-docs`: `docs: README and final spec, plan and test results` | Thu 31 Dec to Sat 2 Jan | Tamer | A non-author follows the README to the first answer |

**Your demo segment (DS-2, minutes 2 to 3):** run the helper to move the A-101 meeting to 14.05.2030 11:30, ask the same question, show a fresh MCP call and the unchanged index.

**Watch out:** the public sources must be real and checked by a human. Do not copy a page you are not allowed to republish; keep the link and the regeneration steps instead.

### 5.3 Tamer Ibrahem: role C (Hebrew corpus, **UI/UX and React**, release checks)

**You own:** the mock case documents, interaction design with Saeed, React behavior, keyboard accessibility and UI integration, the conflict view, and the final clean-clone check.

| Push | Task | Branch and PR title | Target | Reviewer | Done when |
|:--|:--|:--|:--|:--|:--|
| **T1** | T-03 | `data/mock-corpus`: `data: add mock case documents and meeting data` | Tue 22 to Wed 23 Dec (branch ready by Tue; the pull request is opened after S2 merges and the CI check is required, section 7) | **Lozan and Saeed** (wording review) | The four prescribed passages are verbatim; 6 to 8 distractor clauses; **no payment terms, no other day counts, no dates**; front-matter on every document |
| **T2** | T-05 | `docs/design-tokens`: `docs: design tokens and RTL screens` | Design approved by the user Sat 19 to Sun 20 Dec (nothing committed); committed Tue 22 to Wed 23 Dec after S2 (section 7) | Lozan | Tokens, type scale and three screens approved by the user before `spec.md` is written |
| **T3** | T-60 integration after S6, T-61 | `feat/f4-ui-shell`: `feat(ui): RTL shell and ask screen` | Thu 24 Dec | Saeed | Approved S6 styles integrated. AT-1 works through the browser against the example responses |
| **T4** | T-62, T-65 | `feat/f4-ui-states`: `feat(ui): states floor and conflict view` | Sun 27 Dec | Saeed | Keyboard-only AT-1; Lighthouse accessibility at least 95; the conflict reason is shown |
| **T5** | T-72 | `chore/release-checks`: `chore: clean-clone verification log and fixes` | Sat 2 Jan | Saeed | After Saeed commits the prebuilt UI bundle on the release-candidate revision: fresh clone of **that revision** on a second machine, without Node and then with it, stopwatch at 10 minutes or less, secret scan of the tree and history clean; the tag goes on the commit you tested |

**Your demo segment (DS-1, minutes 0 to 2):** select A-101, ask the opening question, open the signed addendum at page 1, clause 2, explain why 45 overrides 30 and why the unsigned 60 is excluded, and show the separate MCP result.

**Watch out:** the corpus is the first blocker for everyone else. Ask Claude to draft the Hebrew, then read every line yourself. Any extra number of days, any payment term or any meeting date in a document breaks the tests. The lint will catch some of these, but not wording that is wrong in a legal sense.

## 6. The week at a glance (targets, dates in Israel time)

| Day | What lands | Who |
|:--|:--|:--|
| Sat 19 to Sun 20 Dec | Public sources chosen and checked by a human (research only); Stage 2 and 3 approved by the user | Lozan; Saeed (approves) |
| Mon 21 Dec | `spec.md` then `plan.md` committed | Saeed, then Lozan |
| Tue 22 Dec | Scaffold, mock corpus, design tokens merged | Saeed, Tamer |
| Wed 23 Dec | MCP, eval sets, ingestion | Lozan, Saeed |
| Thu 24 Dec | **M1:** retrieval, public collection; AT-1 to AT-5 by script (target) | Saeed, Lozan |
| Fri 25 to Sat 26 Dec | Weekend: rest or light catch-up only | all |
| Sun 27 Dec | **M2** and the stretch checkpoint: UI, Inspector, citations, runner | all |
| **Mon 28 Dec** | **Feature freeze** | all |
| 29 Dec to Sat 2 Jan | Hardening, README, clean-clone test, rehearsals | all |
| Sun 3 Jan | Release candidate tagged; repository link checked from a private window | Saeed, Tamer |
| **Mon 4 Jan** | **Submission email, sent by a person** | the team's chosen sender |
| Tue 5 Jan | Deadline, buffer day only | |

## 7. Repository owner actions (Saeed, outside of this process)

These change settings or invite people, so you do them yourself. Replace the placeholders with the real GitHub usernames.

```
gh api -X PUT repos/saeedkhoury/legal-desk/collaborators/<lozan-username> -f permission=push
gh api -X PUT repos/saeedkhoury/legal-desk/collaborators/<tamer-username> -f permission=push
```

Branch protection is turned on in **two steps**, because the CI check cannot be required before the scaffold creates it:

1. After `spec.md` and `plan.md` are on `main`: add a rule for `main` (Settings, Branches) that requires a pull request and one approval and blocks force pushes. Do **not** require a status check yet. The scaffold pull request (S2, T-04) is the only pull request merged under this step; it carries the CI workflow and is checked by its reviewer running the tests and the scan locally.
2. After the scaffold is merged and its CI has run on `main` (the workflow also triggers on pushes to `main`, so merging S2 produces that run; the job is named `ci`): add `ci` as a required status check, choosing it from the list GitHub offers once it has run. Pull requests opened or updated after that run CI from the merge with `main`. A branch opened earlier (the corpus, the design commit) is brought up to date with `main` (the "Update branch" button) so CI runs on it before it merges. Until step 2, nothing but S2 merges.

## 8. Contribution ledger (tick when merged)

| Person | Push | Pull request | Merged on | Reviewer comment left |
|:--|:--|:--|:--|:--|
| Saeed | S1 spec.md | direct | | n/a |
| Saeed | S2 scaffold | | | |
| Saeed | S3 retrieval | | | |
| Saeed | S4 answering | | | |
| Saeed | S5 Evidence Inspector | | | |
| Saeed | S6 visual system and RTL styling | | | |
| Lozan | L1 plan.md | direct | | n/a |
| Lozan | L2 MCP | | | |
| Lozan | L3a eval sets | | | |
| Lozan | L3b first harness | | | |
| Lozan | L4 public sources | | | |
| Lozan | L5 runner and citations | | | |
| Lozan | L6 final docs | | | |
| Tamer | T1 mock corpus | | | |
| Tamer | T2 shared design and interaction handoff | | | |
| Tamer | T3 UI shell | | | |
| Tamer | T4 states and conflict view | | | |
| Tamer | T5 release checks | | | |

## 9. Rules for keeping it fair

- If one person falls behind, the others take the task, **and the pull request keeps both names** with a `Co-authored-by:` line in the commit message.
- Nobody rewrites another person's pull request without telling them. Suggest changes as review comments.
- At the freeze (28 Dec), each person confirms in the chat that their section is complete or names what is still open.
- In the submission email, all three full names appear. The Git history shows who did what; this page is the plan, not the record.
