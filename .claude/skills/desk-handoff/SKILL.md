---
name: desk-handoff
description: Prepare a Legal Desk end-of-session log, blocker report or teammate handoff when work stops or changes owners.
---

Read HANDOFF.md first, then AGENTS.md and the assigned member's file under docs/handoffs/. Use the confirmed owner and requested scope from the conversation or this input — $ARGUMENTS
Ask if ownership is unclear. Follow the repository session checks. This review returns findings in chat. Do not edit files, change Git state, send messages or assign commitments.

Inspect git status -sb, git diff --stat, git diff --cached --stat and relevant commits. Inspect untracked filenames separately. Never print secrets or private material. Verify publication against remote main before reporting a push. Distinguish local, staged, committed and published work.

Follow the closing template in HANDOFF.md. Draft the dated personal entry in chat with owner, task, status, scope, checks and untested items, delivery evidence, blocker and next owner. Include an exact first action and observable completion condition. Provide a short copyable message for the recipient if requested.

Keep read-only and single-file planning entries in chat. For other work identify the owner's log for the parent session to update. Never edit another member's log or imply a human approved a recommendation.

Record the exact PR head, merge SHA and main CI separately. Optional peer feedback can arrive later. Report pending label verification and release checks independently.
