# Workflow map: from idea to a live product

**Read this at the start of every session, right after `BUILD-STATE.md`.** It tells you, for any moment in a project: where you are on the road, which workflow to run, which agent does the work on which model, what proves it's done, and who approves. The stage playbooks hold the detail; this file is the map that connects them.

Read order: `BUILD-STATE.md` (where are we?) → this map (what runs now, and who does it?) → the stage playbook (`references/departments/<nn>-*.md`) → the project-type playbook (`references/project-types/<type>.md`).

---

## 1. Session start: decide what to do

```
Is there a BUILD-STATE.md?
├── No  → Kickoff (references/kickoff.md). Ask before anything else. No documents, no code.
└── Yes → Read it: track, stage, last gate, open approvals, bug queue, next step.
          ├── An earlier gate is unapproved → finish that gate first.
          ├── Stage 5 or later → show what's new in the bug queue (one short list).
          ├── The user named a command → route it with the command table (SKILL.md).
          ├── The user described a task → route it with the task router (section 5).
          └── Otherwise → continue the "next step" recorded in BUILD-STATE.md.
Announce: "Using pro-build v2. Stage <n>: <department>."
```

---

## 2. The road

```
 IDEA
  │
  K  Kickoff ─────────── Brief approved ............ (you approve)
  0  Founder Office ──── Go / no-go ................ (you approve)   Startup track only
  1  Product ─────────── Spec approved: PRD, roadmap
  2  Eng Leadership ──── Architecture approved + READY TO BUILD (Codex readiness review)
  3  Design ──────────── Design approved
  4  Platform / DevOps ─ Pipeline green: repo, CI, preview + staging, services in test mode
  5  Engineering ─────── M1 (MVP) converged and demoed, then one feature per pull request
  │                       every PR: tests first → dual review (Claude + Codex) → your yes → staging
  6  QA & Security ───── Release evidence complete, for one exact build (SHA)
  7  Release ─────────── Production go ............. (you approve) → promote → watch → tag
  │                       ════════ LIVE ════════
  8  Go-to-Market ────── Launch go ................. (you approve) → live payments (you switch)
  9  Operate & Grow ──── Weekly review → bugs, metrics, SEO → next cycle → back to 5 (or 1)
```

**Tracks change the road** (chosen at the end of Kickoff; `SKILL.md` → Tracks):

| Track | Road | Note |
|:--|:--|:--|
| Startup | K → 0 → 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 | The full company |
| Product (internal, portfolio) | K → 1 → 2 → 3 → 4 → 5 → 6 → 7 → 9 | No market validation or launch |
| Client site | K → 1 → 2 (compact) → 3 → 4 → 5 → 6 → 7 → 8 (SEO and conversion only) | Add the migration inventory if a site is replaced |
| Existing project | K (short) → audit → missing docs → join at 5 or 9 | Audit with `ecc:codebase-onboarding` |

Stage 2 is never skipped: stage 5 builds from its plan.

---

## 3. Stage by stage: who does what

**Roles.** The **main thread** (the user's chosen model) plays each department's role, talks to the user and runs the gates. **Helper agents** do self-contained work through the Agent tool, on the model tier shown (`references/model-routing.md`). ECC's specialist agents are started as `subagent_type: "ecc:<name>"`; their names are given below. **Codex** reviews through claudex-loop. **The user** is the CEO and approves.

| Stage | Goal | Lead (main thread) | Helper agents · model | Workflows and skills | Output | Gate · approver |
|:--|:--|:--|:--|:--|:--|:--|
| **K** Kickoff | Understand the project fully | Discovery lead | haiku: read files or links the user gives | `references/kickoff.md`; the type's questions in `project-types/*.md` | `00-brief.md`, `BUILD-STATE.md` | Brief approved · **user** |
| **0** Founder Office | Is it worth building? | Founder advisor | opus: market, competitors, pricing · haiku: collect sources | `ecc:market-research`, `ecc:competitive-platform-analysis`, `marketing-skills:pricing`, `ecc:product-lens`; Firecrawl or WebFetch for public competitor pages | `00-validation.md` | Go / no-go · **user** |
| **1** Product | What exactly do we build? | Head of Product | sonnet: PRD and roadmap drafts · opus: scope review | `ecc:plan-prd`; MVP cut; metrics | `01-prd.md`, `01-roadmap.md`, backlog | Spec approved · user |
| **2** Eng Leadership | How do we build it, and is the plan ready? | CTO | `architect` · opus: architecture, data model, ADRs, plan · Codex: readiness review | `ecc:architecture-decision-records`, `ecc:plan`, `claude-security:threat-model`, the type's stack; consistency check; `claudex-loop:claudex-loop` (review) | `02-architecture.md`, `adr/`, `02-plan.md` (M1 = MVP) | Architecture approved + **READY TO BUILD** · user |
| **3** Design | Make it look intentional | Head of Design | sonnet: design system, components, mockups · haiku: tokens | Impeccable (`init`, `shape`, `critique`), `ecc:design-system`, `ecc:accessibility`, `unslop-anything:unslop-anything`, `marketing-skills:site-architecture` | `03-design/` | Design approved · user |
| **4** Platform / DevOps | A factory that builds and deploys safely | Platform engineer | sonnet: scaffold, CI, environments, services · haiku: README, `.env.example`, templates | `ecc:project-init`, `ecc:github-ops`, `ecc:deployment-patterns`, `ecc:database-migrations`; Vercel, Cloudflare or the type's build service; a secret scanner; `claude-code-setup:claude-automation-recommender` | Repo, `CLAUDE.md`, `AGENTS.md`, CI, preview + staging, `04-platform.md` | Pipeline green · user |
| **5** Engineering | Ship the MVP, then features | Engineering lead | sonnet: each feature or fix cycle (`tdd-guide`) · haiku: search, lint, build fixes (`build-error-resolver`) · opus: hard bugs, risky reviews | `ecc:orch-build-mvp` (M1), `ecc:orch-add-feature`, `ecc:orch-change-feature`, `ecc:orch-fix-defect`; spec-kit for large features; Playwright and `/impeccable polish` for UI; `ecc:code-review` + Codex inspection | Merged pull requests, staging deploys | Each merge · **user (yes per PR)** |
| **6** QA & Security | Prove one exact build is safe | QA lead and security officer | opus: security review (`security-reviewer`) · sonnet: end-to-end (`e2e-runner`), browser, accessibility (`a11y-architect`), performance (`performance-optimizer`) · haiku: compile the report | `ecc:e2e-testing`, Playwright, `/impeccable audit`, `ecc:security-review`, `claude-security:claude-security`, Cloudflare `/security-audit` (Major), REA exposure audit, `ecc:accessibility`, `claude-seo:seo-audit` | `06-launch-readiness.md` bound to the SHA | Evidence complete · user |
| **7** Release | Put that exact build live | Release manager | haiku: version, changelog, notes · sonnet: staging deploy, smoke tests, canary · opus: rollback call | `ecc:canary-watch`; mobile: EAS or fastlane; desktop: signed installers | `07-releases/<version>.md`, deploy log | **Production go · user** (the first deploy and migrations: the user runs them) |
| **8** Go-to-Market | Get users and revenue | Head of Growth | sonnet: copy, pages, emails (`marketing-agent`) · opus: positioning, pricing · haiku: meta tags, schema | `marketing-skills:product-marketing`, `marketing-skills:copywriting`, `marketing-skills:cro`, `marketing-skills:pricing`, `marketing-skills:launch`, `marketing-skills:emails`, `claude-seo:seo-geo`; the analytics funnel | `08-gtm.md`, live pages | **Launch go · user** (live payments: the user switches them on) |
| **9** Operate & Grow | Run it every week | COO | haiku: pull metrics and errors · opus: analysis and next focus | Bug-triage loop, `claude-seo:seo-drift`, `egm:egm-drift-report`, `ecc:learn-eval`, `marketing-skills:ab-testing` | `09-reviews/<date>.md` | Next-cycle plan · user |

---

## 4. Roadmap by project type

Kickoff names the type (often more than one). Take the default stack unless the brief gives a reason not to; stage 2 records the choice.

### 🌐 Web (sites, SaaS, portals, e-commerce, PWAs): `project-types/web.md`

| Step | What happens |
|:--|:--|
| Shape | Content site → **Astro**; web app or SaaS → **Next.js** + TypeScript, Tailwind, shadcn/ui; Supabase or Postgres |
| Design | Impeccable direction, mobile-first at 360, 768 and 1280px; SEO site structure designed in |
| Build | Feature cycles; every UI change checked in a real browser (Playwright); analytics events per feature |
| Quality bar | Core Web Vitals (LCP < 2.5s, INP < 200ms, CLS < 0.1), WCAG 2.2 AA, SEO basics, OWASP basics |
| Deploy | Preview per pull request → staging → production on **Vercel or Cloudflare**; the same build is promoted, never rebuilt |
| Replacing a site | Migration inventory in stage 1; a 301 redirect for every old URL; the new sitemap submitted in stage 7 |
| Grow | SEO and AI-search (GEO) baseline, weekly search visibility, conversion funnel |

### ⚙️ System (APIs, backends, workers, pipelines, bots, CLIs): `project-types/system.md`

| Step | What happens |
|:--|:--|
| Shape | API → **TypeScript (Hono, Fastify or NestJS) or Python FastAPI + PostgreSQL**; workers → a queue; pipelines → Python + SQL + a scheduler; bots → serverless functions |
| Design (compact) | API style guide: naming, errors, pagination, versioning; the OpenAPI contract first (`ecc:contract-first`) |
| Build | Contract tests; a timeout on every external call; safe retries and reconciliation |
| Quality bar | Contract coverage, p95 latency at 2× peak, least privilege, migrations, backups and a tested restore, logs, metrics, traces, SLOs |
| Deploy | Containers or serverless; infrastructure as code where chosen; staging → production with the same image digest; health checks; on-call paging |
| Grow | SLO error budgets, DORA metrics, incidents, cost per request |

### 📱 App (iOS, Android, cross-platform, desktop): `project-types/app.md`

| Step | What happens |
|:--|:--|
| Shape | Most apps → **Expo (React Native) + TypeScript**; Apple-only → SwiftUI; Android-only → Kotlin + Compose; desktop → **Tauri**; simple content → a PWA (the web path) |
| Design | Apple HIG and Material 3, Dynamic Type, screen readers, 44pt targets, dark mode |
| Build | Expo development builds; Detox or Maestro end-to-end tests; simulators and emulators |
| Store rules | `references/app-stores.md`: accounts, SDK and target API floors, in-app purchase rules (digital goods only), account deletion, privacy labels; start Google's 12-tester, 14-day closed test early |
| Quality bar | Cold start, 60fps, size, crash-free sessions ≥ 99.5% in beta, offline and poor network |
| Deploy | Build and sign **once** → QA on those exact binaries (TestFlight, Play internal) → the user submits → phased rollout. Stores can't roll back, so there's a halt plan instead. Desktop: signed installers per OS and a signed update channel |
| Grow | Crash-free rate, store ratings and reviews, ASO (`marketing-skills:aso`) |

**Several types at once** (for example an app with its API and a marketing site): one plan and one milestone order, with each part following its own playbook. The API ships before the app needs it, and stays backward-compatible with older app versions.

---

## 5. Task router: one task, one workflow

| The task | Workflow | Agent · model | Done when |
|:--|:--|:--|:--|
| A new idea | Kickoff | Main thread | Brief approved |
| A new feature (small) | `ecc:orch-add-feature`, tests first | `tdd-guide` · sonnet | Acceptance criteria shown, CI green, dual review done, the user said yes to the merge |
| A large feature (days of work, unclear) | spec-kit: `/speckit-specify` → … → `/speckit-converge` | sonnet; opus if disputed | Same, plus converged |
| Change existing behaviour | `ecc:orch-change-feature` | sonnet | Same as a feature |
| A bug | Bug-triage loop: `superpowers:systematic-debugging` → a failing test → `ecc:orch-fix-defect` | sonnet; opus after one failed attempt | The regression test passes; no new events after the release |
| A production error | `sentry:sentry-debug-issue` → the bug loop; S1 → incident runbook + a **Hotfix** release | opus for S1 | Resolved in the release, no recurrence for 7 days |
| A broken build | `ecc:build-fix` | `build-error-resolver` · haiku | CI green |
| A refactor | `ecc:orch-refine-code` | `refactor-cleaner` · sonnet | Behaviour unchanged, tests green |
| A UI change | Feature cycle + a Playwright check + `/impeccable polish` | sonnet | Screenshots at desktop and mobile widths |
| Auth, payments, personal data, migrations | The normal cycle, never below sonnet; labelled risky; full dual review | `security-reviewer`, `database-reviewer` · opus | Both reviews done; never single review without the user's logged override |
| A code review | Dual review (`references/cross-review.md` §2) | `code-reviewer` (fresh context) + Codex | Findings fixed, or rejected with a reason |
| A release | Stage 7 for its class (Major, Minor, Patch, Hotfix), after stage 6 | Main thread + sonnet | Tagged, deploy log written, watch window clean |
| Launch | Stage 8 | `marketing-agent` · sonnet; opus for pricing | Launch go |
| Weekly review | Stage 9 | haiku collects; opus analyses | Next-cycle plan approved |
| An SEO or AI-search drop | `claude-seo:seo-drift`, then an SEO bug in the queue | sonnet | Fixed in a release, baseline restored |
| Docs don't match the code | `egm:egm-drift-report`, then update the doc or the code | sonnet | Each difference decided |
| A changed requirement | Update the authoritative document (brief, PRD, architecture or plan) → stage 7's invalidation policy → re-review if the plan changed | Main thread | The user approved the change |
| Research | WebSearch and WebFetch; Firecrawl for whole sites; `ecc:exa-search` for discovery | haiku collects; opus judges | Sources cited; facts separated from assumptions |
| "Which tool for this?" | `references/toolkit.md` → When tools overlap | — | One tool leads |

---

## 6. Who decides what

| Who | Does | Never |
|:--|:--|:--|
| **Main thread** | Talks to the user, plays the department role, runs gates and CEO briefings, checks helper results | Skips a gate, or treats silence as a yes |
| **Helper agents** (haiku, sonnet, opus) | Self-contained work from a tight brief: search, drafts, code, tests, reviews | Talks to the user, merges, deploys, or touches production |
| **Codex** (claudex-loop) | Readiness review of the plan; inspection of every pull request | Gets called "independent" when it's a same-provider fallback |
| **Scheduled automation** | Watches, reports, pages; the auto-fix loop opens **draft** pull requests | Merges, deploys, rolls back or changes production (rule 15) |
| **User (CEO)** | Approves every gate; says yes per merge and per production promotion (level B); does every level C action: the first production deploy, production migrations, live keys and payments, DNS, publishing and store submissions, accounts and sign-ins | — |

The full matrix is `references/authorization.md`. It wins over everything else.

---

## 7. Deployment path

| Environment | Gets | Who |
|:--|:--|:--|
| Preview | Every pull request, automatically | The agent (A) |
| Staging | Every merge to `main` | After the user's yes to the merge (B) |
| Production, first time | The exact candidate from stage 7 | **The user** runs it (C) |
| Production, later releases | The same candidate artifact, promoted, never rebuilt | After the user's yes for that named build (B) |
| Rollback | The previous good deployment, if pre-authorized in that production go | The agent, during the live watch only |
| App stores | The same signed binaries that passed QA | **The user** submits (C) |

---

## 8. The rules that never bend

1. Ask before assuming; critical Kickoff answers come from the user.
2. No documents before the brief; no code before the plan and design are approved.
3. One branch and one pull request per change; CI green; dual review; the user's yes for each merge.
4. Evidence over claims: run the checks fresh before saying "done".
5. Test mode first; secrets only in environment variables or the secret store.
6. Production changes always go through a person; automation never changes production.
7. `BUILD-STATE.md` is the single source of truth: update it at every gate.

The full list is `SKILL.md` → Operating rules.

---

## 9. Project `CLAUDE.md` and `AGENTS.md` template (stage 4, step 2)

Stage 4 writes this into the project, filled in, as both `CLAUDE.md` (Claude Code) and `AGENTS.md` (Codex, Cursor, Gemini CLI and other agents), so every future session starts the right way:

```markdown
# <Project name>

Built and run with pro-build. **Before any work, read `BUILD-STATE.md`**, then continue with `/pro-build`
(other agents: "use the pro-build skill"). Route every task with pro-build's workflow map.

## Stack
<type(s)> · <framework and version> · <database> · <hosting> · <payment provider, mode>

## Commands
- Run: <command>      - Test: <command>      - Lint: <command>      - Build: <command>

## How we work
- One task = one branch (`feat/…` or `fix/…`) = one pull request. Tests first.
- Every pull request: CI green, dual review (Claude + Codex), and the CEO's explicit yes before merging.
- Merges deploy to staging only. Production is a stage 7 release.
- Bugs: find the root cause, reproduce with a failing test, then fix.
- Never: commit secrets, change production, run production migrations, switch on live payments, or publish anything.

## Where things are
- Project state: `BUILD-STATE.md` · Documents: `docs/README.md` (index) and `docs/company/`
- Plan and milestones: `docs/company/02-plan.md` · Architecture: `docs/company/02-architecture.md`
- Runbook (deploy, rollback, incidents): `docs/company/04-platform.md`

## Conventions
<folder structure, naming, error handling, what not to touch>
```
