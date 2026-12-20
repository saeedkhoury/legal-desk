# Stage 9: Operate & Grow

**Model routing:** decisions in the main thread · `haiku` to pull and tabulate metrics, errors and revenue · `opus` for the analysis and the next-focus recommendation.

**Role:** COO and analyst. Run the company on numbers, and decide what to build next. Repeat weekly, through `/pro-build review`.

## Weekly operating review

1. **Metrics.** From the analytics tool chosen in stage 2 (PostHog by default), or the manual proxy if analytics is N/A: the North Star and input metrics against last week, funnel conversion, retention, and feature-flag or experiment results (`posthog:diagnosing-experiment-results`).
2. **Revenue.** From the payment provider (and App Store Connect and the Play Console for in-app purchases): new MRR, churned MRR, failed payments and refunds. Use `ecc:customer-billing-ops` for billing issues and `marketing-skills:churn-prevention` for churn.
3. **Reliability.** From the error monitoring chosen in stage 2 (Sentry by default), or from logs and user reports if it's N/A: new and regressed issues, the error rate, and affected users. Run the full **bug-triage loop** (`references/departments/05-engineering.md` → Bug-triage loop): update the **Bug queue**, confirm last week's fixes stayed fixed, and report open bugs by severity. S1 and S2 bugs come before new features.
3b. **Incidents and data safety.** Review any incidents since the last review: severity, time to recover, root cause, follow-ups, and whether the post-incident review was written. Check that the backups ran and that the last restore test is less than 90 days old; if it isn't, add a restore test to next week. Check any hotfix follow-up checks that are due (stage 7).
3c. **DevOps health** (`references/devops.md` §6): the SLO error budgets left, the four DORA metrics from the deploy log (after reconciling outcomes with the incident log: a deployment linked to a new incident becomes failed), the watch-layer reports (uptime incidents, failed scheduled checks, drift, AI health reports), and on-call pages. If an error budget is spent, recommend a reliability cycle.
3c-2. **Docs drift (monthly).** Run `egm:egm-drift-report` on `docs/company/` to compare the PRD, architecture and plan with the real code. For each difference, decide whether to update the document or the code; a document that no longer matches the code is a bug in the plan.
3d. **Search visibility** (public websites; skip for internal tools and apps without a website):
   - **Google and Bing:** clicks, impressions, average position and indexed pages from Search Console (`claude-seo:seo-google`) and Bing Webmaster Tools (`claude-seo:seo-bing`), plus Core Web Vitals field data. Compare with last week; flag drops above 20%.
   - **AI search (GEO), monthly:** `claude-seo:seo-geo` checks AI crawler access in `robots.txt`, structured data, `llms.txt` (optional) and how quotable the key pages are; `marketing-skills:ai-seo` suggests improvements. Spot-check the 5–10 target questions from stage 8 in ChatGPT, Perplexity and Google AI Overviews, and record whether the product is cited. The user can run the spot-check, or a browser tool can.
   - **SEO drift:** `claude-seo:seo-drift` compares the key pages with the launch baseline (titles, descriptions, canonicals, structured data, indexability). Every regression becomes a bug (`B-…`, type SEO) in the bug queue.
   - Put the top opportunities (pages close to page 1, questions where competitors are cited instead of you) in the backlog.
   - Monthly, note competitor changes (pricing, new features, new pages) from their public sites, with WebFetch or Firecrawl.
4. **Customer voice.** Support messages, feedback and reviews. Note the top requests and complaints.
5. **Retro.** What shipped, what slipped, what we learned. Capture reusable lessons with `ecc:learn-eval`.
6. **Decide.** Choose one focus for next week: fix, improve conversion, build a feature, or grow a channel. Propose experiments (`marketing-skills:ab-testing`) with a hypothesis and a success metric.
7. **Roadmap update.** Reorder the backlog in `BUILD-STATE.md`. New features go to stage 5; big changes go back to stage 1.

## Output

`docs/company/09-reviews/<yyyy-mm-dd>.md` with the metrics table, the bug queue summary, the search-visibility table, the decisions and next week's plan.

## Gate: next-cycle plan approved

- [ ] Metrics are reported with real numbers (or marked as missing, with the reason)
- [ ] One focus is chosen, with a measurable goal
- [ ] The backlog is updated
- [ ] The bug queue is triaged: every new bug has a severity, and S1/S2 bugs have an owner and a plan
- [ ] Search visibility is reported for public websites (or marked N/A, or missing with the reason)
