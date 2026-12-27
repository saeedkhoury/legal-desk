---
name: desk-doctor
description: Check that a Legal Desk checkout has the shared Claude setup described in docs/claude-setup.md and report what is missing, without installing anything.
---

Read HANDOFF.md first, then AGENTS.md and the assigned member's file under docs/handoffs/. Use the confirmed owner and requested scope from the conversation or this input — $ARGUMENTS
Ask if ownership is unclear. Follow the repository session checks. This review returns findings in chat. Do not edit files, change Git state, install anything, run a setup command, send messages or assign commitments.

First read docs/claude-setup.md. It is the only source for setup commands, plugin names, versions and licences. If the file is missing from this checkout, check the remote main SHA with `git ls-remote origin refs/heads/main`, and report the setup as pending. Never guess commands or invent a dependency.

Check each item and mark it present, missing or untested:
- **Checkout.** On main, up to date with origin/main, clean apart from the owner's own work. Report `git status -sb` and the last five commits.
- **Project skills.** Every folder under .claude/skills/desk-* has a SKILL.md whose frontmatter `name` equals the folder name and which has a one-line `description`. Each appears in the SKILLS.md table. AGENTS.md and CLAUDE.md link SKILLS.md, and the entry prompts link docs/claude-setup.md.
- **Setup file.** Compare the checkout with the dependencies docs/claude-setup.md lists, in the order it lists them. Use read-only checks such as a version flag or a directory listing. Verify the eleven desk skills, Pro-build and nine bundled ECC skills. External plugins are optional. From S2 onward, check the nine speckit-* skills and .specify/memory/constitution.md.
- **Slash commands.** Use available session evidence. If a command cannot be confirmed, mark discovery untested and proceed using its SKILL.md directly.
- **Personal material.** No personal settings, local settings, keys, tokens or personal skill folders are tracked or staged. Environment variables hold keys, never files in the repo.
- **Stage gate.** Verify that S1 and L1 landed separately before the Stage 4 scaffold. Feature files belong under specs/ and must preserve the root planning files.
- **Gates intact.** No root spec.md or plan.md exists before S1 and L1, and the four hash-bound planning documents match BUILD-STATE.md.

Return one table of items with status, evidence and owner, then the next action for each missing required item. Do not run it for them.

When GitHub access permits, verify mandatory main PRs, zero required approvals, strict ci, administrator enforcement and disabled force pushes and deletions. Distinguish missing access from a failed check.
