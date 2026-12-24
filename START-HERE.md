# Legal Desk · S6 review · 24 December 2026

See [current assignments](HANDOFF.md). S2 merged at 931b67b. To review S6 before merge, check out the PR branch in a separate folder and open [frontend/preview.html](frontend/preview.html) locally. Keep all sibling files in place.

## Get the current files

From a parent folder, use a fresh checkout to keep existing work untouched.

```sh
git clone --branch feat/f4-visual-styles https://github.com/saeedkhoury/legal-desk.git legal-desk-review
cd legal-desk-review
git status -sb
git log -1 --oneline
```

After the S6 merge, use main instead. Preserve existing work in other checkouts.

Follow [the S6 walkthrough](frontend/S6.md) and compare against [Studio](docs/company/03-design/studio.html) and the [three original layouts](docs/company/03-design/original/index.html). The preview needs no key or installation. The teacher’s PDF stays private.
