# Legal Desk · Scaffold · 24 December 2026

See [current assignments](HANDOFF.md). Both planning commits are on main. S2 is the first implementation review.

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

## Next steps

Use [the README](README.md) for scaffold checks on the S2 branch or after its merge. Keep the corpus separate until S2 merges and ci is required. Confirm team capacity, the proposed 30 December freeze and one submission sender.
