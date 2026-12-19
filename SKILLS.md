# Legal Desk skills

Start with [HANDOFF.md](HANDOFF.md) for the current assignment. Use this guide to pick a workflow. [AGENTS.md](AGENTS.md) governs ownership and delivery. A skill cannot change an assignment or approve a decision.

## Choose a project skill

In Claude Code, enter a command from the project root. Include the owner's name and any scope after the command. In another agent, open the linked instructions and give it the same input in plain language.

| When | Skill and example | Responsible person | What comes back in chat |
| --- | --- | --- | --- |
| Starting a session or waiting on someone | [`/desk-next Saeed`](.claude/skills/desk-next/SKILL.md) | Each member for their own work | One ready task, prerequisites, files, completion check and Git evidence |
| Verifying public sources or reviewing the returned L0 report | [`/desk-sources Lozan L0`](.claude/skills/desk-sources/SKILL.md) | Lozan verifies, Saeed reconciles | Two source rows, AT-6 citation, AT-7 absence check and outstanding human checks |
| Reviewing Studio, keyboard behavior or the draft clause | [`/desk-design Tamer T2 follow-up`](.claude/skills/desk-design/SKILL.md) | Tamer handles interactions and accessibility. Saeed handles styling | Reproducible findings and proposed owners, with untested items marked |
| Checking a requirement or reviewing run evidence | [`/desk-checks Saeed AT-2 AT-5`](.claude/skills/desk-checks/SKILL.md) | Lozan owns test reporting. Each member can inspect their area | Expected versus observed behavior, mode, evidence and missing checks |
| Ending work, including a blocked session | [`/desk-handoff Tamer T2`](.claude/skills/desk-handoff/SKILL.md) | The current owner | A dated log entry and the next person's first action |
| Reviewing web styling, glass surfaces, focus, contrast or the 1280 × 720 fit | [`/desk-glass Saeed Studio 1280 × 720`](.claude/skills/desk-glass/SKILL.md) | Saeed leads styling. Tamer leads behavior and accessibility | Findings against the approved Studio, split into approved, proposed and untested, with owners |
| Reviewing retrieval, case isolation, conflict resolution, citations or the Evidence Inspector | [`/desk-rag Lozan AT-1 AT-5`](.claude/skills/desk-rag/SKILL.md) | Saeed owns retrieval. Lozan owns test reporting | Each rule verified, contradicted or untested, with the payload or trace that shows it |
| Reviewing the meeting tool, its freshness or its failure handling | [`/desk-mcp Saeed AT-2`](.claude/skills/desk-mcp/SKILL.md) | Saeed owns the server. Lozan reports the run | Tool contract, Israel-time output, no-cache proof and failure states |
| Checking S1, L1 or the Spec Kit feature flow | [`/desk-spec Lozan S1 draft`](.claude/skills/desk-spec/SKILL.md) | Saeed writes S1. Lozan reads it and writes L1. Tamer reads L1 | Required sections, single-file commit evidence and the Stage 4 Spec Kit gate. It writes neither file |
| Before any commit or push | [`/desk-publish Saeed <paths>`](.claude/skills/desk-publish/SKILL.md) | The person who authorizes the publish | Staged names, privacy, links, protected files and secret-scan verdict, plus the exact commands |
| Setting up a new checkout or finding why a command is missing | [`/desk-doctor Tamer`](.claude/skills/desk-doctor/SKILL.md) | Each member for their own machine | What is present, what is missing and the exact command the setup file prescribes |

These are read-only workflows by instruction. They grant no extra permissions. They can be selected by Claude from their descriptions or invoked directly. Running one does not install plugins, execute the acceptance suite, update a shared log or publish anything.

## Shared setup

Set up Claude Code once per machine by following [docs/claude-setup.md](docs/claude-setup.md). It is the only place for setup commands, project-local skills, the Claude plugin set and the Spec Kit CLI instructions. Run only the commands that file lists, in its order. Then open Claude Code in the project root and run `/desk-doctor <your name>` to see what is present and what is missing. Spec Kit is initialized at Stage 4 (the scaffold, S2 and T-04). Do not run its init command earlier.

If the setup file is not on your checkout yet, run `git fetch origin main` and `git merge --ff-only origin/main`, then read it again. A project command that does not appear after setup can still be followed by opening its linked SKILL.md and giving the same input in plain language.

## Current review round

- **Saeed** — Start with `/desk-next Saeed`. When Lozan returns L0, attach the report and use `/desk-sources Saeed reconcile L0`. Resolve any unsupported claims before drafting S1.
- **Tamer** — Use `/desk-design Tamer T2 follow-up` with [Studio](docs/company/03-design/studio.html) and the provisional documents if available. Report the §5 check and open design decisions from the [prep packet](docs/handoffs/saeed-prep.md).
- **Lozan** — Use `/desk-sources Lozan L0`. Personally verify the two links and passages before signing off. Return section 3.1 of the packet in chat.

Close with `/desk-handoff` and your name and task ID. Follow the log rules in HANDOFF.md. Only verified L0 blocks S1. S1 introduces root `spec.md` alone. L1 introduces root `plan.md` alone after S1 lands. Application work follows both commits and each task's dependencies.

## Optional personal skills

These names were found in Saeed's personal skills directory. Availability varies by machine. The eleven project workflows above work without them. Project-local copies and the licensed external dependencies are listed in [docs/claude-setup.md](docs/claude-setup.md). Choose the smallest relevant aid and follow the active assignment.

| Skill | Job and when to use it |
| --- | --- |
| `pro-build` | Coordinate a planned stage transition. Resume the recorded stage without repeating kickoff. |
| `using-superpowers` | Review the personal workflow conventions at session start. |
| `brainstorming` | Explore an unresolved product choice before agreeing on requirements. |
| `writing-plans` | Break approved requirements into steps. Lozan owns the L1 deliverable. |
| `executing-plans` | Work through an approved plan after dependencies clear. |
| `apple-design` | Refine glass, depth and motion within the approved Studio layout. |
| `apple-hig-review` | Critique interaction consistency, legibility and accessible alternatives. |
| `impeccable` | Polish spacing, typography and visual hierarchy during a design pass. |
| `ui-ux-pro-max` | Compare UI patterns when a design question remains open. |
| `professional-web` | Plan a standalone marketing site. Outside the current course app. |
| `playwright-skill` | Exercise browser flows and measure layouts when a preview or running build exists. |
| `context7-mcp` | Look up library APIs when implementation details depend on a version. |
| `test-driven-development` | Start an authorized feature or bug fix with a failing test. |
| `systematic-debugging` | Isolate a reproducible failure before changing code. |
| `verification-before-completion` | Collect fresh evidence before reporting that a task passed. |
| `requesting-code-review` | Prepare completed work and context for its reviewer. |
| `receiving-code-review` | Check feedback against evidence before applying revisions. |
| `using-git-worktrees` | Isolate implementation work when an independent checkout is useful. |
| `finishing-a-development-branch` | Review integration options after tests pass. Publication requires authorization. |
| `dispatching-parallel-agents` | Coordinate independent investigations when delegation is authorized. |
| `subagent-driven-development` | Divide approved implementation steps when delegation is authorized. |
| `opus-review-loop` | Run an optional model review cycle when requested and budgeted. |
| `llm-council` | Compare outside model opinions only with authorization for sharing and cost. |
| `find_skills` | Discover an optional capability missing from the checkout. |
| `writing-skills` | Author or refine a repeatable workflow and test its instructions. |
| `strix-pentest` | Specialized security testing. Outside this project's review workflow. |

## Maintain the catalog

Each project command lives in `.claude/skills/<command>/SKILL.md`. Keep the folder name and frontmatter name identical. Describe when to select it, the inputs, evidence required, expected output and boundaries. Update its table row in the same change. Keep personal plugins and credentials out of the repo.

Check a new command in a fresh Claude Code session by typing its prefix. If missing, confirm the checkout contains the linked file and skills are enabled. Test a normal case and a missing-evidence case. For example, absent provisional documents must leave §5 pending. A screenshot alone cannot establish AT-5 isolation.

See [Claude Code skills documentation](https://code.claude.com/docs/en/skills) for discovery and invocation controls.
