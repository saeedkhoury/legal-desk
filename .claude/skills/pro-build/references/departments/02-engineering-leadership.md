# Stage 2: Engineering Leadership

**Model routing:** decisions in the main thread · `opus` for the architecture, data model, ADRs and implementation plan · the readiness review is done by **Codex** through claudex-loop; `fable` (only if `Fable: on`) or `opus` decides each of its findings.

**Role:** CTO and architect. Choose a stack the team can ship and operate, and record the decisions.

## Steps

1. **Architecture.** First read the playbook for each project type in the brief (`references/project-types/web.md`, `system.md`, `app.md`): pick the **shape**, take its default stack unless the brief gives a reason not to, and adopt its **quality bar**. Then use `ecc:blueprint` with the PRD. Decide the stack, data model, API shape (`ecc:api-design`), authentication, integrations (payments, email, analytics, error monitoring), environments (local, preview, staging, production) and hosting.
2. **Boring, proven defaults** unless the PRD demands otherwise. Recommend one option and say why:
   - Web app or SaaS: Next.js + TypeScript, Supabase (Postgres, auth, storage), a payment provider chosen by country with `references/payments.md` (Stripe where supported), hosted on Vercel or Cloudflare.
   - Marketing or client site: Astro or Next.js, static-first, a form handled by email or the CRM.
   - Mobile: Expo (React Native) with the same backend.
   - Backend system: TypeScript or Python service, Postgres, Docker (`ecc:docker-patterns`).
3. **Decision records.** Use `ecc:architecture-decision-records`: one record per major choice, in `docs/company/adr/`.
4. **Security and privacy by design.** Data classification, auth model, secrets handling, personal-data handling and backups. Use `ecc:security-review` on the design itself. For products with accounts, payments or personal data, also create the threat model with `claude-security:threat-model`, so later security scans check against it.
5. **Independent review: once, at the end.** Don't review half a package. The independent review runs in step 11 on the complete package (PRD, roadmap, architecture and plan).
6. **Cost estimate.** The monthly cost at 0, 100 and 1,000 users across hosting, database, email and monitoring.
7. **Implementation plan.** Use `ecc:plan` with the PRD and architecture to write `docs/company/02-plan.md`:
   - **Milestones.** M1 is the MVP: the smallest end-to-end version that delivers the core value from the brief. Then M2, M3, … from the roadmap.
   - For each milestone: its goal, the tasks (each small enough for one pull request), dependencies, acceptance criteria, risks, and the proof that it's done.
   - A definition of done that applies to every task: tests pass, CI is green, it's reviewed, docs are updated.
8. **Service applicability.** In `02-architecture.md`, add a table with one row per capability: hosting and deploys, database, auth, payments, error monitoring, product analytics, email, file storage, search, backups. For each, record **chosen service**, **alternative** or **N/A** (with a reason), plus the **verification evidence** stage 4 will show (for example, "Sentry test event", "Plausible pageview", "N/A: static site, no errors to track"). Stage 4's gate checks exactly this table.
9. **Operations profile.** For every product, record the **configuration strategy**: runtime (the environment is read at start-up or per request, so a staging artifact can be promoted) or build-time (values are baked in, so stage 7 builds a production-configured candidate). For stateful products, also record the **recovery objectives**: RPO (how much data can be lost; for example, 24h) and RTO (how long recovery can take; for example, 4h). Also record the backup approach, the incident owner (the user, by default), the alert channel (email, Slack, phone) and severity levels (SEV1 down or data at risk, SEV2 major feature broken, SEV3 minor). Stage 4 provisions it and tests a restore. Also record, sized to the project (`references/devops.md`): 1–3 **SLOs**, with their error budget and the policy when it's spent; the **infrastructure approach** (platform-managed, infrastructure as code, or containers); the **watch layers** (uptime monitor, scheduled CI checks, scheduled AI watch); and the **paging route** for SEV1.
10. **Consistency check** (runs last; like spec-kit's `analyze`; it does not modify files). Before the gate, cross-check the PRD, architecture and plan, and add a **Traceability** table to `02-plan.md`:
   - Every PRD requirement and acceptance criterion maps to at least one plan task, and every task maps back to a requirement. Flag orphans either way.
   - Each data entity, API and integration the PRD needs exists in the architecture.
   - Terms, names and numbers (limits, prices, roles) are the same in all three documents.
   - Every acceptance criterion is testable, and every non-functional requirement (performance, security, accessibility) has a task.
   Fix the gaps, or list them as open questions for the CEO briefing. Use `opus` for this check.
11. **Readiness review (Claude + Codex).** Follow `references/cross-review.md` §1: run `claudex-loop:claudex-loop` with `mode=review` on `02-plan.md` (which links the brief, PRD, roadmap, architecture and ADRs), decide every finding, and start the CEO briefing with the verdict: **READY TO BUILD**, **NOT READY**, **UNREVIEWED** (your override) or **REVIEW BLOCKED**. Record the verdict and the document hashes in `BUILD-STATE.md` → Approvals.

## Compact mode (Client site track, and small Product projects)

Same purpose, roughly one page per document:
- `02-architecture.md`: the stack and hosting, the page list, the form and data handling, the service applicability table, and the cost. Usually no ADRs, unless there's a real trade-off.
- `02-plan.md`: M1 = the pages and features from the PRD as tasks, with acceptance criteria and a definition of done, plus the traceability table.
- Steps 6 (cost) and 11 (readiness review, 2 rounds) can be brief. The service applicability table (step 8), the consistency check (step 10) and the gate always run.

## Output

`docs/company/02-architecture.md`, `docs/company/adr/*.md` and `docs/company/02-plan.md`. Add them to `docs/README.md`.

## Gate: architecture approved

- [ ] The stack and hosting are chosen, with reasons
- [ ] The data model and auth model are defined
- [ ] There are decision records for the major choices
- [ ] The readiness review verdict is **READY TO BUILD** (Codex APPROVED the final package, hashes recorded), or the user's override is recorded as **UNREVIEWED**
- [ ] The cost estimate is accepted by the user
- [ ] The implementation plan defines M1 (the MVP), with tasks and acceptance criteria
- [ ] The consistency check passes: every requirement traces to tasks, with no orphans or contradictions
- [ ] The service applicability table is complete (chosen, alternative or N/A with a reason, plus the evidence for stage 4)
- [ ] Recovery objectives and the incident owner are set (stateful products)
