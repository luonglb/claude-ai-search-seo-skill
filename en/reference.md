# Reference for seo-geo-audit

Open at step 1 of `SKILL.md`. Drawn from a real case (11/2026, static Next.js content site, Cloudflare, self-deployed to a VPS, a few hundred pages).

## Known traps

| Trap | What happened | What to do |
|---|---|---|
| Antivirus intercepting TLS | Kaspersky swapped the certificate and injected a script from `kaspersky-labs.com` (this sign is more reliable than the protocol, since HTTP/1.1 vs `h2` sometimes varies). Table-of-contents page scored 50, 72 after blocking the script | Check `tls_issuer` and unexpected requests in Lighthouse (on the same machine Python still sees the real certificate, so one clean source is not enough), block the injected script, treat numbers as relative, ask the user to re-measure on PageSpeed |
| Permission errors read as conclusions | PageSpeed API returned 429, CrUX returned 403 | Write "not measured, reason", draw no conclusion about traffic |
| Fake translations | Hundreds of `/en/` pages with an English UI, body still in the source language, declared as translations via hreflang | Point canonical to the original, remove hreflang, remove from sitemap. Tell the user: those pages will gradually drop out of Google |
| `robots.txt` allows but the network blocks | PerplexityBot got 403 although `robots.txt` did not disallow it | Compare both columns. A spoofed User-Agent has no real IP, so record the result as a signal, then check in the dashboard |
| Robots injected by the CDN | Cloudflare added rules itself; `robots.ts` in the repo does not reflect the live site | Always read `robots.txt` on the live site |
| Sample misses duplicates | The sample showed only a few dozen duplicate pairs; the code showed every page of that type was duplicated | Also read the metadata-generating code |
| Large list embedded in HTML | The table of contents was over 2 MB because it embedded search data for all content, and every page preloaded it | Send the first part, load the rest on demand. After the fix: under 200 KB |
| Splitting commits with a tool | 4 commits did not build on their own, a fix commit had to be added | Build after each commit |
| Tests overwrite files mid-edit | Playwright overwrote someone else's screenshots that were mid-edit | Back up, copy back, compare md5, do not include in the commit |
| Stale deploy package | `out.tgz` was still the previous build, the md5 in the docs still matched so the check reported OK | Rebuild after the final change, check the new file names in the package |
| Verification file deleted | `rsync --delete` would delete files copied by hand onto the server | Put it in the repo's static folder |
| User pasted the rollback block too | Pasted the rollback command containing `YYYYMMDD-HHMM` as well; luckily the command errored before copying | Keep the rollback block separate, mark it "run only on failure", use the real backup name |
| Measuring and building at the same time | A busy machine skews the numbers | Finish measuring, then build |
| Sitemap images counted as pages | `image:loc` was read as `loc`, 1,451 image files became "pages missing a title" (a WooCommerce + Next.js shop, 30/11) | Script fixed: only take sitemaps.org `loc` |
| `<title>` of an SVG icon | Next.js inserts `<svg><title>Close</title>` into the body, the title got appended, duplicates falsely reported | Fixed: only take the first `<title>`, outside SVG |
| 404 test missing trailing `/` | A `trailingSlash` site returns 308 then 404, reported as soft 404 | Fixed: test the URL with `/`, follow redirects |
| `aria-hidden` product card image links | 2,322 "empty anchors" were hidden image links right next to a text link to the same target | Not an error; the script skips `aria-hidden` links |
| Pagination canonical to page 1 | `/shop/?page=2` canonical `/shop/`: products only on page 2+ became orphans (74% of products on a POD shop) | Real error. The script does not follow `?page=`; with many orphans, open paginated pages and check canonical |
| HTML cache at the CDN | Enabling the cache means purging on every deploy, App Router may mix up RSC | Only suggest it with that cost stated. With App Router, check that RSC requests do not receive cached HTML by mistake and that there is a rollback path |

## Reading speed numbers

- One Lighthouse run is not a measurement. Run several times; differences smaller than the spread do not count.
- CrUX having no row for a page or country means not enough public data, not that it is fast. An API error is a measurement error, not a conclusion.
- Real-user numbers can be skewed by headless bots or the operator themself on low-traffic pages. Filter before concluding.

## Lighthouse command

Run outside the repo, do not install into the repo. Bash:

```bash
npx --yes lighthouse@latest "https://domain/" --only-categories=performance,seo,best-practices,accessibility \
  --output=json --output-path="OUT_DIR/home-1.json" --quiet --chrome-flags="--headless=new"
```

- If Chrome is not found, set the `CHROME_PATH` variable to Chrome or Edge.
- Block software-injected scripts: add `--blocked-url-patterns="*kaspersky-labs.com*"` (replace with the host seen in the network panel).
- Record the Lighthouse version in the report. Before and after must use the same version.
- In PowerShell 5.1, `curl` is an alias for `Invoke-WebRequest`; you must type `curl.exe`.

## Lighthouse flags that must be rechecked

| Flag | May be wrong because | Check with |
|---|---|---|
| HTML not compressed | Antivirus decompresses before handing it to Chrome | `curl.exe -sI -H "Accept-Encoding: br, gzip" URL`, look at `content-encoding` |
| `robots-txt` lowers the SEO score | Lighthouse does not understand the `Content-Signal` line Cloudflare injects | Read the error entries in the JSON; if only that line, it is not a crawl error |
| CORS error on a CDN beacon | May be caused by intercepting software | Request that file directly, look at the headers |

## Content-Signal

A line Cloudflare injects into `robots.txt`. `search` is search indexing, `ai-input` is feeding into a model to answer in real time, `ai-train` is training. Not declaring a value neither permits nor forbids use for that value. This is a signal, bots may not comply, and it does not replace blocking rules.

## AI bots (checked 06/11/2026, recheck the original docs when stale)

Original docs: https://platform.openai.com/docs/bots · https://docs.perplexity.ai/guides/bots · https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers . For bot names not in the table, such as `meta-externalagent`, `GoogleOther`, look up the vendor's docs, do not guess their role.

| Type | Name | Effect of blocking |
|---|---|---|
| Search | Googlebot, Bingbot, OAI-SearchBot, Claude-SearchBot, PerplexityBot, Applebot, DuckAssistBot | Hard to appear and be cited on that engine |
| On-demand page fetch | ChatGPT-User, Claude-User, Perplexity-User | The assistant cannot read the page when a user asks |
| Training | GPTBot, ClaudeBot, CCBot, Bytespider, Amazonbot | Content less likely to enter models, usually no effect on search bots |
| Only a name in robots | Google-Extended, Applebot-Extended | Not a bot sending its own requests, only declared in `robots.txt` |

Default suggestion: allow search bots and page-fetch bots; training bots are the user's decision. This is a business and copyright decision, do not change it yourself.

## JSON-LD

- Pick only types that fit the page: `WebSite`, `Organization`, `BreadcrumbList`, `Article`, `Book`, `Chapter`, `Product`...
- `author`, `translator`, `datePublished`, `dateModified`, `license` must have a source: a file in the repo or git log. If missing, drop the field, do not guess.
- Syntactically valid JSON-LD does not mean Google will show rich results. After deploy, run the Rich Results Test.

## Report template

```markdown
# SEO GEO report: <domain>
Measured on: <date>. Status: <audit only, not fixed / commits on local machine / deployed>.

## 1. Conclusion (5 lines): SEO, GEO, speed, highest-impact action, measurement limits
## 2. Numbers table
- Measurement conditions (tool, version, number of runs, machine, anything intercepting)
- Live before fix | Local before and after | Size | Crawl | Bots | Sources not measured and why
## 0. Business (4 lines) + page templates + strategic pages
## 3. Single issue table: priority · issue · why it matters · exact recommendation (per CMS) · real URL example · page count · severity (confirmed / signal) · status
## 3a. 10 most worthwhile actions
## 3d. Needs more data: question, source, who grants access
## 3b. Not an error: what the tool flagged, what the recheck found
## 3c. Test results if code was fixed
## 4. Not done yet and why; content recommendations
## 5. User tasks, ranked by impact, with the exact place to click
```
