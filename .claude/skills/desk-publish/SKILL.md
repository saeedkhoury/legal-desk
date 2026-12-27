---
name: desk-publish
description: Check whether a named set of Legal Desk files is safe to commit and push to main, covering staged names, privacy, links, retired files, hash-bound files and the secret scan. Reports readiness only.
---

Read HANDOFF.md first, then AGENTS.md and the assigned member's file under docs/handoffs/. Use the confirmed owner and requested scope from the conversation or this input — $ARGUMENTS
Ask if ownership is unclear. Follow the repository session checks. This review returns findings in chat. It reports readiness. Do not stage, commit, push, send messages or edit files. Committing and pushing need the user's explicit authorization for those exact paths.

Start with `git fetch origin main`, `git status -sb` and the count of commits behind origin/main. Work from the list of paths the user authorized, and list every path explicitly. Do not rely on shell word splitting of a variable, which fails in zsh, and never use `git add -A`, `git add .` or a whole directory. Report any authorized path that is not modified or does not exist, and any modified path that was not authorized.

Check each item and mark it clean, blocked or untested:
- **Names.** The staged list (`git diff --cached --name-only`) equals the authorized list exactly. The retired editorial mockups, their css, fonts and review folders, editorial-handoff.md, the course PDF, personal settings files and anything under a teammate's log stay out. If a teammate's file changed on disk, say so and leave it.
- **Diff.** `git diff --cached --check` is clean. Read the diff, not only the names, and flag content that claims a human decision, a test result or a teammate commitment without evidence.
- **Privacy.** Scan the added lines of the staged diff for email addresses, teammate account names, key shapes, tokens, absolute home paths and contact details. A scan that errors or is given no paths is not a pass. Say what it scanned.
- **Links.** Every relative link in the changed files resolves. Name any link that points at a file another person is still publishing.
- **Protected files.** Check the four hashes in BUILD-STATE.md. S1 and L1 each introduced one root file. Later explicitly authorized workflow updates must preserve the original commits and course scope.
- **Secret scan.** Run the fail-closed scan from the team plan ("Secret scan before every push") against the outgoing range after the commit exists. A scanner error, a missing origin/main, an empty range or a read failure means do not push.
- **Identity.** The commit uses the noreply address the user gave, not a personal email.

Check the independent development procedure in HANDOFF.md. Verify the feature head equals its remote branch, the PR targets main and required ci passed on that head. Zero approvals are required. After squash merge, verify the new SHA on main and its own CI run.

Return the verdict, the evidence for each item and the exact commands for the user to run. Say plainly what was not checked.
