# Legal Desk · Plan review · 20 December 2026

Start with [current assignments and agent prompts](HANDOFF.md). Lozan completed L0 privately and [spec.md](spec.md) is on main at `6967c2b`. Tamer passed §2 of the private plan. Lozan needs to revise §§7–9 and related checks before the full review. Hold implementation until the approved plan lands.

## Get the current files

From a parent folder, use a fresh checkout to keep existing work untouched.

```sh
git clone --branch main https://github.com/saeedkhoury/legal-desk.git legal-desk-review
cd legal-desk-review
git status -sb
git log -1 --oneline
```

If already on a clean main branch, run `git pull --ff-only origin main`. If the checkout is dirty or diverged, preserve it and clone into a new folder. No keys or installs are required.

Open the [three reference images](README.md) on GitHub or open [the gallery](docs/company/03-design/original/index.html) locally in a browser. For the current visual styling, open the [interactive preview](docs/company/03-design/studio.html) in Chrome (double-click the file in your checkout, no install or key). It is a simulated prototype with sample data and calls no model or server. Review the [workflow](HANDOFF.md) and [published specification](spec.md). The teacher’s PDF stays private. Use your course copy.

## Before implementation

- Saeed and Tamer review the same revised file and hash. Tamer accepted T-43. T-42 stays with Saeed unless transferred.
- Lozan publishes only `plan.md` once approved and authorized. Verify the commit on main.
- Confirm team capacity, the proposed 30 December freeze and one submission sender.

After both land, Saeed starts the scaffold, Tamer prepares the corpus and Lozan uses it for evaluation. The [workflow](HANDOFF.md) covers the remaining dependencies and closing report. Keep credentials local. No key is needed for this review.
