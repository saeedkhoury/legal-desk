---
name: desk-spec
description: "Check Legal Desk planning deliverables: S1 spec.md, L1 plan.md, the single-file commit rules, the brief's required sections and the Spec Kit feature flow, without writing either file."
---

Read HANDOFF.md first, then AGENTS.md and the assigned member's file under docs/handoffs/. Use the confirmed owner and requested scope from the conversation or this input — $ARGUMENTS
Ask if ownership is unclear. Follow the repository session checks. This review returns findings in chat. Do not edit files, change Git state, send messages or assign commitments. Never create root spec.md or plan.md; those are the owners' deliverables.

Read the "Order of work" in HANDOFF.md, docs/company/02-team-plan.md rows S1, S2 and L1, docs/company/01-traceability.md (M-18 and M-19), docs/company/02-plan.md section 5, docs/handoffs/spec-draft.md and docs/handoffs/saeed-prep.md section 2. If the course brief is present locally, read only its page 3 on the two documents, and never copy any contact detail from it.

For the S1 draft or published spec.md, mark each item verified, missing or untested:
- Role B's L0 report is verified first: links, real access dates, passage boundaries, reuse notes, and AT-6 and AT-7 outcomes written from the verified passages.
- The sections the brief requires: user, problem, in scope, out of scope, usage scenarios and verifiable acceptance results. All seven acceptance inputs appear with expected results, the four prescribed passages appear verbatim, and no payment term, extra notice period, meeting date or conflicting amendment is invented.
- It never contradicts the PRD or the architecture. Draft-only expectations are labelled. The premium interface is a differentiator, not a brief requirement.
- S1 is one commit containing only root spec.md, with root-relative links. Verify with `git show --name-only <commit>`. No handoff or log is in it. Role B reads the exact draft before it is pushed.

For the L1 draft or published plan.md:
- S1 is already on main. L1 is a second, separate commit containing only root plan.md. Role C reads it before it is pushed.
- It covers the sections listed in the L1 row of the team plan, and its tasks, owners and dependencies agree with docs/company/02-plan.md. Unconfirmed hours, freeze and transfers stay marked provisional.
- No application code exists before both commits. Check with `git log --diff-filter=A --name-only` for each file.

For Spec Kit: the CLI is initialised at Stage 4 (the scaffold, S2 and T-04), never before. Before that, report any Spec Kit scaffolding (for example a `.specify/` or `specs/` directory) as early. Afterwards each large feature runs on its own `feat/` branch through specify, clarify, plan, tasks, analyze, implement and converge, then a pull request. Feature documents live in `specs/NNN-name/` and never contradict the PRD or the architecture. A feature document does not replace root spec.md or plan.md.

Report per item: expected, observed, evidence, status and next owner. If a draft is absent, say which deliverable is pending. Do not guess its content.

Check original S1 and L1 using their introduction commits. A later authorized workflow amendment does not change their history. Follow current plan §9 for PRs.
