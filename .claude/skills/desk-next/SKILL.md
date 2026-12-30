---
name: desk-next
description: Identify the next ready Legal Desk assignment for a named team member when starting work, resuming or checking dependencies.
---

Read HANDOFF.md first, then AGENTS.md and the assigned member's file under docs/handoffs/. Use the confirmed owner and requested scope from the conversation or this input — $ARGUMENTS
Ask if ownership is unclear. Follow the repository session checks. This review returns findings in chat. Do not edit files, change Git state, send messages or assign commitments.

Compare the person's latest log with dependency logs, CHANGELOG.md, docs/company/02-plan.md and the updated ownership split in docs/company/02-team-plan.md. Report contradictions with the checkout. Check remote main when available. Distinguish local files from published work.

For S1 require Role B's verified L0 evidence for AT-6 and AT-7. Role C's follow-up runs independently. For L1 verify S1 on main. Before application work verify that separate commits introduced root spec.md and then plan.md on main, using git log --diff-filter=A and git show --name-only for each. Then check the task's own prerequisites.

Return one ready task, owner, scope, relevant files, dependency evidence and observable completion check. If blocked, name the missing evidence, who supplies it and the most useful independent check. Include the five recent commits and proposed handoff entry. Do not start implementation.

Use the current HANDOFF.md table and plan §9 over historical kickoff assignments. Peer approval is optional. If a prerequisite is unmerged, choose other ready work. Keep independent evidence checks.
