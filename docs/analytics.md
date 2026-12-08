# Analytics: what we measure, where it lives, how to read it

Started Dec 8, 2026 (Analytics phase 1). Brent picked **Looker Studio** as the dashboard ("option C") and asked to learn how site
analytics work. The full plan is the Claude Project doc `claude/analytics-dashboard-plan.md`; this file is the working guide.

**Rules that don't change:** no cookies, no cookie banner, no Google Analytics, nothing that slows the page or breaks the
Lighthouse budget (zero third-party requests in the test). Honest numbers only: a blank beats a guess.

## The sources (what each one can and can't see)

| Source | What it sees | What it can't see | Status |
|---|---|---|---|
| **Google Search Console** | Searches you showed up for, impressions, clicks, CTR, average position, per page and query; indexing problems | Anything after the click | Live (bunkrich@gmail.com) |
| **Bing Webmaster Tools** | Same for Bing, which also feeds ChatGPT search and Copilot | Same | Live |
| **Umami** (main site) | People: visits, pages, referrers (incl. chatgpt.com, perplexity.ai), devices, countries, and the tap events below | Bots, the widget, calendar apps (they don't run JavaScript); visitors with blockers | Live |
| **Umami** (bots & feeds site) | AI crawlers and search bots on pages; every read of the feeds, tagged by client | People (on purpose) | **New: needs setup, below** |
| **Cloudflare Web Analytics** | Real-visitor speed (Core Web Vitals: LCP, INP, CLS) by page and device | Events | Live, not yet reviewed |
| **Repo logs** (`logs/`) | Every routine run, cost, accuracy, sources; `site-changes.csv` = chart markers | Traffic | Live |

### Tap events already sent to Umami (main site)
`nav`, `trailer`, `source`, `show_page`, `peacock` (show, area, night), `show_link`, `outbound`, `row_open`, `section_open`,
`seen` (section scrolled into view), `engaged` (time on page bucket), `calendar_add`, `past_toggle`, `view_switch`,
`widget_copy`, plus the show pages' own events. Brent's own visits are skipped after he opens `/me` once per browser.

### The bot + feed counter (`netlify/edge-functions/hits.js`)
- Runs on Netlify's edge for pages and feed files (not images, scripts or `version.txt`).
- People on pages: does nothing. Known AI/search/social bots on pages: sends a `bot` event (bot, kind, page).
- Feed files (`schedule.json`, `history.json`, `tonight.txt`, `llms.txt`, `weekly*.md`, `calendar.ics`, `sitemap.xml`,
  `robots.txt`): sends a `feed` event (file, client: widget / google-calendar / apple-calendar / outlook / script / browser / bot name).
- Never changes or delays the response, stores no IPs, and does nothing until `UMAMI_BOTS_ID` is set.
- Events go to a **separate Umami website** so people-counts on the main site stay clean. In that website, read **events**,
  not "visitors" (all events arrive from Netlify's servers, so its visitor count means nothing).

## Setup Brent does once (accounts and passwords stay his)
1. **Umami:** Settings → Websites → Add website. Name `Clubhouse Tonight · bots & feeds`, domain `clubhousetonight.com`.
   Copy its Website ID. (Umami's free plan allows a few websites.)
2. **Netlify:** Site configuration → Environment variables → add `UMAMI_BOTS_ID` = that ID (scope: Functions, all deploy
   contexts or Production). Then trigger a deploy (or wait for the next daily refresh). Counts start from that deploy.
3. **Looker Studio:** sign in with bunkrich@gmail.com, authorize it the first time, then build the report below.

## The Looker Studio report (v1)
Data sources, all free connectors:
- **Search Console → "Site Impression"** table (site totals) and **"URL Impression"** table (per page + query).
- **Google Sheet "Clubhouse Tonight · analytics"** with tabs filled weekly by the Sunday stats task: `umami_weekly`,
  `bots_feeds_weekly`, `web_vitals_weekly`, `ops_cost_weekly`, `site_changes` (a copy of `logs/site-changes.csv`).
  Until the task fills them, rows can be pasted by hand from each tool's export.

Pages:
1. **Overview:** clicks, impressions, CTR, position (28 days vs previous), people visits, AI referrals, bot reads, feed reads.
2. **Search:** clicks and impressions over time with `site_changes` markers; top queries; top pages; pages with high
   impressions and low CTR (the "rewrite this title" list).
3. **Pages:** per show page: search clicks, visits, Peacock taps.
4. **AI:** AI referrals by assistant; AI crawler reads by bot and page; `llms.txt` / `tonight.txt` reads.
5. **Feeds & widget:** reads per file and client per week.
6. **Speed:** LCP, INP, CLS by week, phone vs desktop.
7. **Ops & cost:** routine runs ok/partial/failed/missed, minutes, cost (measured rows only).

## Learning track: metric of the week
The Sunday stats task adds one "Metric of the week": what it means, our real number, what moves it, and one small experiment.
Each experiment gets a `site-changes.csv` row so its result shows on the charts. Suggested order: visits vs visitors vs
pageviews → referrers → impressions → CTR → average position → Core Web Vitals → events and funnels (home → show page →
Peacock tap) → returning visitors → bots vs people.
