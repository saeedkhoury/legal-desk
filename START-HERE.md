# Legal Desk · Independent development

Read the [workflow and current assignments](HANDOFF.md) before choosing a task. Start from main and use a feature PR. Peer feedback is optional. CI and independent evidence checks remain required.

## Get the current files

From a parent folder, use a fresh checkout to keep existing work untouched.

```sh
git clone --branch main https://github.com/saeedkhoury/legal-desk.git legal-desk-review
cd legal-desk-review
git status -sb
git log -1 --oneline
```

On an existing clean main checkout use `git pull --ff-only origin main`. Preserve work in other checkouts.

Follow [the S6 walkthrough](frontend/S6.md) and compare against [Studio](docs/company/03-design/studio.html) and the [three original layouts](docs/company/03-design/original/index.html). The preview needs no key or installation. The teacher’s PDF stays private.
