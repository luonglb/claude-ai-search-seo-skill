# Full audit checklist

Open at step 3 of `SKILL.md`. Each line becomes an "issue" only with evidence: number of affected pages, one real URL, a fix that fits the site's CMS or framework. If it cannot be proven, put it under "Needs more data", not as an error.

Check strategic pages first (sales pages, categories, collections, service pages). Legal pages or CMS-generated pages that are not indexed do not count as errors.

## A. Technical SEO: can Google read it

| Check | Passes when | Source |
|---|---|---|
| Indexable page ratio | Every strategic page is 200, no `noindex`, self-referencing canonical | script: `pages[].flags` |
| Reasons for non-indexing | Each broken strategic page has a reason: noindex, different canonical, redirect, 4xx, 5xx, blocked by robots | script + Search Console "Pages" |
| robots.txt | Does not block Googlebot, Bingbot, AI search bots; has a `Sitemap:` line | script: Bot table |
| Sitemap | Contains all strategic pages; no noindex, redirected, or error pages; correct `lastmod` | script |
| Redirects | http→https and www↔apex in exactly one 301, no long-lived 302 | script: `redirects` |
| 404 page | Returns a real 404 status, links back to strategic pages | script: `not_found_status` + open manually |
| Subdomains, staging | Not open to Google | `site:` and Search Console |
| Content only after JS | Compare raw HTML with the rendered page on each template. Most AI bots do not run JS | `curl.exe` vs. browser; `words` column |
| Search Console | Only consider strategic pages in "Crawled/Discovered - currently not indexed" | needs the user to grant access or export a file |
| Multilingual | Bidirectional hreflang, correct `html lang`, body in the correct language | script: `locale_issues` |

## B. Internal links

| Check | Passes when | Source |
|---|---|---|
| Pointing to redirects or errors | 0. Record source page, anchor, current URL, final URL | script: `link_issues` |
| Pointing to http, parameterized URLs, non-canonical URLs | 0 | script |
| `nofollow` on internal links to important pages | 0 | script |
| Orphan pages | 0 strategic pages (trust the number only with `--sample 0`) | script: `orphans` |
| Depth | Strategic pages ≤ 3 clicks from the home page | script: `depth` |
| Inlink count | Strategic pages ≥ 3. If short, suggest 3–5 same-topic pages + a specific sentence to place the link, anchor is the target page's keyword | script: `inlinks` |
| Anchor | Not empty, not generic ("read more", "click here"); one anchor does not point to two different pages | script |

Note: the script reads raw HTML. Menus and footers built with JS will not be counted. If many pages show as orphans, check the raw HTML before concluding.

**Insert internal links safely:** never put an anchor inside H1–H6 headings, an existing link or an image caption; the anchor is a phrase already in the sentence, do not write a new sentence just to hold a link. Log every inserted link in `changes.csv` so it can be undone.

**WordPress:** if Yoast, Rank Math, AIOSEO or SEOPress is installed, edit title/meta/canonical in that plugin's own fields; do not install a second SEO plugin (two plugins printing the same tags is a duplicate error). If the plugin keeps a 404 log, take the 404s that get visits and propose a 301 to the closest matching page; the user approves each row.

## C. On-page, per page template

- **Title**: present, not duplicated, ≤ ~600 px (about 55–60 Latin characters), main keyword first. The most important on-page factor.
- **Meta description**: present, not duplicated. Secondary, affects click-through rate.
- **H1**: exactly one, not duplicated across pages. For each template, record the recommended structure (text + tag). Extra headings in header and footer become `p` or `span`.
- **Duplicate, near-duplicate, thin**: product pages that differ only by color or size with identical descriptions are near-duplicates.
- **Keyword cannibalization**: count it only when two pages share the same search intent **and** the same angle.
- **Meta keywords**: remove if still present.
- **Images**: heavier than display size, jpg/png instead of WebP/AVIF, missing alt. Low priority.
- **Images and video are part of the content**:
  - Page with an embedded video: needs `VideoObject` (see the table in section E) and a transcript or text summary of the video in the HTML. AI bots do not watch video, they read text. The transcript is a recommendation for AI reading, not a Google requirement.
  - Images and video match each step of the article: a step that is hard to follow in words gets an image or video clip of that exact step, not a generic illustration.
  - Strategic page with no real images or video (original photos, self-shot video): put it under **recommendations**, not as an error. Do not fill the gap with AI or stock images.

## D. Speed and mobile

- Run PageSpeed Insights (or Lighthouse per `reference.md`) **once** per page template. One line per opportunity with the specific resource: unused JS, render-blocking resources, oversized images, lazy load, compression, TTFB, LCP, CLS. Never write "the page is slow".
- Check mobile rendering for each template: buy button, size picker, text readable without zooming.

## E. Structured data (paste-ready JSON-LD)

| Page template | Type | Required |
|---|---|---|
| Home page | `Organization` or the narrowest type (`OnlineStore`…) + `WebSite` | `name`, `url`, `logo`, `sameAs` real social profiles |
| Product | `Product` + `Offer` (+ `MerchantReturnPolicy`, `shippingDetails` if they really exist) | `name`, `image`, `offers.price`, `priceCurrency`, `availability` |
| Article | `BlogPosting` | real author, `datePublished`, `dateModified` |
| Every subpage | `BreadcrumbList` | matches the visible breadcrumb |
| Page with an embedded video | `VideoObject` | Google requires `name`, `thumbnailUrl`, `uploadDate`; recommends `description`, `contentUrl` (or `embedUrl` if there is no file URL), `duration` |

Video requirements source: developers.google.com/search/docs/appearance/structured-data/video (recheck before changing code, the list can change).

Fix syntax errors. Never remove existing valid reviews or ratings. Never fabricate reviews, stars, or FAQs.

## F. E-E-A-T, trust (read the pages yourself, don't guess)

Read the home page, About, Contact, Policies (returns, shipping, privacy, terms) and 5–8 articles or product pages.

- About shows a real person or company, year, city. Entity details match the payment gateway.
- Contact, legal, privacy are linked from the menu or footer.
- Articles have an author with a real name, photo, and a bio saying why they are credible. No "editorial team", no fake authors, no AI-generated author photos.
- Published and updated dates are visible.
- Outdated information: read the script's `stale_summary` and `pages[].stale` blocks (old years, `dateModified` older than 12 months). These are signals: read the quote yourself before concluding. Handle them under "Clean up old debt" in step 4 of `SKILL.md`.
- Numbers are consistent across pages (years in business, customer count, delivery time).
- Social links work.
- Comparisons have a "how we compare" box: criteria, sources, date, affiliate disclosure.
- Real customer reviews are visible; if none, name possible sources (Google, Trustpilot, Etsy).
- Real experience: original photos (customers wearing the product, real product shots), proprietary numbers.
- Health, money, legal topics (YMYL): need a qualified, named reviewer.
- Things only the site owner can provide (bio, photo, credentials, licenses): **ask the user for them**, do not invent.

## G. AEO and GEO: getting answered and getting cited

- Questions customers often ask (size, delivery time, returns, material, how name printing works) have a short 40–60 word answer right under a question-style heading, in the raw HTML. Script: `q_heads` column.
- If an FAQ is really displayed on the page, `FAQPage` may be added; do not invent FAQs just for rich results (Google almost no longer shows FAQ rich results for commercial sites, but they still help AI reading).
- Clear entities: brand name, products, materials, print location, written consistently; `sameAs` links the real profiles.
- Check `sameAs` against the real channels:
  - Get the channel list (YouTube, TikTok, Facebook, Instagram, Pinterest, Threads…) from the project's progress file or `AGENTS.md`. If not found, ask the user; do not guess from the brand name.
  - A real channel missing from `sameAs`: **recommend adding it**. `sameAs` pointing to a dead channel or one that is not yours: error.
  - The brand name is written the same way on the site and every channel (capitals, spaces, Vietnamese diacritics). If it differs, add a recommendation; renaming a channel is the user's job.
- AI search bots and page-fetch bots can get in (Bot table). Training bots are the user's decision.
- Brand mentions off-site (Reddit, Pinterest, press, reviews) are an important GEO signal but are off-page work: put them in recommendations, not as technical errors.
- `llms.txt`: not counted as an error, not placed in the top 10.
- Measure when possible: `ai_visibility.py` weekly, same question set. Without numbers, do not say "AI has cited it".

## H. SXO: found, but do they buy

- Search intent (`serp_compare.py`): the landing page matches the page type in the top 3 (top 3 are articles = informational query; product or category pages = buyer).
- Above the fold on mobile you see: price, image, buy button, shipping info or order deadline.
- Filters, size picker, personalization usable one-handed.
- No popup covering content right on arrival from Google.
- Use conversion numbers (GA4, Pixel) only when readable; otherwise write "needs data".

## I. Shops: Google's free channels

- Product JSON-LD eligible for the free Shopping tab (`merchant_check.py`): single-price `Offer` or `ProductGroup` + `hasVariant`; has `shippingDetails`, `hasMerchantReturnPolicy`, `brand`, `gtin`/`mpn`/`sku`.
- Is Merchant Center already set up: search the project's progress/AGENTS files for `merchant`, `feed`, `g:id`, then ask the user. The script cannot see private accounts, so never conclude "not set up". Never sign up on the user's behalf.
- If a feed exists: on-page price and availability must match the feed; review the Needs attention (disapproved) list from a user screenshot or granted access.
- **Prevent "Misrepresentation"**: Google suspends the whole account and disapproves every product. Check all 6 groups before the user requests a review:
  1. **One shipping sentence**: announcement bar, hero, product page, cart, footer and Shipping page state the same condition. Two parallel claims ("free shipping on every order" and "free on 3+ items") are enough to get suspended.
  2. **Strike-through prices must be real**: show "Was / Save / −x%" only during a sale with an end date; JSON-LD `priceValidUntil` and feed `sale_price_effective_date` carry that date; the site drops the strike-through itself after it. New products get no strike-through (never sold at the "original" price = fake reference price, also an FTC issue).
  3. **Who is selling**: About, Contact, footer, Privacy, Terms say who sells, from which country, where items are printed/shipped from; email on the shop domain (not gmail), optionally a phone (say "text only" if that is the case); `Organization.contactPoint` matches.
  4. **Merchant Center matches the site**: business info, shipping cost, return policy (conditions, window, who pays) say exactly what the site says. Delete forgotten test shipping services (e.g. an odd 2,999 USD rate).
  5. **The feed is really fresh**: check the feed URL's `Last-Modified` and dates inside items; don't trust "code is fixed". A feed built inside the web process can run it out of memory, get it restarted, and never write the file; build the feed in a separate process.
  6. **Request review exactly once**, after site, feed and Merchant Center agree and Google has refetched the feed (Fetch now). A rejected early request means a longer wait. The AI never clicks this.

## Do not (per user request)

- Do not score keyword density or semantic scores, do not clean up "toxic links", no disavow file.
- Do not promise rankings. Speak in probabilities ("likely", "usually").
- Optimize a page once, thoroughly, and wait about 3 months before re-evaluating.
