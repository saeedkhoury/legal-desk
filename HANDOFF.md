# Legal Desk · Start here

[Start review 04](START-HERE.md) · [Original blue RTL gallery](docs/company/03-design/original/index.html) · [Interactive preview](docs/company/03-design/studio.html). Use the three original screens for layout and the current design handoff. The preview is the current visual reference and a simulated prototype only. The editorial HTML and v2 review are retired.

**20 December 2026 · Stage 3 design approved, refined visual reference added · No application implementation yet**

Lozan’s L0 report is the remaining prerequisite for S1. Each agent should read its own linked page, then the latest dependency notes. The table is the starting assignment. Use newer verified entries and actual Git history to resume work.

| Agent | Do now | Deliver to | What unlocks next |
| --- | --- | --- | --- |
| [Saeed Khoury](docs/handoffs/saeed.md) | S6 / T-05 · Revised design approved. Collect verified L0. | [Approved decisions](docs/company/03-design/saeed-visual-spec.md) for Tamer and Lozan. Working notes: [prep packet](docs/handoffs/saeed-prep.md). | Check AT-6 and AT-7 against Lozan’s report before S1. |
| [Lozan Amer](docs/handoffs/lozan.md) | L0 / T-30a · Check two Hebrew public sources and define AT-6 and AT-7. | Saeed gets links, passage locations, reuse notes and expected outcomes. | After S1 lands, write L1. |
| [Tamer Ibrahem](docs/handoffs/tamer.md) | T2 / T-05 · Review returned against 51bd681. Check that draft-only §5 is free in the provisional documents before T1. | Saeed gets a screen-by-screen issue list and proposed fixes. | After both planning commits, prepare T1 and package T2. |

## Start a session

On main use [Tamer](Tamer.txt) or [Lozan](Lozan.txt). Saeed has selected the exact original screens and, on 20 December, approved the refined [Liquid Glass Studio preview](docs/company/03-design/studio.html) as the visual reference (open the file in Chrome, no install). Tamer’s T2 report has been reviewed. Lozan verifies sources. Use the [updated design handoff](docs/company/03-design/handoff.md) for outstanding checks.

Paste one line into the agent working in **your own checkout**. Use the linked full prompts for the initial read-only reviews.

- **Saeed** — “I’m Saeed. Read AGENTS.md, HANDOFF.md and docs/handoffs/saeed.md. Do my next ready task, record the outcome and explain the next handoff.”
- **Lozan** — “I’m Lozan. Read AGENTS.md, HANDOFF.md and docs/handoffs/lozan.md. Do my next ready task, record the outcome and explain the next handoff.”
- **Tamer** — “I’m Tamer. Read AGENTS.md, HANDOFF.md and docs/handoffs/tamer.md. Do my next ready task, record the outcome and explain the next handoff.”

If a teammate lacks these files, check the branch and follow [setup](START-HERE.md). For Claude Code, follow [docs/claude-setup.md](docs/claude-setup.md) once, then choose a workflow from [SKILLS.md](SKILLS.md). Do not assume a local change is visible on GitHub. When newer notes exist only locally, give the owner a copyable handoff to relay. No agent should speak for another teammate.

## Order of work

1. **Review now.** Stage 1 was approved on 18 December. Stage 2 proceeded under an explicit unreviewed override. Saeed approved the revised design on 19 December. Implementation checks remain open. The team has not confirmed hours, a 30 December freeze or transfers of T-42 and T-43. Those tasks stay with Saeed for now. Aim to submit 4 January, ahead of 5 January 2027.
2. **Planning only.** After L0 verification, Saeed prepares root `spec.md` for Lozan to read. S1 is one commit containing only that file. After S1 is present on main, Lozan prepares root `plan.md` for Tamer to read. L1 is a second commit containing only that file. Verify each with `git show --name-only <commit>`. No application code before both. Keep handoffs and logs out of both commits.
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
