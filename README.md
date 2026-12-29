# Personal website

The site uses static HTML, CSS and JavaScript. No build is required for serving committed files.
Run `python -m http.server 8000 --bind 127.0.0.1` and open http://127.0.0.1:8000/.
Use Work Log and Skills in the navigation. Review the narrow menu and both themes.

Keep Work Log cards in display order. Use generic capabilities, confirmed periods
and non-sensitive outcomes. Review tags, icons, comments and attributes as well as
visible copy. Leave out identifying combinations of details and private links.
Each Work Log card links to a separate static case study (work/generic-slug/). The previous case-study.html?work=generic-slug URL redirects to its corresponding static route. Case study content, Results / Impact and search descriptions live in case-data.json; retain matching titles/order/slugs and label simplified logical architectures when exact implementation is unverified. Diagrams use local SVG with a mobile-friendly equivalent and text fallback when JavaScript is disabled. Never include private client or repository identifiers or config. Confirmed personal project names are public-safe; client work is anonymized. The separate professional/personal grids show six cards per page. Dates are displayed only for professional work. After replacing the list, call
`showWorkPage()` to return to the first page.

## Work Log timelines

On every website update, a private maintainer or scheduled reviewer checks
repository metadata and meaningful activity. Publish only anonymised periods.
Keep repository mappings, credentials, source details and project or client
names out of public files, commits and pull requests. Never query private
repositories from the browser.

1. Verify a start for each card. Use the GitHub repository creation month
   as a proxy when available. Otherwise use the earliest verified commit or
   source and record the fallback privately. Preserve professional dates and
   year-only precision. Hold undated additions for verification. Never guess.
2. Owner-confirmed end dates take precedence. Otherwise use `Dec 2026–Present`
   style for confirmed ongoing work. Check substantive changes such as features,
   fixes and tests. Ignore routine bot updates and timestamp-only changes.
3. After three calendar months without meaningful activity, replace `Present`
   with the last meaningful activity month. For example, activity on 15 Jan
   becomes inactive on 15 Apr, with Jan as the end month. This indicates
   inactivity only. Never infer successful completion. Restore `Present` when
   substantive work resumes unless an owner-confirmed end still applies.
4. If evidence is unavailable, leave verified dates intact and flag the gap
   privately. Review all changed periods before updating test expectations.

## Checks

With Python Playwright and Chromium installed, run `python tests/site.py`.
Set CHROMIUM to use a local browser executable and AXE_JS to a local axe-core
script for the optional accessibility scan. External assets are blocked during tests.
Update expected content and page counts when adding projects.

GitHub Pages serves the site. Treat changes to main as a deployment.

## Compact skills and credentials

Keep a maximum of three representative entries visible per skill or credential group by default. Use native accessible disclosures for the full lists; never silently delete skills, credentials, or issuance dates. Update group counts in the static test when entries change. Technology logos are local, sourced from verified public brand assets, and used only for confirmed components with nearby text labels. See ICON_CREDITS.md.

## Content contract

CONTENT.md is the full public content inventory for the portfolio: profile, focus, experience, every Work Log case study, skills, credentials, education, and public contact. Keep the site's rendered data and Markdown synchronized when changing content or timelines. Run python scripts/content_inventory.py --write only after an intentional verified change; python scripts/content_inventory.py fails if the inventory drifts. Before redesigns, preserve all existing entries and dates, and review changes against the complete inventory. Client association and private references stay outside the public repository.

## Static SEO and case studies

Run `python scripts/generate_case_studies.py` after intentional case-data.json
changes. Generated HTML is committed, so no online build is required. The
generator adds unique document titles, descriptions, Open Graph metadata and
canonical links; sitemap.xml lists all 20 case-study routes and the homepage.
robots.txt advertises the sitemap. The compatibility page is noindex/follow
to avoid indexing old query-string copies. Shared CSS and the existing diagram
renderer live in case-study.css and case-study.js. Text and architecture stages
are in the static HTML; scripts only enhance the diagram and theme.

Run `python scripts/generate_case_studies.py --check`,
`python scripts/content_inventory.py`, `python tests/case_data.py`,
`node tests/case_render.js` and `python tests/site.py` before proposing changes.
Use verified outcomes rather than numeric claims: the case-study Results / Impact
section distinguishes a demonstrated prototype capability from a qualitative
professional outcome. Never invent impact metrics or publish private evidence.

## Deployment verification

After each approved merge, wait for GitHub Pages deployment success, then refresh the public HTTPS site and verify the exact changed visible content, navigation and case-study routes. Do not report a merge as live before this check. Test phone widths of 320px and 390px and desktop 1440px when a real browser is available; report any missing visual verification.

## Optional analytics

GA4 Standard uses the portfolio-owned measurement ID. No external analytics script is requested until a visitor opts in; decline and revocation disable tracking, and Global Privacy Control is respected. No ads or enhanced measurement. Canonical paths and sanitized referrers are sent; query strings are not sent. Keep analytics and privacy notices synchronized. Verify that consent acceptance sends a page view and that an opt-out causes zero Analytics requests. Do not activate any paid services or public analytics dashboard.

## Private-project activity

activity.json contains only a rolling 90-day UTC series of aggregate counts across selected personal projects, including agent-assisted default-branch commits. Never publish repository names, commit SHAs, messages, project mappings, access tokens, or private evidence. The website reads only this public aggregate file. A private daily refresh must pin each default branch HEAD, fully paginate the bounded commit collection, deduplicate commit IDs, and validate all counts/date boundaries. Keep the last successful snapshot on error and display its timestamp; never pretend missing days are zero. This is project activity, not hours worked or a metric of personal productivity.

When changing shared JS or CSS, increment the matching version query in the homepage/generator/shared script, regenerate case pages, and verify the refreshed production browser. This avoids stale GitHub Pages assets after deployment. The activity card intentionally omits visible weekly totals, timestamp and long caption; retain the as-of field in data and show a stale-data note only when needed.

## Architecture Lab

This educational section is separate from actual Work Log projects. Edit `lab-data.json` (one scenario per record), then run:

```sh
python scripts/generate_architecture_lab.py
python scripts/generate_case_studies.py
python scripts/content_inventory.py --write
python scripts/generate_architecture_lab.py --check
python scripts/generate_case_studies.py --check
python scripts/content_inventory.py
python tests/lab.py
node tests/lab.js
python tests/lab_browser.py  # local Chromium + Playwright required; blocks external traffic
```

Commit the generated static article routes, index, sitemap and LAB_CONTENT.md alongside changes to the source. Model resource factors, volumes and throughput are illustrative editable assumptions rather than measured capacity. Validate actual workloads and metrics before any deployment. No client or private repository data is used. The compute calculator makes no network calls.

## Estimated human-equivalent engineering effort

The optional `effort` object is bound to the same public aggregate snapshot and its final 30 UTC calendar dates. Never carry estimates forward to a different snapshot. Legacy snapshots omit the object and hide the tile. The object contains only model `first-parent-v1` and five nonnegative integer counters (`small`, `medium`, `large`, `very_large`, `excluded`). No private identifiers or source data are published. Sum of counters cannot exceed the displayed commit count.

Private refresh method: pin each authorized private repository’s default HEAD, validate complete 90-day commit history as before, reconstruct the first-parent chain from the pinned head through the 30-day boundary, count each reachable SHA once across projects, and retrieve paginated exact commit changes relative to first parent (including root commits), not PR file lists which may be cumulative. Check the actual pinned head equals the chain start; stop on missing parents within the period, incomplete pages or invalid data. Do not count commits from merged side branches again. Count distinct changed files using positive line changes; exclude renamed files, and filter for source/config/test extensions: gd, gdshader, tscn, rs, py, ts, tsx, js, jsx, mjs, cjs, html, css, scss, sql, sh, cmd, ps1, toml, yml, yaml, go, java, kt, cs, cpp, c, h, hpp. Ignore any path component docs, doc, sessions, session, ai-memory, backlog, prototypes, prototype, design, changes, archive, evidence, artifacts, artifact, logs, log, node_modules, dist, build, target, vendor, .sqlx, .github, .claude, generated, coverage, reports, report; ignore lockfiles and .min. paths. Match case-insensitively. No eligible changes = excluded. Otherwise classify each change by its eligible file count and total added/deleted lines: small ≤3 AND ≤100; medium ≤10 AND ≤500; large ≤40 AND ≤2,000; otherwise very large. Each source/test change is counted once; repeated edits in different first-parent changes are distinct work, not side-branch double counting. Recompute counters in a fresh snapshot only after complete verification; if incomplete, retain the last good snapshot or omit the effort object, never estimate missing scope as zero.

Most likely hours = 2·small + 8·medium + 16·large + 32·very_large; optimistic/pessimistic scenarios are 0.5× and 2× likely. Headline PERT estimate uses (optimistic + 4 × most likely + pessimistic) / 6, a [PMI three-point estimating convention](https://www.pmi.org/learning/library/schedule-101-basic-best-practices-6701/), not a benchmark rate or statistically calibrated mean. Round displayed estimates to nearest 10 hours (under 10, display whole hours). These are transparent planning assumptions, not empirical coefficients. First-parent batches vary in complexity, source lines are only a sizing proxy, and generated or reused code may still affect size. No claim of actual effort, AI-only work or hours saved. Documentation/design-only work is excluded, not valued at zero. The estimate has no statistically calibrated confidence interval. Method references: [NASA SWE-015](https://swehb.nasa.gov/spaces/SWEHBVD/pages/102695400/SWE-015%2B-%2BCost%2BEstimation), [METR human task durations](https://metr.org/time-horizons/), [Microsoft SPACE](https://www.microsoft.com/en-us/research/publication/the-space-of-developer-productivity-theres-more-to-it-than-you-think/).
