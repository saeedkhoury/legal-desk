# Legal Desk · Start here

[Start review 04](START-HERE.md) · [Original blue RTL gallery](docs/company/03-design/original/index.html) · [Interactive preview](docs/company/03-design/studio.html). Use the three original screens for layout and the current design handoff. The preview is the current visual reference and a simulated prototype only. The editorial HTML and v2 review are retired.

**20 December 2026 · L1 planning review · Implementation waits for the plan commit**

Lozan personally verified both public sources and reuse terms in his private L0 report. AT-6 and AT-7 were retained. [S1 Revision 3](spec.md) landed on main in `6967c2b`. The private L1 draft (SHA-256 prefix `f9a86157`) needs changes. Tamer passed §2 only. Neither full approval is recorded.

| Agent | Current assignment | Completion check |
| --- | --- | --- |
| [Saeed Khoury](docs/handoffs/saeed.md) | Review L1 / T-02 §§7–9 and coordinate T-05. | Check the revised API and merge order against S1, then reply on the exact revision. |
| [Lozan Amer](docs/handoffs/lozan.md) | Revise L1 and return the draft, hash and summary of changes. | Obtain both reviewers’ approval of the same file before publishing. |
| [Tamer Ibrahem](docs/handoffs/tamer.md) | Review the revised plan, including the T-43 API assignment he accepted. | Confirm the full revision. Keep the provisional corpus and UI checks separate from runtime results. |

## Start a session

Use the current table and Git history to resume. Earlier T2 and L0 kickoff prompts are historical. The [Studio](docs/company/03-design/studio.html) remains the approved visual reference. See [Saeed’s notes](docs/handoffs/saeed.md) for the follow-up to the [design handoff](docs/company/03-design/handoff.md). Use the line for your own checkout.

- **Saeed** — “I’m Saeed. Read AGENTS.md, HANDOFF.md and docs/handoffs/saeed.md. Do my next ready task, record the outcome and explain the next handoff.”
- **Lozan** — “I’m Lozan. Read AGENTS.md, HANDOFF.md and docs/handoffs/lozan.md. Do my next ready task, record the outcome and explain the next handoff.”
- **Tamer** — “I’m Tamer. Read AGENTS.md, HANDOFF.md and docs/handoffs/tamer.md. Do my next ready task, record the outcome and explain the next handoff.”

If a teammate lacks these files, check the branch and follow [setup](START-HERE.md). For Claude Code, follow [docs/claude-setup.md](docs/claude-setup.md) once, then choose a workflow from [SKILLS.md](SKILLS.md). Do not assume a local change is visible on GitHub. When newer notes exist only locally, give the owner a copyable handoff to relay. No agent should speak for another teammate.

## Order of work

1. **Resolve the review.** Tamer accepted T-43 and the 30 December freeze target. Saeed retains T-42 unless Lozan accepts a transfer. Confirm remaining availability, team freeze and submission sender. Aim to submit 4 January, ahead of 5 January 2027.
2. **Finish planning.** S1 was a single-file commit. Once approved and authorized, Lozan publishes only root `plan.md` in the separate L1 commit. Verify the filenames with `git show --name-only <commit>` and confirm main contains it. Keep coordination updates separate. No implementation before both planning files land.
3. **After L1.** Saeed prepares the scaffold and example API contract. Tamer can prepare corpus and approved design branches. Lozan prepares evaluation cases once the corpus exists. Merge scaffold first, then bring branches up to date and run CI. Deliver coordination documents separately when authorized.
4. **Integrate.** Follow the task dependencies in the [engineering plan](docs/company/02-plan.md) and the revised UI split in the [team plan](docs/company/02-team-plan.md). Saeed supplies the API stub before Lozan’s first harness. Tamer integrates Saeed’s styles. The team checks the same seven live scenarios and reports keyless checks separately.
5. **Release.** Lozan records actual results including failures. Saeed prepares the release UI bundle. Tamer verifies the clean clone. All rehearse the three demo segments. The team confirms one sender and checks repository access before submission.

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
