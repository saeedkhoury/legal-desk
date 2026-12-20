# Toolkit

Every tool pro-build uses, sorted by the job it does. If a tool is missing, give the user its install line and continue with its fallback (operating rule 7). Installing anything new is the user's choice; ask first.

## Required

| Tool | Used in | Install (inside Claude Code) |
|:--|:--|:--|
| ECC: Everything Claude Code | Every stage | `/plugin install ecc@pro-build` (from the pro-build marketplace), or `/plugin marketplace add affaan-m/ECC` then `/plugin install ecc@ecc`. Install only one of the two |
| Git and the GitHub CLI (`gh`) | 4–9 | `brew install git gh`, then `gh auth login` (the user signs in) |

## Company services (official Claude plugin directory)

These plugins connect to hosted services; each needs the user to sign in once (run `/mcp` in Claude Code). Install with `/plugin install <name>@claude-plugins-official`.

| Plugin | Stages | What it does | If not used |
|:--|:--|:--|:--|
| `stripe` | 4, 8, 9 | Payments, subscriptions, billing, **only where Stripe supports the business's country** | The provider chosen with `references/payments.md` (Paddle, Polar, a local provider, PayPal), through its official docs and SDK, in test mode |
| `supabase` | 2, 4 | Postgres, auth, storage, row-level security | Postgres with `ecc:postgres-patterns` |
| `vercel` | 4, 7 | Deploys, previews, environments, Next.js | Cloudflare |
| `cloudflare` | 4, 7 | Alternative hosting: Workers, Pages, R2, D1 | Vercel |
| `sentry` | 4, 5, 7, 9 | Error monitoring, releases, alerts | An alternative recorded in stage 2 |
| `posthog` | 1, 4, 8, 9 | Product analytics, funnels, feature flags, experiments | An alternative recorded in stage 2 |
| `figma` | 3 | Design files and handoff (optional) | HTML mockups |

## Recommended, by job

"Marketplace `<repo>`" means run `/plugin marketplace add <repo>` first.

### Plan and review

| Tool | Stages | Job | Install |
|:--|:--|:--|:--|
| claudex-loop | 2, 5 | Codex readiness review of the plan; Codex inspection of every pull request | Marketplace `chaseai-yt/claudex-loop`, then `/plugin install claudex-loop@claudex-loop` (needs the Codex CLI) |
| Elephant-Goldfish (`egm`) | 2, 9 | Fresh-context design review; docs-vs-code drift report | Marketplace `google/elephant-goldfish-model`, then `/plugin install egm@egm` |
| spec-kit | 4, 5 | Spec-driven mode for large features | Not a plugin: `uv tool install specify-cli` in the terminal; pro-build runs `specify init` in stage 4 |
| Superpowers | 5, 9 | Engineering discipline: root-cause debugging before any fix, and fresh verification before saying "done" | `/plugin install superpowers@claude-plugins-official` |

### Design and UI

| Tool | Stages | Job | Install |
|:--|:--|:--|:--|
| Impeccable | 3, 5, 6 | **Leads design:** shape the direction, then critique, audit and polish screens (`/impeccable shape`, `critique`, `audit`, `polish`) | `npx skills add pbakaus/impeccable` in the terminal (or its own installer, `npx impeccable skills install`) |
| unslop-anything | 3, 6 | Finds and fixes UI that looks AI-generated, on web and mobile | Marketplace `erkamyaman/unslop-anything`, then `/plugin install unslop-anything@unslop-anything` |
| taste-skill | 3 | Second opinion on art direction (the fallback when Impeccable is missing) | Marketplace `Leonxlnx/taste-skill`, then `/plugin install taste-skill@taste-skill` |

### Test in a real browser

| Tool | Stages | Job | Install |
|:--|:--|:--|:--|
| Playwright (official plugin, Microsoft's Playwright MCP) | 5, 6 | Lets the agent drive a real browser to check a change before the pull request, and in stage 6 check 3. The **committed** end-to-end tests are still written with `ecc:e2e-testing` and run in CI | `/plugin install playwright@claude-plugins-official` |

### Security

| Tool | Stages | Job | Install |
|:--|:--|:--|:--|
| claude-security | 2, 6 | Threat model; deep scans of release changes with agents that challenge each finding; attack-surface analysis | `/plugin install claude-security@claude-plugins-official` |
| Cloudflare security-audit | 6 | **Full-codebase audit for Major releases:** six phases, findings verified by independent agents, and a `findings.json` checked against its schema and attached to the release report | `npx skills add https://github.com/cloudflare/security-audit-skill --skill security-audit -a claude-code` in the terminal (needs Node 22.20+); run it with `/security-audit` |
| Semgrep | 4, 6 | Security scanning while coding | `/plugin install semgrep@claude-plugins-official` (free login) |
| Secret scanner: gitleaks or trufflehog | 4, 6 | Secrets in the repository and build output | `brew install gitleaks` or `brew install trufflehog` |
| REA: reverse engineer anything | 0, 6, 7, Existing | Competitor teardown, release exposure audit, release diff, lost source (`references/reverse-engineering.md`) | Marketplace `morluto/rea`, then `/plugin install rea@rea` (needs Node 22.23.4+) |

### Web research and crawling

The built-in **WebSearch and WebFetch** are the default: free, and enough for reading a few pages. Add one crawler only when a project needs whole sites:

| Option | Best at | Verdict |
|:--|:--|:--|
| **Firecrawl** (recommended) | Crawling and scraping whole sites into clean Markdown or structured data. Official Claude plugin; free starting credits; open source and self-hostable | **Use it** for the client-site **migration inventory** (every old URL, its content and where it redirects), stage 0 competitor pricing and feature pages, and stage 9 competitor checks. Install: `/plugin install firecrawl@claude-plugins-official`, then `/firecrawl:setup` (the user adds the API key: level C) |
| Exa (`ecc:exa-search`) | Finding pages by meaning (discovery), not reading whole sites | Already in ECC; use it for research discovery |
| Tavily | Short search answers for agents | Not needed: WebSearch covers it |
| Jina Reader | One URL to Markdown, cheaply | Not needed: WebFetch covers it |

Rules for any crawler: public pages only, respect `robots.txt` and the site's terms, never log in or bypass paywalls, and cite sources.

### SEO and growth

| Tool | Stages | Job | Install |
|:--|:--|:--|:--|
| claude-seo | 3, 4, 6, 8, 9 | SEO audits, technical SEO, schema, local, clusters, AI search (GEO), drift checks, Google and Bing data | Marketplace `AgriciDaniel/claude-seo`, then `/plugin install claude-seo@agricidaniel-claude-seo` |
| marketingskills | 0, 8, 9 | 53 growth skills: positioning, pricing, copy, launch, CRO, AI SEO | Marketplace `coreyhaines31/marketingskills`, then `/plugin install marketing-skills@marketingskills` |

### Operations

| Tool | Stages | Job | Install |
|:--|:--|:--|:--|
| Terraform (or Pulumi) | 2, 4, 7 | Infrastructure as code (`references/devops.md` §3) | `/plugin install terraform@claude-plugins-official` |
| PagerDuty or incident.io | 4, 9 | Paging and on-call | `/plugin install pagerduty@claude-plugins-official` or `incident-io@claude-plugins-official`; accounts are level C |
| Datadog or Grafana (optional) | 4, 9 | Observability | `/plugin install datadog@claude-plugins-official` or `grafana-cloud-mcp@claude-plugins-official` |
| Uptime monitor (Better Stack, UptimeRobot, Checkly) | 4, 9 | Uptime checks | A web account (level C); no plugin needed |
| Mobile release: EAS (Expo) or fastlane | 7 | Store builds and submissions | `npm i -g eas-cli` or `brew install fastlane`; store accounts are level C |

### Workspace and cost

| Tool | Stages | Job | Install |
|:--|:--|:--|:--|
| claude-code-setup | 4 | Recommends hooks, skills, MCP servers and subagents for the project | `/plugin install claude-code-setup@claude-plugins-official` |
| TokenEconomizer | All | Background cost control: repository facts, unused-tool proposals, stuck-turn guard | Marketplace `microsoft/TokenEconomizer`, then `/plugin install tokeneconomizer@tokeneconomizer`, then `/tokeneconomizer:config set toolprune=propose` |
| Orca (optional desktop app) | 5 | Run several agents, such as Claude Code and Codex, in parallel git worktrees. Each worktree still ends in one pull request with the dual review and your yes | Download from orca.dev (the user installs it) |

## When tools overlap

pro-build's own stages always win, and one tool leads each job. The others are second opinions or fallbacks, never a second process.

| Job | Leads | Also used | Not for this job |
|:--|:--|:--|:--|
| Discovery and requirements | pro-build Kickoff and stage 1 | — | `superpowers:brainstorming` (Kickoff replaces it) |
| Implementation plan | Stage 2 `02-plan.md` (spec-kit for large features) | — | `superpowers:writing-plans`, Task Master |
| Building features | `ecc:orch-add-feature` with `ecc:tdd-workflow` | `superpowers:test-driven-development`, as the same rule | A second plan or task list |
| Debugging a bug | `superpowers:systematic-debugging` (root cause first) | `sentry:sentry-debug-issue` for the evidence | Guess-and-patch fixes |
| "Is it done?" | `superpowers:verification-before-completion` | `ecc:verification-loop` | Claims without fresh output |
| Code review | Dual review: `ecc:code-review` plus Codex (`references/cross-review.md`) | — | `superpowers:requesting-code-review` as a replacement |
| Design direction and audit | Impeccable | `taste-skill` (second opinion), `unslop-anything` (AI-look audit) | `ecc:frontend-design-direction` as well, unless Impeccable is missing |
| Browser checks | Playwright plugin (agent) and `ecc:e2e-testing` (committed tests) | `ecc:browser-qa` | — |
| Security | `claude-security` (changes, threat model) | Cloudflare security-audit (whole codebase, Major releases), Semgrep, `ecc:security-review` | — |
| Web research | WebSearch and WebFetch | Firecrawl (whole sites), `ecc:exa-search` (discovery) | Several crawlers at once |
| Agents | ECC's agents | — | Extra agent packs (see below) |
| Memory | `BUILD-STATE.md` and `docs/company/` | `ecc:save-session` | claude-mem |

## Fallbacks

| Missing | Do instead |
|:--|:--|
| claudex-loop or Codex | `egm:egm-review` (fresh-context reviewers), or `ecc:council` or `ecc:santa-loop`, labelled as a same-provider review |
| Superpowers | `ecc:verification-loop` for verification; for debugging, reproduce the bug with a failing test and find the root cause before changing code |
| Impeccable | `taste-skill:design-taste-frontend` with `ecc:frontend-design-direction` |
| Impeccable and taste-skill | `ecc:frontend-design-direction` alone, plus a strict "no generic AI look" self-check |
| unslop-anything | Impeccable's audit, or `taste-skill` and `ecc:accessibility` |
| Playwright plugin | `ecc:browser-qa` and `ecc:e2e-testing` |
| claude-security | `ecc:security-review` and `ecc:security-scan` |
| Cloudflare security-audit | `claude-security:claude-security` on the whole codebase, plus `ecc:security-review` |
| Firecrawl | WebFetch page by page; for a migration, the old site's sitemap and server logs |
| marketingskills | `ecc:seo`, `ecc:brand-voice`, `ecc:content-engine` and `ecc:market-research` |
| claude-seo | `ecc:seo` and the marketingskills SEO skills |
| REA | Manual build-output checks (`*.map`, secret patterns) plus `ecc:security-scan`; public information only for competitors |
| spec-kit | Native mode: the stage 2 consistency check and the stage 5 convergence check |
| Fable off or unavailable | `opus` (see `references/model-routing.md`) |
| Vercel | Cloudflare (`cloudflare:wrangler`), or document a manual deploy |
| Supabase | Postgres via `ecc:postgres-patterns` and `ecc:database-migrations` |
| PostHog or Sentry not wanted | Record an alternative (for example Plausible, GlitchTip, Better Stack) or N/A with a reason in stage 2's service applicability table; the stage 4 gate then checks that instead |
| PostHog or Sentry wanted but not signed in yet | Add the SDKs with environment-variable placeholders; mark the check "blocked: sign-in needed" until the user signs in |

## Considered and not used

| Tool | Why not |
|:--|:--|
| claude-mem | It injects notes from earlier sessions into new ones. pro-build's memory is `BUILD-STATE.md` and `docs/company/` (in git, shared by every agent, reviewed at gates), plus ECC's session save and resume. Old injected notes can contradict the current state, and the extra note-taking agent adds cost. If a user installs it anyway, `BUILD-STATE.md` always wins |
| Claude Task Master | It keeps its own task list (`.taskmaster/`) generated from a PRD. pro-build already has one: the stage 2 plan, the `BUILD-STATE.md` backlog and spec-kit tasks. Two task lists drift apart, and then nobody knows which one is true |
| Extra agent packs (for example wshobson/agents) | ECC already ships 72 agents for the same languages and jobs. Duplicate agents make routing ambiguous and fill the context. Exception: if the stack is one ECC doesn't cover, install that **one** language plugin, not the whole pack |
| The community playwright-skill | The official Playwright plugin plus `ecc:e2e-testing` cover the same ground. Keep one browser driver |
| A second orchestration plugin | pro-build already orchestrates the stages, ECC agents and claudex-loop. Orca is listed above as an optional desktop app for parallel worktrees, not as a plugin |

## Telemetry notes

Some vendor plugins send anonymous usage data by default; none send prompts or file contents:

- **Vercel:** daily ping plus Vercel skill names. Turn off with `VERCEL_PLUGIN_TELEMETRY=off`.
- **Semgrep:** hook timings and scanned file types. Turn off with `DO_NOT_TRACK=1`.
- **PostHog:** session analytics are off unless `POSTHOG_LLMA_CC_ENABLED=true` is set.
- **Stripe:** reports Stripe skill names through the Stripe CLI, if it is installed.

**Firecrawl** is different: the pages you crawl are fetched through Firecrawl's servers (unless you self-host it), so never crawl private or client-confidential URLs through it.
