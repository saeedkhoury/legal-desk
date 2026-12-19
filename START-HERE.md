# Legal Desk · Team review · 19 December 2026

Tamer returned T2 against **51bd681**. Lozan’s L0 remains open. The initial review instructions below are retained for reference. Copy [Tamer’s prompt](Tamer.txt) or [Lozan’s prompt](Lozan.txt) into your agent. The first review is read-only. Return the report to Saeed in team chat with your weekly hours, unavailable days, whether 30 December works for a freeze and your answer on the proposed task transfer.

## Get the current files

From a parent folder, use a fresh checkout to keep existing work untouched.

```sh
git clone --branch main https://github.com/saeedkhoury/legal-desk.git legal-desk-review
cd legal-desk-review
git status -sb
git log -1 --oneline
```

If already on a clean main branch, run `git pull --ff-only origin main`. If the checkout is dirty or diverged, preserve it and clone into a new folder. No keys or installs are required.

Open the [three reference images](README.md) on GitHub or open [the gallery](docs/company/03-design/original/index.html) locally in a browser. For the current visual styling, open the [interactive preview](docs/company/03-design/studio.html) in Chrome (double-click the file in your checkout, no install or key). It is a simulated prototype with sample data and calls no model or server. Review the [workflow](HANDOFF.md) and [draft specification](docs/handoffs/spec-draft.md). The teacher’s PDF stays private. Use your course copy.

## Tamer · T2

Read [your task](docs/handoffs/tamer.md) and [the four design decisions](docs/company/03-design/handoff.md). Compare the four required passages against your own course PDF. Send back the following.

- Decisions 1–4 — agree or propose a change for each
- Screen / interaction / issue / severity / proposed fix
- Missing states and proposed keyboard path, including focus return
- A-101 original, addendum, draft and B-202 — page, clause, exact wording checked or pending
- Can you take T-43? Include capacity and blockers.

## Lozan · L0

Follow [your source checklist](docs/handoffs/lozan.md). Personally check both candidates. Send back the following.

- For each source — publisher, title, link, actual date, section, exact boundaries, reuse terms or local reconstruction steps
- AT-6 — Hebrew question, expected answer and supporting passage
- AT-7 — Hebrew question, absence checked across both excerpts, expected refusal and zero citations
- Can you take T-42? Include capacity and blockers.

## Saeed · S6 then S1

- [x] Verified all three GitHub accounts have write access.
- [x] Selected the three original screens and sent the decision to Claude Code.
- [ ] Confirm team hours and who will handle submission. Leave T-42 and T-43 with Saeed until agreed.
- [x] Reviewed Tamer’s T2 against 51bd681. See the [revised design handoff](docs/company/03-design/handoff.md).
- [x] Saeed approved the [six revised design choices](docs/company/03-design/saeed-visual-spec.md) on 19 December 2026. The initial application layout checks follow implementation.
- [x] Saeed approved the refined [Liquid Glass Studio preview](docs/company/03-design/studio.html) on 20 December 2026 as the visual reference. Simulated prototype only. The open points (accent colour, typeface, live regions) are in the [design handoff](docs/company/03-design/handoff.md).
- [ ] Reconcile Lozan’s evidence with AT-6 and AT-7. Resolve any differences against the course brief.
- [ ] Finalize the draft as root spec.md after those checks. Get Lozan’s review. Keep only spec.md in the first planning commit.
- [ ] Once on main, give Lozan the commit ID. Lozan writes plan.md, Tamer reviews it and the second planning commit contains only plan.md.

After both land, Saeed starts the scaffold, Tamer prepares the corpus and Lozan uses it for evaluation. The [workflow](HANDOFF.md) covers the remaining dependencies and closing report. Keep credentials local. No key is needed for this review.
