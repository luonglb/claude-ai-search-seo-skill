# Real data sources (free) and bundled scripts

Open at step 1 (connect data) and step 9 (monitoring). Every source below is free. Keys and tokens go only in environment variables or files outside the repo; never print them, never commit them. The user creates keys and logs in themself; the agent does not create accounts on their behalf.

## Lookup table

| Marketing question | Script | Needs (free) |
|---|---|---|
| Which pages get many impressions but few clicks, how many clicks and how much money are lost | `gsc_insights.py` | Search Console (OAuth) or CSV; money: GA4 (OAuth) or a revenue-per-page CSV |
| Which keywords each page holds, which pages compete for each other's keywords | `gsc_insights.py` (`keyword_map`, `cannibalisation`) | same as above |
| Which titles to rewrite first | `gsc_insights.py` (`title_candidates`) | same as above |
| What page type is in Google's top 3 for sales queries, what we are missing | `serp_compare.py` | Top 3 URLs obtained by a person or the agent's web search tool. Do not scrape Google |
| Does AI mention or cite the brand, this week vs. last week | `ai_visibility.py` | `GEMINI_API_KEY` (free tier) and/or `--manual` for a person to ask ChatGPT, Perplexity, AI Overview |
| Who links to the site | `bing_links.py` | `BING_WMT_API_KEY` |
| Are products eligible for the free Shopping tab | `merchant_check.py` | nothing |
| Did the last deploy break SEO | `monitor.py` | nothing; Telegram alerts if `SEO_TELEGRAM_BOT_TOKEN` + `SEO_TELEGRAM_CHAT_ID` are set |
| Did the fix work | `impact.py` | Search Console (OAuth) + a `changes.csv` file |
| Which queries bring up our YouTube, TikTok, Instagram, X posts on Google | no script, see Search Console | platform property (section below), added by the user |
| Real-user speed (the numbers Google uses) | `field_speed.py` | `GOOGLE_API_KEY` (without a key the shared quota often runs out, HTTP 429) |

Run any script with `python3 -X utf8 "SKILL_DIR/scripts/<name>.py" --help` to see its parameters (Windows: `python`).

## Google: Search Console + GA4 (once, about 10 minutes, done by the user)

1. Go to console.cloud.google.com, create a project (free, no card needed).
2. "APIs & Services" → "Enable APIs": **Google Search Console API**, **Google Analytics Data API**, **PageSpeed Insights API**.
3. "OAuth consent screen": type External, add your own email to "Test users".
4. "Credentials" → "Create credentials" → "OAuth client ID" → type **Desktop app** → download the JSON file. Keep it outside every repo, e.g. `~/.seo-geo-audit/oauth-client.json`.
5. Also in "Credentials" → "API key" → restrict the key to PageSpeed Insights API only.
6. Set environment variables (PowerShell, your machine only):
   ```powershell
   [Environment]::SetEnvironmentVariable("GOOGLE_OAUTH_CLIENT", "$env:USERPROFILE\.seo-geo-audit\oauth-client.json", "User")
   [Environment]::SetEnvironmentVariable("GOOGLE_API_KEY", "<paste key>", "User")
   ```
   macOS, Linux (zsh/bash): add to `~/.zshrc` (or `~/.bashrc`):
   ```bash
   export GOOGLE_OAUTH_CLIENT="$HOME/.seo-geo-audit/oauth-client.json"
   export GOOGLE_API_KEY="<paste key>"
   ```
   Open a new terminal. On the first run of `gsc_insights.py` a browser opens asking for **read-only** access; the token is saved at `~/.seo-geo-audit/google-token.json`.
7. That Google account must have view access to the Search Console property (Domain type: `sc-domain:example.com`) and the GA4 property (ID under Admin → Property details).

Without OAuth: Search Console → Performance → Export → CSV. The UI export has no query-page pairs, so the keyword map and cannibalization will be incomplete; state this in the report.

## Search Console for social channels (platform properties)
Since 07/2026 Search Console has a new property type for social and video channels, called a platform property. It shows which Google Search queries surface the channel's posts: clicks, impressions, CTR, position, per post. Useful for building a multi-channel entity: you see which channels Google actually shows.

- Supported platforms (per Google's docs): **Instagram, TikTok, X, YouTube**. Threads and Facebook are **not** in the official docs; do not promise them to the user.
- Done by the user: search.google.com/search-console/welcome (or the property selector → "Add property") → click "Add" next to the platform → follow the verification and authorization steps → "Go to property". Add each channel account once. Data appears after a few days.
- Limits: numbers from Google Search only (plus Discover, Google News if any), not in-app views. Rolling out gradually, may not be on every account yet. If the connection is lost, verify again.
- Sources: developers.google.com/search/blog/2026/07/search-console-social-video-platforms · developers.google.com/search/blog/2026/07/platform-properties-social-video-guide · support.google.com/webmasters/answer/17148418 · analysis guide: developers.google.com/search/docs/monitor-debug/analyze-social-video-content (checked 01/12/2026).

## Gemini (measuring AI presence)
aistudio.google.com → Get API key → `GEMINI_API_KEY`. The free tier has per-minute and per-day limits; the script pauses 4 seconds between questions. Model names and quotas change over time: on a 404 model error, pass a new `--model`. Results only represent Gemini with Google Search, not ChatGPT or Perplexity: use `--manual` for those apps, same question set every week.

Question set: 20–50 questions real customers would ask, in three groups: research ("is low-sodium salt healthy"), comparison ("which matching family Christmas shirts are best", "X alternative"), purchase ("where to buy custom family name shirts"). Do not change the questions between weeks, or the numbers will not be comparable.

## Bing Webmaster
bing.com/webmasters → add the site (one-click import from Search Console) → Settings → API access → create a key → `BING_WMT_API_KEY`. Bing also feeds data to Copilot and many AI assistants, so submitting the sitemap here helps GEO.

## Telegram (alerts from `monitor.py`)
Use an existing bot. Set `SEO_TELEGRAM_BOT_TOKEN`, `SEO_TELEGRAM_CHAT_ID` as user environment variables. Run weekly and after every deploy: add to the last step of the deploy script, or Task Scheduler (Windows) / cron. Scheduling is a system change: ask the user first.

## Google Merchant Center
merchants.google.com (free) → verify the domain → enable "free listings". Product source: "from your website" (relies on Product JSON-LD, needs a single-price `Offer` or `ProductGroup` + `hasVariant`) or a feed from a Woo plugin. `merchant_check.py` checks the page side; for feed-side errors see Merchant Center → Diagnostics. Recheck the requirements in Google's docs (merchant listing structured data) before changing code.
