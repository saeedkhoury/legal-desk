# Legal Desk · Start here

[Start review 04](START-HERE.md) · [Original blue RTL gallery](docs/company/03-design/original/index.html) · [Interactive preview](docs/company/03-design/studio.html). Use the three original screens for layout and the current design handoff. The preview is the current visual reference and a simulated prototype only. The editorial HTML and v2 review are retired.

**24 December 2026 · S6 design approved by Saeed**

[S1](spec.md) and [L1](plan.md) landed separately at `6967c2b` and `714081d`. [S2 merged](https://github.com/saeedkhoury/legal-desk/pull/2) at `931b67b`. Main requires an up-to-date branch, passing ci and one approval. Use GitHub for current PR and merge status.

| Agent | Current assignment | Completion check |
| --- | --- | --- |
| [Saeed Khoury](docs/handoffs/saeed.md) | S6 / T-60 styling on feat/f4-visual-styles and T1 review | Obtain Lozan’s review. Reconcile T2 tokens with Tamer. S3 also needs T1. |
| [Lozan Amer](docs/handoffs/lozan.md) | Review [S6](frontend/S6.md) and continue L2 separately | Check the standalone preview. Start T-51 after T1. |
| [Tamer Ibrahem](docs/handoffs/tamer.md) | T1 / T-03 and separate T2 design handoff | Request both T1 reviews. After S6 merges, use the approved styles for T3. |

## Start a session

Use the current table and Git history to resume. Earlier T2 and L0 kickoff prompts are historical. The [Studio](docs/company/03-design/studio.html) remains the approved visual reference. See [Saeed’s notes](docs/handoffs/saeed.md) for the follow-up to the [design handoff](docs/company/03-design/handoff.md). Use the line for your own checkout.

- **Saeed** — “I’m Saeed. Read AGENTS.md, HANDOFF.md and docs/handoffs/saeed.md. Do my next ready task, record the outcome and explain the next handoff.”
- **Lozan** — “I’m Lozan. Read AGENTS.md, HANDOFF.md and docs/handoffs/lozan.md. Do my next ready task, record the outcome and explain the next handoff.”
- **Tamer** — “I’m Tamer. Read AGENTS.md, HANDOFF.md and docs/handoffs/tamer.md. Do my next ready task, record the outcome and explain the next handoff.”

If a teammate lacks these files, check the branch and follow [setup](START-HERE.md). For Claude Code, follow [docs/claude-setup.md](docs/claude-setup.md) once, then choose a workflow from [SKILLS.md](SKILLS.md). Do not assume a local change is visible on GitHub. When newer notes exist only locally, give the owner a copyable handoff to relay. No agent should speak for another teammate.

## Order of work

1. **Coordinate.** Tamer and Lozan accepted the 30 December target. Tamer owns T-43. Saeed retains T-42 unless Lozan agrees. Confirm remaining availability and the submission sender.
2. **Review S6.** Open [frontend/preview.html](frontend/preview.html) in Chrome from the complete checkout. The preview uses simulated data. See [the integration notes](frontend/S6.md).
3. **Keep branches separate.** Continue T1 and L2 independently. Follow [team plan §7](docs/company/02-team-plan.md) for checks before merging.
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
