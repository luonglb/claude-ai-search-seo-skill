# seo-geo-audit

A skill for Claude Code and Codex: audit and fix SEO and GEO for a website you operate, with before and after numbers.

GEO (Generative Engine Optimization) means making AI assistants such as ChatGPT, Gemini, Perplexity and Claude find, understand and cite your pages.

![seo-geo-audit overview](docs/overview-en.png)

Vietnamese: [README.md](README.md). This repo ships two editions of the same skill: `seo-geo-audit` (Vietnamese) and `seo-geo-audit-en` (English, in `en/`). The scripts are shared; their console messages are in Vietnamese, and the agent reports to you in your language.

## What the skill does

1. Understands the business first: what you sell, to whom, and which pages must rank and sell (strategic pages).
2. Takes a baseline with a read-only crawler, then measures speed with Lighthouse.
3. Reviews the site against checklist A–I (`checklist.md`): technical, internal links, on-page, speed, JSON-LD, E-E-A-T, AEO/GEO, SXO, shops (free Google channels).
4. Ranks issues by business impact in one table + the 10 most worthwhile actions + a "needs more data" section, keeping unconfirmed signals and tool false positives apart.
5. Fixes in code, re-measures, writes the report.
6. Deploys only after you approve, then re-checks the live site.

It stops and asks before push, deploy, DNS or CDN changes, and blocking or allowing bots. It never logs into Search Console or GA4 on its own.

## Install

Needs Python 3 (the scripts use only the standard library) and Claude Code or Codex. Speed tests also need Node.js and Chrome or Edge.

**Option 1. Inside Claude Code (plugin), easiest:**

```text
/plugin marketplace add luonglb/seo-geo-audit
/plugin install seo-geo-audit-en@seo-geo-audit
```

Update: `/plugin marketplace update seo-geo-audit`.

**Option 2. One line, installs for both Claude Code and Codex.** Run again to update.

Windows PowerShell:

```powershell
$env:SEO_LANG="en"; irm https://raw.githubusercontent.com/luonglb/seo-geo-audit/main/install.ps1 | iex
```

macOS, Linux:

```bash
curl -fsSL https://raw.githubusercontent.com/luonglb/seo-geo-audit/main/install.sh | SEO_LANG=en bash
```

**Option 3. Let the AI install it.** Paste into Claude Code or Codex:

```text
Install the seo-geo-audit-en skill from https://github.com/luonglb/seo-geo-audit following README.en.md (option 2), check that Python 3 is installed, then run an audit of my site: <your domain>
```

**Option 4. git clone (if you want to edit the skill):**

```bash
git clone https://github.com/luonglb/seo-geo-audit.git ~/.seo-geo-audit/src
mkdir -p ~/.claude/skills && ln -s ~/.seo-geo-audit/src/en ~/.claude/skills/seo-geo-audit-en
```

## Use

In Claude Code, type `/seo-geo-audit-en` or say "run an SEO GEO audit for my site".

Run the crawler alone:

```bash
python3 -X utf8 scripts/audit_seo_geo.py https://your-site.example --sample 0 --out audit.json
```

`--sample 0` checks every URL in the sitemap. For large sites use `--sample 300`. On Windows type `python` instead of `python3`.

## What the crawler checks

- **Site-wide:** `robots.txt`, `llms.txt`, `http` and `www` redirects, HSTS, `lastmod`, caching.
- **Per page:** title, description, canonical, `noindex`, h1, meta keywords, images without alt, question headings, Open Graph, JSON-LD, content present before JavaScript runs, HTML size.
- **Internal links:** orphan pages, click depth from the home page, inbound link counts, links to redirects/errors/http/parameter URLs, internal `nofollow`, empty or generic anchors, a real 404 page.
- **Multilingual:** two-way hreflang, whether language versions share the same body.
- **Outdated content (signals, not errors):** old years in the body with a quote for a human to review, "since/founded" years kept apart, `dateModified` older than 12 months.
- **AI bots:** `robots.txt` rules compared with the real response to each bot's User-Agent.

## Real data (free, you create the keys)

Extra scripts in `scripts/`; key setup in [en/data-sources.md](en/data-sources.md):

| Script | Answers |
|---|---|
| `gsc_insights.py` | Which pages get seen but not clicked, how many clicks and how much revenue that costs; keyword-to-page map; cannibalisation; titles to rewrite |
| `serp_compare.py` | What page type ranks top 3 for a money query, and what yours lacks |
| `ai_visibility.py` | Does AI mention and cite your brand, week by week |
| `bing_links.py` | Who links to your site |
| `merchant_check.py` | Do your products qualify for free Google Shopping listings |
| `monitor.py` | Did the last deploy break SEO (Telegram alert) |
| `impact.py` | Did the fix work, compared with a control group |
| `field_speed.py` | Real-user speed (CrUX) |

## Limits

- ⚠️ **Only for sites you own or operate.** The crawler sends GET requests with AI bot User-Agents.
- **A spoofed User-Agent does not come from the bot's real IP,** so bot results are signals. Confirm in your CDN dashboard.
- **No promise of rankings or AI citations.** `llms.txt` is a voluntary convention; no guarantee any bot reads it.
- **Software in the middle of the connection,** such as antivirus, skews speed numbers. Re-test with PageSpeed Insights from another machine.
- **Used for real on 2 sites so far** (a ~830-page bilingual Next.js book, a 542-page WooCommerce + Next.js print-on-demand store). Steps 1 to 4 have been test-run by a fresh agent. Steps 5 to 8 come from real work and have not yet been test-run independently from the skill file. Bot names and CDN menus change over time; check against the official docs.

## Origin

Personal project, unofficial, not released or endorsed by Anthropic. Third-party credits are in [LICENSE](LICENSE).

## License

[MIT](LICENSE)
