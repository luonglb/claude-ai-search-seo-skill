---
name: ai-search-seo-en
description: Get a website ranking on Google and cited by ChatGPT, Perplexity and Gemini. Measure, fix and verify on the live site: technical SEO, on-page, internal links, JSON-LD, speed, Search Console, Merchant Center (Shopping, Misrepresentation suspensions) and GEO/AEO, with before and after numbers. Use when the user says "SEO audit", "audit SEO", "check SEO", "optimize SEO", "optimize GEO", "SEO GEO", "site not on Google", "site not indexed by Google", "Google not indexing", "AI does not cite the page", "ChatGPT or Perplexity can't find the site", "add JSON-LD", "schema markup", "structured data", "llms.txt", "hreflang", "canonical", "sitemap", "block AI bots", "AI crawler", "Search Console", "Bing Webmaster", "generative engine optimization", "AI search visibility", "full site audit", "internal links", "internal link", "E-E-A-T", "AEO", "SXO", "AI Overview", "featured snippet", "why no orders from Google", "Merchant Center suspended", "Misrepresentation", "products disapproved". Do not use when the question is only about slow pages, Core Web Vitals or Lighthouse scores with no search goal, adding or checking tracking, writing content or keyword research, running ads, or auditing someone else's site you have no right to operate (including auditing a competitor's site).
---

# /ai-search-seo-en

Script messages are printed in Vietnamese; report to the user in their language.

Input: the live domain and its repo. Output: a before/after numbers report, a single issue table + the 10 most worthwhile actions, fix commits (when asked to fix), and a list of things the user must click themselves.

Follow a consultant's order: understand the business → can Google read the important pages → trust → only then prioritize. Cover 5 clusters: SEO (technical, on-page, links), AEO (getting answered), GEO/AIO (getting cited by AI), SXO (found, but do they buy). Detailed criteria are in `checklist.md`.

## When to use
- The site is live but it is unclear what Google or AI assistants see.
- Before or after a page-structure change, adding a language, or a domain change.
- You want to decide whether to block or allow AI bots based on evidence.

## Do not use when
- Only speed is needed, no search goal: use a page-speed skill if the machine has one, or Lighthouse directly.
- The job is writing content, keyword research, or buying links.

## Read first
1. The repo's `AGENTS.md` or `CLAUDE.md`, the deploy method, the progress file.
2. `reference.md` next to this file: known traps, bot list, report template. Read before step 1.
3. `checklist.md`: criteria A–I (technical, internal links, on-page, speed, JSON-LD, E-E-A-T, AEO/GEO, SXO, shop/Merchant Center). Read at step 3.
4. `data-sources.md`: free real data sources (Search Console, GA4, Gemini, Bing, CrUX, Merchant Center) and the 8 bundled scripts. Read at step 1 and step 9.

## Ground rules
- Do not raise any issue that the pages or files you read do not prove. Each issue: number of affected pages, one real URL, a fix that fits the CMS/framework.
- Ignore: keyword density, semantic scores, "toxic links", disavow, `llms.txt` (not counted as an error). Keyword cannibalization only when two pages share the same intent and the same angle.
- Speak in probabilities, do not promise rankings.

## Steps

### 0. Understand the business, pick strategic pages
- Do: from `AGENTS.md`, the progress file, and the home page, write 4 lines: what is sold to whom, CMS/framework, country and language, how it makes money. Ask the user only for what you cannot find.
- List page templates (home, category/collection, product/service, article, static page) and 5–20 **strategic pages** (pages that need to rank and sell). The whole audit evaluates these first.
- Done when: you have the 4 business lines + the list of page templates and strategic pages.

### 1. Lock scope and take a baseline
- Do: confirm the user operates the site. Record `git status`, do not touch files that are mid-edit. Run, fix nothing before you have numbers:
  `python -X utf8 "SKILL_DIR/scripts/audit_seo_geo.py" https://domain --sample 0 --out "OUT_DIR/audit.json"`
  `SKILL_DIR` is the folder containing this file. `OUT_DIR` is a temp folder outside the repo; always put paths in double quotes. `--sample 0` measures every URL; use it when the sitemap has under about 2,000 URLs. Larger, use `--sample 300`; the script keeps the 50 shallowest URLs automatically. A random sample once missed a language root page.
- Read the first warning line. If antivirus or a proxy sits in between, treat TTFB and size as relative numbers. No warning does not prove it is clean: the script only sees Python's connection, Chrome may be intercepted differently, so also check for unexpected requests in Lighthouse at step 2.
- The script also measures internal links (pointing to redirects/errors, parameters, nofollow, empty/generic anchors, orphans, depth, inlink count), the 404 page status code, and outdated-content signals (`stale_summary`). A site with a few hundred pages takes 10–20 minutes: run it in the background.
- Search Console "Pages" (indexed, not indexed, reason): use it if you have access or the user exports a file; otherwise write "needs data".
- If a source in `data-sources.md` is available, run it now: `gsc_insights.py` (CTR gap, near top, keyword map, cannibalization, titles to rewrite; add `--ga4`/`--revenue-csv` to rank by money), `field_speed.py` (real-user speed), `merchant_check.py` (shops: eligible for the free Shopping tab, strike-through prices without `priceValidUntil`, `noindex` products). Example: `python -X utf8 "SKILL_DIR/scripts/merchant_check.py" https://domain --sample 0 --out "OUT_DIR/merchant.json"` (`--sample 0` checks every product page; change `--pattern` if product URLs have no `/product/`). A missing key does not stop the work: note which source is missing and who must create it.
- Done when: you have the baseline JSON and know exactly which URLs were measured and which were not.

### 2. Measure speed, real data
- Do: read the "Reading speed numbers" section in `reference.md`, then run the Lighthouse command there. If the machine has its own speed skill such as `bto-page-quality`, read it too. Mobile, at least 3 runs per URL, take the median, record the spread. Measure the home page, the page with the heaviest HTML per the step 1 JSON, one content page, one page per language. Do not build in parallel while measuring.
- If a script injected by software is present: run an extra set with that script blocked, report both sets and state which one is used for comparison.
- CrUX, GA4, Search Console: use them if a key or access already exists in the environment. You may try the public API once without a key. Otherwise write "not measured, because...". Do not log in, do not create accounts.
- Done when: each source has numbers or a reason they are missing.

### 3. Review against the checklist and what the script cannot see
- Do: go through sections A–I (I only for shops) in `checklist.md` on each page template, strategic pages first. E-E-A-T (section F) requires opening and reading the pages yourself, not inferring from the script. Read the code that generates metadata, sitemap, i18n. Sampling does not catch all duplicates. Open a page in each language, including listing pages: most of the body inside `<main>` must be in the language declared in `lang` and `hreflang`.
- GEO: content is in the HTML before JS runs; the answer sits near the top of the page, measured by order in the HTML because bots do not see the layout (if the `before_h1` column exceeds 150 words, find the cause in the code); sources, author, date, license are clearly visible; AI search bots can get in.
- The `words` column may include a table of contents in the body, so a page not flagged as thin may still lack content.
- Retest with `curl.exe` any point Lighthouse flags as bad before treating it as an error; see the false-positive table in `reference.md`.
- Done when: each error has a URL or `file:line` as evidence.

### 4. Rank work by impact
- First, errors that keep pages out or get them misread (`noindex`, canonical, duplicates, bot blocking), then structured data, then speed, and last title and description.
- For each error record: severity (confirmed or only a signal), evidence, any mitigating factor. Example: `www` returns 200 but the canonical is correct, so rank it lower. A spoofed User-Agent is only a signal; confirm in the CDN dashboard.
- Keep a separate "Not an error" section: things a tool flagged that turned out wrong on recheck.
- Do not fix what the numbers show is already fine. A score gain smaller than the spread is not an improvement.
- With Search Console/GA4 numbers, rank by lost clicks and money (`gsc_insights.py`), not by number of pages with errors. For the 3–5 main sales queries: get the top 3 URLs (web search, do not scrape Google), then `serp_compare.py` to check search intent (SXO).
- **Does the page keyword match real queries** (with Search Console): for each strategic page compare the keyword in the title with that page's own top-impression query. Record one of four: MATCH · MISMATCH (Google ranks the page for another query; fix title/H1 to the real query if the intent is right) · MISSING (title lacks the keyword) · NO DATA (under 30 impressions, do not conclude). MISMATCH pages in positions 4–20 go first.
- Deliver **one single table**: priority (1 = urgent) · issue · why it matters · exact recommendation · example (one real URL) · page count. Sort by business impact: sales pages before blog posts. Then pick the **10 most worthwhile actions**.
- SXO/CRO needs conversion numbers: this skill does not add tracking. To add or check conversion tracking, use the `bto-posthog` skill if the machine has it.
- **Clean up old debt**: use the script's `stale_summary` and `pages[].stale` (years ≤ this year − 2 in a context like "năm 2016", "in 2019", "©"…, and `dateModified` older than 12 months). Read each quote yourself and drop valid history. A "since/founded/từ năm" year (kind `mốc từ năm`) is usually not an error. A figure with its year stated ("In 2018 there were 11,500 deaths…") is a valid citation; propose an update only when a newer number from a reliable source exists. For the rest: the AI drafts an update (old sentence → new sentence, source of the new figure), the user approves. **Never edit the content yourself.** For messy internal links see checklist section B.
- **"Needs more data"** section: what technical checks cannot answer (queries with high impressions and few clicks, business keywords and difficulty, real competitors on business queries, backlinks, "best/reviews/price/alternative to" questions the AI should cite), with the source to get it from (Search Console, GA4, keyword tool) and who must grant access.
- Done when: you have the ranked error table, the top 10, the "Not an error" table, and the "Needs more data" section. If only an audit was requested, stop here and write the report using the template in `reference.md`.

### 5. Fix in code
- JSON-LD declares only what has a source in the repo. Do `llms.txt` only when the user wants it; it does not count as SEO work.
- One commit per error type, and **every commit builds on its own**: run the build after each commit, or do not split with automated tools.
- Put domain verification files in the repo's static folder, not only copied by hand onto the server.
- Add tests for JSON-LD and metadata following existing test patterns.
- Done when: typecheck, tests, build are all green, and the JSON-LD validator reports 0 errors.

### 6. Re-measure and report
- Do: re-measure the same URLs under the same conditions. State clearly whether numbers are local or live. Write the report using the template in `reference.md`.
- Decisions the user must make: put them on the project's approval board if there is one, with a suggested choice.
- Done when: the report opens, and the user clearly knows the live site has not changed yet.

### 7. Ship, only when the user approves
- **Stop, ask first:** push, deploy, DNS changes, Cloudflare, blocking or allowing bots, rewriting git history.
- Build the package **after the final change**. Check the package contains the new files before giving the command. Update every checksum (md5) in the deploy docs.
- Keep the deploy command and the rollback command in two fully separate blocks. Mark the rollback block "run only on failure", and only give commands with a real backup name.
- Before push: check the remote is correct, the repo visibility is correct, scan the part about to be pushed for secrets and large files. No `git add -A`.

### 8. Verify on the live site, then open data sources
- Do: rerun the script on the live site. Compare each fixed error. Report what could not be checked, e.g. UI interactions.
- Guide the user: Search Console (Domain type, TXT record, submit sitemap), Bing Webmaster, PageSpeed Insights from a machine with no antivirus in between, Rich Results Test.
- **IndexNow** (Bing, Yandex, Naver; Copilot and ChatGPT search lean heavily on the Bing index): propose it if the site has none. It needs a key file at the web root and a ping with changed URLs after each deploy. On WordPress use the installed SEO plugin's feature if it has one. Pinging is an outbound action: ask the user first.
- Done when: live numbers match the build, or each mismatch is clearly noted.

### 9. Monitor and prove impact
- **Deploy guard**: `monitor.py` saves a baseline of strategic pages on first run; after every deploy and weekly it compares again, and on red errors (non-200, noindex, canonical changed, robots blocking Googlebot, sitemap shrank) it exits with code 2 and alerts Telegram. Hook it into the deploy script or a schedule: ask the user first.
- **AI presence**: the same set of 20–50 questions every week, `ai_visibility.py` (free Gemini) + `--manual` for ChatGPT/Perplexity/AI Overview, `--report` for trends. The "sources AI uses instead of you" column is the list of pages to learn from and to get mentioned on (off-page).
- **External links**: `bing_links.py`. Do not clean links, only learn which kinds of pages get linked.
- **Impact**: log `changes.csv` (date, URL, what changed) on every fix; after 4 weeks run `impact.py` to compare the fixed group with a control group. Under 100 clicks, say "not enough to conclude".
- Done when: the baseline is saved, the AI question set exists, `changes.csv` has rows for this round of fixes, and the user knows the rerun schedule.

## Do not
- Do not call local numbers live numbers. Real case: antivirus in between dropped the home page score from 81 to 67.
- Do not infer "not enough traffic" from an API error. Real case: CrUX returned 403 because of a missing key, not low data.
- Do not fabricate `FAQPage`, reviews, star ratings, authors, or dates to get rich results.
- Do not edit content, medical or legal wording to make it "easier to cite". Put it in the recommendations.
- Do not promise rankings or AI citations. `llms.txt` is a voluntary standard; state clearly that it is uncertain which bots read it.
- Do not print or write API keys, tokens, passwords. The user types server passwords in their own terminal, not in chat.
- Do not scan other people's sites with a spoofed User-Agent.

## Done when
- The report has a before/after table with source and date, fixed errors with their commits, what could not be measured, and user tasks ranked by impact.
- If deployed: the script rerun on the live site no longer shows the errors reported as fixed.

## Eval

| Metric | How to measure | Target |
|---|---|---|
| Triggered at the right time | 5 prompts that should trigger + 5 that sound similar but should not | ≥ 9/10 |
| Real errors caught | Run on a site with known errors, count errors found | 100% of known errors |
| False reports | Count errors reported that turn out wrong on recheck | 0 serious errors |
| Fixed errors still on the live site | Rerun the script after deploy | 0 |
| Places the user had to fix by hand or re-ask | Count per run | Decreasing, down to 0 |

## Feedback log

| Date | What happened | What was changed |
|---|---|---|
| 04/12/2026 | Skill eval on a test site with 16 planted issues + 5 clean pages: scripts fully caught 13/16 (canonical to a 404 only partly, strike-through without `priceValidUntil` and two conflicting shipping claims missed), 3 minor false positives; `merchant_check --sample 0` checked 0 pages yet reported success | v3.5: `merchant_check` `--sample 0` = all, 0 pages checked prints an error and exits non-zero, warns on `noindex` products, requires `priceValidUntil` only when on sale, `aggregateRating`/`review` only if real reviews exist (not counted as missing); `audit_seo_geo` fetches canonical targets (error/redirect/noindex), 2 site-level Misrepresentation checks (strike-through without `priceValidUntil`, free-shipping claims with more than one condition), broken links list source page + anchor, `llms.txt` moved to a note. Rerun: 16/16 caught, 0 false positives on the 5 clean pages; description adds Merchant triggers and excludes auditing a competitor's site |
| 04/12/2026 | A POD shop (WooCommerce + Next.js) was suspended in Merchant Center for "Misrepresentation", all ~21,800 products disapproved. Causes: two conflicting shipping claims, strike-through prices with no end date, missing seller info, Merchant shipping and return policy differing from the site, feed stale for 11 hours because building it inside the web process ran out of memory | Checklist I: 6 anti-Misrepresentation checks; check the feed's `Last-Modified` instead of trusting code; request review exactly once. Not yet in scripts (conflicting shipping text, strike-through without `priceValidUntil`, feed age) |
| 01/12/2026 | User shared the article "SEO & GEO 2027 in the age of agentic AI" (content includes images/video, SEO tied to CRO, cleaning up old debt, multi-channel SEO to build the entity). The skill already had internal links, speed, alt, `sameAs`, original images, SXO; it lacked outdated content and video | v3.2: script records outdated-content signals (old year with a quote, "since/founded" years as a separate kind, `dateModified` older than 12 months) → "Clean up old debt" in step 4, the AI proposes, the user approves. Real test on zero2better (51 pages): 21 pages with signals, mostly figures with the year stated (valid citations, still need a human), 2026 dates not flagged; checklist: `VideoObject` + transcript, images/video matching each step, check `sameAs` against the real channels; points to `bto-posthog` for conversion tracking; `data-sources.md`: Search Console platform properties (Instagram, TikTok, X, YouTube; Threads/Facebook have no official source) |
| 01/12/2026 | User shared the WordPress plugin wriai SEO Turbo 0.1.0 (GPLv2, 37 tools) asking what to bring into the skill | v3.3, ideas only, no code copied (GPLv2 cannot merge into MIT): step 4 keyword status MATCH/MISMATCH/MISSING/NO DATA (30-impression threshold); step 8 IndexNow; checklist B safe link-insertion rules + WordPress uses the installed SEO plugin, 404 → 301 with user approval. Skipped: credit-based AI writing, compression/WebP/defer JS (speed work), watermark. Already in the skill: orphans + inbound link suggestions, positions 4–20, deploy guard, schema/canonical/sitemap/robots checks |
| 30/11/2026 | The agent advised "sign up for Merchant Center" although the store already had it (16,079 items, recorded in the project's progress file since 27/11). The script only sees public pages; the agent neither read the progress file nor asked | `merchant_check.py` no longer prints an unconditional sign-up tip; checklist I: search the project files for `merchant`/`feed` and ask first; with a feed, check price parity |
| 30/11/2026 | User asked for the 10 missing marketing points, said to do all the free parts | v3.1: `data-sources.md` + 8 scripts (`gsc_insights`, `serp_compare`, `ai_visibility`, `bing_links`, `merchant_check`, `monitor`, `impact`, `field_speed`), step 9. Real test: merchant_check caught AggregateOffer on 14/15 products of a POD shop; monitor caught a canonical change; PSI without a key hit the quota (429). Not yet tested with real keys: GSC, GA4, Gemini, Bing |
| 30/11/2026 | User provided an "audit like an SEO consultant" prompt + an SEO/AEO/GEO/AIO/SXO cluster diagram, wanted an agent to be able to use it | v3: step 0 business + strategic pages, ground rules, `checklist.md` A–H, script measures internal links + 404 + meta keywords + alt + h2/h3 questions, single table + top 10 + "Needs more data"; `llms.txt` no longer counted as an error. Test case: a WooCommerce + Next.js POD shop, 542 pages |
| 06/11/2026 | A new agent test-ran steps 1 to 4: found the known errors on its own and a few new ones. Revealed: a 200 sample missed a language root page, the Lighthouse command was missing, site-level errors were easy to miss, the report template did not fit audit-only cases | v2: `--sample 0`, added command, site-level error section, false reports, report template |
| 06/11/2026 | Created from a real case. Only 1 real run so far, user asked to make the skill right away | v1 |

## This skill must improve itself
1. **Eval after every run.** If a step is missing, edit this file directly and add a log row.
2. **Look things up occasionally to update.** Bot names, Cloudflare menu names, and Google-supported rich result types change over time. If the list is a few months old, recheck the original docs.
3. **When a stronger model is available, rerun the test cases.** Drop lines that are no longer needed.
4. **If you don't know, ask a person**, don't guess.
