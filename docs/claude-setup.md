# Legal Desk · Claude Code setup

## Start a review today

Open the repository root in VS Code. Use a **fresh Claude Code session** so the project commands load. Start with [HANDOFF.md](../HANDOFF.md), then [SKILLS.md](../SKILLS.md). Use the prompts in HANDOFF.md. Tamer.txt and Lozan.txt are historical kickoff prompts. For S2 use the [README](../README.md) to run the examples without a key.

1. On a clean local main branch, run `git pull --ff-only origin main`. With changes or a different branch, preserve that checkout and use a fresh clone for review.
2. Run `git status -sb` and `git log -5 --oneline`. Confirm the reviewed commit. Inspect the command list by typing `/desk-` in Claude Code.
3. Run `/desk-next Tamer`, `/desk-next Lozan` or `/desk-next Saeed`. Check the result against your personal log and the latest published evidence. A missing document or an unverified source remains pending.
4. Finish with `/desk-handoff` followed by your name and task ID. Return the report to Saeed in chat. Do not commit a review log during the read-only round.

If a command is unavailable, confirm the repository root and open the matching `.claude/skills/<name>/SKILL.md` as plain instructions. Supply the same owner and task manually. A personal tool with the same name can differ from the repository version. Use the linked project file to resolve ambiguity. Never paste credentials into chat or commit local settings.

## What a clone includes

The [project catalog](../SKILLS.md) describes the Legal Desk workflows. The table below covers the bundled external skills. They are Markdown guidance. A browser, Python runtime, test libraries and a running application are separate prerequisites for actual runtime tests.

| Command | When to use it | Who uses it |
| --- | --- | --- |
| [`/pro-build`](../.claude/skills/pro-build/SKILL.md) | Resume the existing stage using BUILD-STATE.md and the current handoff. Avoid repeating kickoff. | Saeed |
| [`/liquid-glass-design`](../.claude/skills/liquid-glass-design/SKILL.md) | Consult ECC's native Apple reference only on explicit request. Use [`/desk-glass`](../.claude/skills/desk-glass/SKILL.md) for the web interface. | Saeed and Tamer |
| [`/frontend-a11y`](../.claude/skills/frontend-a11y/SKILL.md) | Check focus, keyboard paths, status announcements and labels. Verify Hebrew reading order separately. | Tamer |
| [`/react-patterns`](../.claude/skills/react-patterns/SKILL.md) | Plan component state, loading and stale response handling after planning. | Tamer |
| [`/react-testing`](../.claude/skills/react-testing/SKILL.md) | Test case switching, citations and error states at the component level. | Tamer |
| [`/e2e-testing`](../.claude/skills/e2e-testing/SKILL.md) | Design browser journeys for a running build, distinguishing simulated results from live ones. | Tamer and Lozan |
| [`/api-design`](../.claude/skills/api-design/SKILL.md) | Check endpoints against the planned OpenAPI contract. | Saeed |
| [`/fastapi-patterns`](../.claude/skills/fastapi-patterns/SKILL.md) | Review backend schemas, request validation and service boundaries. | Saeed |
| [`/python-patterns`](../.claude/skills/python-patterns/SKILL.md) | Review Python retrieval, meeting client and evaluation code. | Saeed and Lozan |
| [`/python-testing`](../.claude/skills/python-testing/SKILL.md) | Design pytest fixtures and assertions for isolation, retrieval, MCP and abstention. | Lozan and Saeed |

The project handoff governs assignments. Third-party examples cannot add product scope or authorize implementation, publishing or external services. Keep the original three RTL layouts and [approved Studio](../docs/company/03-design/studio.html) as the design references.

## Full ECC plugin, optional

The shared subset works independently. The full [ECC plugin](https://github.com/affaan-m/ECC) adds agents, hooks and integrations. Review its permissions and source first. If your machine already has `ecc@ecc`, skip installation. Otherwise, for a local opt-in from the project root, use the [Claude plugin CLI](https://code.claude.com/docs/en/discover-plugins).

```sh
claude plugin marketplace list
claude plugin list
# Skip the next command if the ecc marketplace already exists.
claude plugin marketplace add https://github.com/affaan-m/ECC --scope local
claude plugin install ecc@ecc --scope local
claude plugin list
```

Restart Claude Code and verify the installed version. The live marketplace can change. The commands above do not pin it to the bundled revision. Keep personal MCP connections, secrets and `.claude/settings.local.json` off Git. The full plugin is unnecessary for the review round.

## GitHub Spec Kit

**Initialized in S2.** The nine commands and [approved constitution](../.specify/memory/constitution.md) are included. Teammates do not need to initialize again. The [MIT license](../.specify/LICENSE) accompanies the generated files. The following instructions document the original setup. The project uses [GitHub Spec Kit](https://github.com/github/spec-kit) for feature planning. The command below was tested in a disposable directory using `uvx`, Git and the pinned CLI revision. It creates a new directory named `legal-desk-spec-preview`. Run it outside the project only if you want to inspect the generated files.

```sh
uvx --from git+https://github.com/github/spec-kit.git@8ecc1b88017b7fa048a482682d81ce0f8c18e577 specify init legal-desk-spec-preview --integration claude --script py --non-interactive
```

**Stage 4, Saeed only.** Verify the two separate planning commits on main first. S1 adds only root `spec.md` after verified L0 and Lozan's review. L1 adds only root `plan.md` after S1 and Tamer's review. Neither is generated by the preview. On the authorized scaffold branch, generate the preview outside the checkout, inspect the output and bring in only the new `.specify/` and `.claude/skills/speckit-*` directories. Stop for review on conflicting paths. Preserve all project skills and instructions. Avoid initializing over a populated checkout with force.

Open a fresh session and inspect all nine commands. Use `/speckit-constitution` for the project principles. For Stage 5, follow [the engineering plan, §5](company/02-plan.md). Use `/speckit-specify`, `/speckit-clarify`, `/speckit-plan`, optional `/speckit-checklist`, `/speckit-tasks`, `/speckit-analyze`, `/speckit-implement` and `/speckit-converge` on the assigned feature branch. Keep feature documents in `specs/NNN-name/`. Check branch selection and paths before generation. Review the result against the root requirements and architecture.

## Provenance and updates

- [Pro-build revision 94a32ad](https://github.com/saeedkhoury/pro-build/tree/94a32adb4aa9258bc64d06fcc8744b4999f5aec3/skills/pro-build) includes the workflow map and reference library. [MIT license](third-party/pro-build-LICENSE.txt).
- [ECC 2.2.3 revision 3f14a10](https://github.com/affaan-m/ECC/tree/3f14a103a8694e51c1df9a806217a6d0b5f7a6f7/skills) supplies the nine reference skills above. [MIT license](third-party/ECC-LICENSE.txt).
- The project marks Pro-build and the native Liquid Glass reference for manual invocation and adds project scope notes. Preserve these adaptations on refresh. Review upstream Markdown and licenses, verify names and links, then check command discovery from a clean clone. Never copy an entire personal Claude configuration.
