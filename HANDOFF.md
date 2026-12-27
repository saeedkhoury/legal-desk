# Legal Desk · Start here

[Start here](START-HERE.md) · [Original blue RTL gallery](docs/company/03-design/original/index.html) · [Interactive preview](docs/company/03-design/studio.html). Use the three original screens for layout and the current design handoff. The preview is the current visual reference and a simulated prototype only. The editorial HTML and v2 review are retired.

## Independent development

Saeed approved this workflow on 27 December 2026. It replaces earlier PR sign-off instructions, including the historical engineering plan and older personal checklists. Use [plan §9](plan.md) for dependencies. Check GitHub and the latest owner log before starting. A review request alone never blocks work.

1. Work on your own feature branch from updated main after prerequisites merge. If a dependency is pending, choose another ready task or prepare tests. Coordinate transfers before editing another owner’s work.
2. Check the diff, run lint and automated tests, commit only intended paths, then run `python3.12 dev.py scan-secrets` before every push. Stop on any failure. Open a PR with task IDs, evidence, limitations and known risks. Ask for optional feedback when useful. Address concrete defects regardless of who finds them.
3. Keep PRs mandatory on main with zero required approvals, strict required `ci`, administrator enforcement and no force pushes or deletions. The author or Saeed may squash-merge a ready, current PR after verifying the exact head and successful checks. Pin the merge to that SHA. Recheck after every update. No direct pushes or bypasses. Agents still need the user’s specific publication authorization.
4. Verify the merge SHA and CI on main. Record the link, checks, remaining gaps and next owner. Label verification by a second person, human source checks, second-machine release testing and live acceptance evidence remain independent requirements.

## Current assignments

S1 and L1 landed separately at `6967c2b` and `714081d`. [S3 search](https://github.com/saeedkhoury/legal-desk/pull/6) and [T-40 resolution](https://github.com/saeedkhoury/legal-desk/pull/8) are on main at `72dca9e` and `0c9766b`.

| Owner | Ready work | Completion check |
| --- | --- | --- |
| [Saeed](docs/handoffs/saeed.md) | T-42 Evidence-Only. T-12 after verified T-51 merges. | Keyless isolation and conflict tests. Report calibration separately from the frozen holdout. |
| [Lozan](docs/handoffs/lozan.md) | Refresh [T-51](https://github.com/saeedkhoury/legal-desk/pull/7) and coordinate with Tamer. T-30/T-31 can proceed independently. | Confirm each label has a real second check before merging T-51. T-50a follows T-51. |
| [Tamer](docs/handoffs/tamer.md) | Verify T-51 labels and group separation. Continue T3 under specs/001-f4-ui-shell/. | Mark only checked rows. Test the RTL shell, keyboard behavior and stale responses. |

## Start a session

Use the current table and Git history to resume. Earlier T2 and L0 kickoff prompts are historical. The [Studio](docs/company/03-design/studio.html) remains the approved visual reference. See [Saeed’s notes](docs/handoffs/saeed.md) for the follow-up to the [design handoff](docs/company/03-design/handoff.md). Use the line for your own checkout.

- **Saeed** — “I’m Saeed. Read AGENTS.md, HANDOFF.md and docs/handoffs/saeed.md. Do my next ready task, record the outcome and explain the next handoff.”
- **Lozan** — “I’m Lozan. Read AGENTS.md, HANDOFF.md and docs/handoffs/lozan.md. Do my next ready task, record the outcome and explain the next handoff.”
- **Tamer** — “I’m Tamer. Read AGENTS.md, HANDOFF.md and docs/handoffs/tamer.md. Do my next ready task, record the outcome and explain the next handoff.”

If a teammate lacks these files, check the branch and follow [setup](START-HERE.md). For Claude Code, follow [docs/claude-setup.md](docs/claude-setup.md) once, then choose a workflow from [SKILLS.md](SKILLS.md). Do not assume a local change is visible on GitHub. When newer notes exist only locally, give the owner a copyable handoff to relay. No agent should speak for another teammate.

## Order of work

1. **Coordinate.** Tamer and Lozan accepted the 30 December target. Tamer owns T-43. Saeed retains T-42 unless Lozan agrees. Confirm remaining availability and the submission sender.
2. **Integrate.** Use the [S6 preview](frontend/preview.html) and [integration notes](frontend/S6.md). The preview uses simulated data. Tamer owns T-43. Run AT-1 through AT-5 and R1 on its branch before merge. Report keyless checks separately.
3. **Release.** Lozan records actual results. Saeed prepares the release bundle. Tamer checks the exact revision on a second machine. All rehearse and confirm one submission sender.

## End every session

Append a dated entry to **your own** page using the template below. Update its current task and next action. Do not rewrite another member’s history. In a planning-only or read-only session return the entry in chat instead of mixing files into the commit. Give the next owner the exact dependency and evidence. A receiving agent verifies that evidence before starting.

```text
Date / owner / task / status (in progress, blocked, ready for review, merged)
What changed and why — files, decision and user-visible effect
Verification — command or manual check, result, anything untested
Delivery — local only, branch, PR or verified commit
Blocker — who can resolve it and what is needed, or none
Next — owner, task ID, first action and observable completion condition
```

In chat, explain in everyday language what you did, how you checked it and what the next person should do first. Include any decision the human must make. Do not stop at “done.”

The personal pages track work in progress. [CHANGELOG.md](CHANGELOG.md) tracks shared outcomes. Each agent proposes one changelog line in its handoff. Saeed consolidates accepted changes with the task ID and evidence, avoiding concurrent edits to the shared file. Keep local drafts separate from shipped work.

## References

[Project state](BUILD-STATE.md) · [Requirements and tests](docs/company/01-traceability.md) · [Design handoff](docs/company/03-design/handoff.md) · [Architecture](docs/company/02-architecture.md)

The course brief controls mandatory requirements. The dated gate record in BUILD-STATE.md supersedes older draft headings. The original engineering estimates remain historical. Use the team plan for S6 and T2 ownership. Escalate any other conflicting instructions to the affected owner.
