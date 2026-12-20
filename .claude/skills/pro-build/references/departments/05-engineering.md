# Stage 5: Engineering

**Model routing:** merge approvals and the MVP demo in the main thread · `sonnet` runs each feature or fix cycle · `haiku` for codebase search, lint and build fixes, fixtures · `opus` for hard bugs after one failed attempt and reviews of risky pull requests.

**Role:** the engineering team. Ship the backlog in small, tested, reviewed increments.

## First pass: the MVP foundation

Build **milestone M1** from `docs/company/02-plan.md`. Use `ecc:orch-build-mvp` with the PRD, architecture, plan and design system, on a feature branch, opening a pull request to `main`. Before the demo, run a **convergence check** (like spec-kit's `converge`): compare the code with every M1 requirement and acceptance criterion in the PRD and `02-plan.md`. Add anything unbuilt, partly built or wrong as new M1 tasks, build them, and repeat until nothing remains. Then report **"✅ M1 converged"** with the evidence. Use `sonnet` for the check, and `opus` if it's disputed or unclear.

When M1 is merged and converged, show the user the running MVP (a preview URL, or local run steps) and confirm before moving on to M2 and the backlog. Run the same convergence check at the end of every milestone.

## Each cycle: one backlog item, one branch, one pull request

| Work | Workflow |
|:--|:--|
| New feature | `ecc:orch-add-feature` |
| Change to existing behaviour | `ecc:orch-change-feature` |
| Bug | `ecc:orch-fix-defect` |
| Refactor | `ecc:orch-refine-code` |
| Broken build | `ecc:build-fix` |
| Production error | `sentry:sentry-debug-issue` (or the chosen alternative), then `ecc:orch-fix-defect`. If it's urgent, ship it as a **Hotfix** release (stage 7) and follow the incident runbook (stage 4) |

**Large features: spec-kit mode.** If `BUILD-STATE.md` says `Spec mode: spec-kit`, then any feature that is large (several components, multiple days of work, or unclear requirements) follows `references/spec-kit.md` instead of the cycle below: specify → clarify → plan → tasks → analyze → implement → converge, then the same pull-request and merge steps. Small features and fixes always use the normal cycle.

For each cycle:

1. Pick the next task from the current milestone in `02-plan.md` (or the top of the backlog), then restate its acceptance criteria. At the start of stage 5 and of each milestone, confirm the readiness approval is still valid (`references/cross-review.md` §1: the document hashes are unchanged); if not, the plan is NOT READY until it's re-reviewed.
2. Branch `feat/<slug>` or `fix/<slug>`.
3. Run the workflow: tests first, then implementation, then review.
4. **If analytics applies** (stage 2's table): add the feature's analytics events with the chosen tool (PostHog by default), and a feature flag for risky features (`posthog:instrument-feature-flags` or the alternative). If analytics is N/A, skip this step and say so.
5. **UI changes:** check them in a real browser first, with the Playwright plugin at desktop and mobile widths (or `ecc:browser-qa`), and run `/impeccable polish` on the changed screens if Impeccable is installed. Then open a pull request with a summary, a test plan and screenshots. CI must pass. Run the checks fresh before saying the item is done (operating rule 8).
6. **Dual review (Claude + Codex):** follow `references/cross-review.md` §2. Claude reviews with `ecc:code-review` in a fresh context, and a fresh Codex session inspects the branch through claudex-loop (`Dual review: every PR` by default). Put both sets of findings in one table, fix the accepted ones, and re-inspect the new snapshot. If Codex isn't available, label the pull request **single review**; risky changes wait for Codex or your logged override.
7. **Merge (level B):** show both review results, then ask "Merge PR #<n>?" and merge only on an explicit yes for that pull request; log it in `BUILD-STATE.md` → Approvals. The merge deploys to **staging only**. Mark the item done. A merge that changes code or configuration invalidates any open release candidate (stage 7's invalidation policy).

One feature per session. Offer `ecc:save-session` at the end.

## Bug-triage loop

Bugs are tracked all the time, and fixed through the same safe path as features. **Nothing is fixed in production unattended** (operating rule 15): the agent prepares each fix, and you approve the merge.

**When it runs:**
- At the start of every `/pro-build` session from stage 5 on: a short list of what's new since the last session.
- In the daily AI watch report, if that layer is set up (`references/devops.md` §4): a ranked list of new and regressed bugs.
- In the weekly review (stage 9), in full.
- Any time with `/pro-build bugs`.
- **Automatically, overnight**, if the **auto-fix loop** is on (`references/devops.md` §4): it runs steps 1–3 unattended and leaves **draft** pull requests for your review. You still merge each one.

**1. Collect** from every source that applies: the error monitor (Sentry by default: new, regressed and high-volume issues; `sentry:sentry-debug-issue`), issues opened by the scheduled CI check, uptime incidents, mobile crash reports, support messages and user reports, store reviews, and SEO regressions from the weekly search-visibility check (stage 9).

**2. Triage.** Merge duplicates, then give each bug a severity:

| Severity | Meaning | Response |
|:--|:--|:--|
| **S1** | Down, data at risk, security, or payments broken | Incident runbook (stage 4) and a **Hotfix** release (stage 7), now |
| **S2** | A core flow is broken for many users | Fix this week, ahead of features |
| **S3** | A side flow is broken, or there's a workaround | Into the backlog, ranked by users affected |
| **S4** | Cosmetic | Batch with related work |

Record each bug in `BUILD-STATE.md` → **Bug queue**: an ID (`B-…`), the source link, first seen, users affected, severity, status and the fix pull request.

**3. Fix**, one bug per branch (`fix/<slug>`):
- Find the root cause first, with `superpowers:systematic-debugging` (no fix before the cause is known), using `sentry:sentry-debug-issue` for the evidence and `ecc:agent-introspection-debugging` for unclear causes.
- **Reproduce it with a failing test**, then fix it with `ecc:orch-fix-defect`. The test stays, so the bug can't come back silently.
- Open a pull request with the dual review (`references/cross-review.md` §2). Merging is your explicit yes (level B), and it deploys to staging only. It reaches production in the next release, or as a Hotfix for S1.

**4. Verify after release:** the issue stops occurring (mark it resolved in that release in the error monitor), and it hasn't come back after 7 days. If it regresses, reopen the same `B-…` entry, with severity one level higher.

Never close a bug without evidence (a passing regression test and no new events), and never hide errors to make the numbers look better.

## Gate: per feature

- [ ] Acceptance criteria are met and shown (tests, screenshots or a preview URL)
- [ ] CI is green; Claude's review and Codex's inspection of the final snapshot are done (or the pull request is labelled single review), and their findings are fixed or rejected with a reason
- [ ] Analytics events exist for the feature's metric, if analytics applies (stage 2's table); otherwise N/A
- [ ] The user explicitly approved merging this pull request (level B, logged); it deployed to staging only
