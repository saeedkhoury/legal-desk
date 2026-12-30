# Legal Desk agent instructions

After reading HANDOFF.md, consult [SKILLS.md](SKILLS.md) for task-specific workflows. Agents without slash commands can read the linked SKILL.md directly. Set up Claude Code once with [docs/claude-setup.md](docs/claude-setup.md).

[Start here](START-HERE.md) · [Original blue RTL gallery](docs/company/03-design/original/index.html). Use the three original screens and the current design handoff. The editorial HTML and v2 review are retired.

Start every session by reading [HANDOFF.md](HANDOFF.md). Identify whose agent you are from the user's instruction or a confirmed assignment. Use the [role mapping in the handoff](HANDOFF.md#start-a-session). If unclear, ask which of the three listed team members you represent before changing shared files. Never infer identity from the last commit.

1. Read your personal file in [docs/handoffs](docs/handoffs/), the latest entries for dependencies, [CHANGELOG.md](CHANGELOG.md) and the relevant task rows in [02-plan.md](docs/company/02-plan.md). Check the actual checkout with `git status -sb` and `git log -5 --oneline`. Initial T2 and L0 reviews on main are read-only. Return the log in chat.
2. State your owner, task ID, intended files, dependencies and completion check. Follow the user's current instructions and the approved course scope. Flag conflicts between records and the checkout. Work only on the next ready assignment. Keep other people's edits intact.
3. Respect the planning order in HANDOFF.md. Do not claim a human decision, test result, merge or teammate commitment without evidence. Never include keys, private documents or personal contact information. Get specific authorization before pushing, publishing, inviting or sending.
4. Before ending, follow the handoff procedure even if blocked. Update your personal log and explain the work and next action in chat. For read-only work or a single-file planning commit, give the log entry in chat and keep it out of that commit. Never stage the whole workspace.

Follow [independent development](HANDOFF.md#independent-development) and plan §9. Peer feedback is optional. Keep required CI, PRs, secret checks and independent evidence checks. Verify the exact revision and obtain specific user authorization before publishing or merging.
