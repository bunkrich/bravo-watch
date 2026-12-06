# Growth plan (updated Nov 29, 2026, late night)

**Goal:** be the fastest, most trusted answer to "when is it on, and when is it on Peacock?" for Bravo fans. Not an encyclopedia: no bios, recaps or wiki-style content.
**Side goal (Brent, Nov 29):** be the #1 search result and the most-cited source in AI answers for anyone looking up when/where Bravo shows air.
**Standard (Brent, Nov 29):** 100% accuracy at all times. Every fact needs a source; a blank beats a guess.

## Brent's decisions
- Nov 29: titles lead with fan names (RHONY, RHOSLC) · preview link (PR / deploy preview) before anything goes live · podcasts: no connections yet, start from research · weekly social post: undecided · calendar: ONE .ics with everything (incl. WWHL), door open to per-show feeds later · work goes through branches + PRs with clear descriptions
- Nov 29 (night): merged PRs #3, #4 and #5 after checking previews · daily task gets a fact-check step ("do what you need") · backfill current seasons with a note that the site is new (About page + llms.txt) · **day-of-week pages dropped** · .ics calendar and outreach move up · repeated "Watch on Peacock" buttons cleaned up (one gold button, play icons for older episodes) · **weekly DEEP dive** scheduled task that audits the site and finds far-out news
- Nov 29 (late): linking shows to IMDb/Wikidata/TMDB/TVmaze → **backlog**, not now
- Nov 29 (late): two new ideas → **become the "Bravo API"** (documented, CORS-enabled feeds + /developers page, credit link required) and **power Reddit weekly episode threads** (copy-paste /weekly.md for mods in exchange for a credit link). Built in PR #8.
- Nov 29 (late): "yes do it" → build the cast line (PR #6, merged by Brent) AND mock up the calendar feed
- Nov 29 (late, Gemini review): fix the missing WWHL guests "and make sure other things like this can't happen" (PR #7 + PR #9 + daily task) · shorten titles / remove crawler-visible "Refresh overdue" ("fix it how you see best") · add backup-alert, share-image and holiday-page ideas to the backlog · ET on show-page times + MAFS scope note ("make sure it looks good")

## Where things stand
| Item | Status |
|---|---|
| 1 · SEO show pages | ✅ Live (PR #3, 482df94) |
| 2a · Episode archive + "Season N So Far" | ✅ Live (PR #4, a2d531c) |
| 2b · Fact-checked backfill of current seasons + cleaner Peacock buttons | ✅ Live (PR #5, febe79c) |
| Daily task: fact-check step + history.json | ✅ Updated Nov 29 (daily-task.md) |
| Daily task: WWHL guest sources (Interbridge, LateNighter, Seat42F, TV Buzz Daily, Bravo) + TBA sweep / TBA_CHECK step | ✅ Live in the scheduled task Nov 29 (late) |
| Weekly deep dive (Sat 1:37 PM ET): independent 14-day audit, archive check, long-range news | ✅ Created Nov 29, first run Dec 5 (weekly-deep-dive.md) |
| WWHL guests Nov 29–Dec 3 | ✅ Live (commit 7348c38, shipped inside PR #9; PR #7 closed) |
| TBA safeguard (check.js), titles ≤62 chars, ET on show pages, "What's listed" scope note, Refresh-overdue text JS-only | ✅ Live (PR #9, 49db93d) |
| 2c · One cast line per show | ✅ Live (PR #6, e5222f6). Keeping it current: deep dive step waiting on Brent's OK |
| API · /developers + CORS + weekly Reddit Markdown | 🟡 PR #8 open, waiting on Brent's preview check |
| 3 · .ics calendar | 🟡 Mockup ready for Brent: Design canvas "Clubhouse Tonight calendar feed mockup" (https://claude.ai/artifact/NzyZEMjAdF3uNddb3e3FNq). Open question: Peacock drops in notes (recommended) or as 6 AM events. Build after his OK |
| 4 · Outreach | Not started (now includes pitching subreddit mods the /weekly.md files, and listing the API on public-API lists) |
| 5 · Measure | Not started |

Merge note: #6, #7's data and #9 are on main. PR #8 touches generated files too, so it may need main merged in + a rebuild before merging; the daily 6:13 AM run also edits data.js.

## PRs #7 + #9: Gemini review fixes (Nov 29, late)
- **#7:** WWHL guests for Nov 29–Dec 3, each from Interbridge + LateNighter (+ TV Buzz Daily for 3 nights), status `li`. Episode numbers 192–196 match Peacock's own pages (TV Buzz Daily runs one lower). Gemini's "Salley Carson" for Dec 3 wasn't found anywhere.
- **#9:** check.js fails the build if a WWHL night in the next 4 days has no guests or an episode in the next 7 nights has no time, unless `TBA_CHECK` in data.js is stamped today with 2+ sources searched; also validates guest rows. Show-page titles drop " · Clubhouse Tonight" (all ≤62 chars). "ET" on show-page times. "What's listed" note (Bravo-first only; MAFS, reruns, NBC News specials excluded) in the footer, About and llms.txt. "Refresh overdue" only added by JS when stale. Primetime WWHL rows no longer repeat the time.
- Gemini claims checked and rejected: "site is stale" (it read a cached copy), "duplicate hero cards" (the second is a hidden roll-forward card), "STT E1 missing" (added in PR #5), "only 2 pages indexed" (site: undercounts; give Google 2–4 weeks), "Southern Charm Dec 10 is 8 PM" (TV Insider only; Bravo's grid comes first).

## PR #8: free data feed (Nov 29)
- `/developers` (generated from `developers.tpl.html` by build.py): feeds, fields, status codes, quick start, terms (free, link back, cache ≥15 min), links to every weekly file.
- CORS `*` on schedule.json, history.json, tonight.txt, llms.txt, *.md. `.md` served as text/plain so browsers show it instead of downloading.
- `weekly.py` (run by showpages.run): `/weekly.md` + `/weekly-<slug>.md`, Sun–Sat TV week, data.js + history.json, † footnote for non-`ok` rows, Peacock links only when stored, superscript credit line. Rolls to the new week with the 6:13 AM Sunday build. Daily task unchanged.
- schedule.json gains `version: 1`, `docs`, and `status` per Bravo item (no existing field changed; widget unaffected).
- After merge: Reddit outreach to mods (r/BravoRealHousewives, r/belowdeck, city subs) via modmail, Brent as himself; add new files to site-guide.md.

## PR #6: cast line (live Nov 29, e5222f6)
- "Season N Cast" card on show pages + Quick Answer ("Who's in the RHOP Season 11 cast?") + `actor` in the TVSeries JSON-LD, from a sourced `CAST` map in data.js: RHONY S16, RHOSLC S7, RHOP S11, Below Deck S13, Southern Charm S12, STT S1, RHONJ S15, each from Bravo's official cast post (checked Nov 29).
- The card shows only when CAST.season = the show's current season, so an old cast never appears on a new season. check.js validates CAST. Field details in site-guide.md.
- Keeping it current: proposed weekly deep dive step (from Bravo cast pages, spelling checked on Bravo profiles) waiting on Brent's OK.

## Calendar mockup (Nov 29) — what it shows
- Subscribe card on the homepage: "Add to Apple Calendar" (webcal), "Add to Google Calendar", "Copy link for Outlook & others"; 3-step "How it works"; "To stop, delete the calendar."
- The week in a calendar list view, built from the real Nov 30–Dec 6 data: episodes at Bravo's time, overnight WWHL at its real time (e.g. 3:00 AM Mon, titled "WWHL #192 · Sunday night"), WWHL guests labelled "from TV listings" while status is `li`, "not announced yet" when there are none. Tweak: Peacock drops in the notes (default) or as separate 6 AM events.
- One opened event (RHONY S16 E12): notes with the full show name, Peacock date, "Peacock link appears once Peacock posts it", and the VEVENT behind it (stable UID `rhony-s16e12@clubhousetonight.com`, TZID America/New_York).
- Build notes: end time only from a confirmed runtime/Bravo grid slot; untimed episodes become all-day "time TBA" events; feed generated by build.py from data.js (CORS like the other feeds, no new trackers).

## What shipped Nov 29
- **Phase 1:** fan-name titles, answer line at the top of each show page (rolls forward, "On now" while airing), ~150-char meta descriptions that lead with the next air date + Peacock date, Quick Answers + FAQPage JSON-LD, footer `data-nosnippet` (Google had been using the homepage footer as its snippet), homepage description "Bravo TV shows tonight…", alternateName fix.
- **Phase 2a:** `history.py` archives aired episodes + WWHL nights on every build (never deletes); "Season N So Far" (newest 4 + drawer), "Earlier WWHL Guests", archived season in JSON-LD, /history.json in llms.txt.
- **Phase 2b:** 34 earlier episodes (RHONY S16 E1–10, RHOSLC S7 E1–9, RHOP S11 E1–6, Below Deck S13 E1–6, Southern Charm S12 E1), each checked against Peacock + TVmaze (+ Wikipedia/DirecTV); 36 Peacock links all confirmed; times only where confirmed per episode. Conflict caught: SC S12 E1 "Grey Area Gardens" (Peacock) vs "Before We Move On" (TVmaze), Peacock wins. Newest aired episode keeps the gold "Watch on Peacock"; older rows get a round play icon.
- **Phase 2c:** cast line (PR #6). **Gemini fixes:** WWHL guests + TBA safeguard (PR #9).

## Plan review notes (still true)
1. Google stopped showing FAQ rich results for all sites on May 7, 2026. Quick Answers are for readers, Bing and AI assistants.
2. Give Google 2–4 weeks before judging Phase 1. The site name showing as "clubhousetonight.com" can take longer. `site:` searches undercount; Search Console is the source of truth.
3. Links and mentions matter most for a new domain with 0 clicks, hence outreach moving up.
4. Reddit: most Bravo subs restrict self-promotion. Brent posts as himself, says it's his site, mostly answers questions. Pitch mods privately (modmail) rather than posting the files.

## Next phases (in order)
2c. ✅ Done (PR #6). Keep CAST current at each season start.
3. **.ics calendar**: one feed with everything incl. WWHL, stable UIDs, times only when confirmed. Build after Brent reacts to the mockup.
4. **Outreach**: research Bravo podcasts/newsletters/creators → ranked shortlist + pitch drafts Brent sends himself. Reddit: answer "when's it on" threads as himself; modmail pitch for /weekly.md.
5. **Measure** (toward the side goal): extend the Sunday "weekly stats" task with show-page impressions, page-1 queries and real visitors, plus a monthly AI-citation check (ask ChatGPT, Claude, Perplexity "what's on Bravo tonight / when is RHOSLC on" and log whether they cite the site). Track `feed_click` events on /developers.
Dropped: day-of-week pages (near-duplicate pages; the .ics covers the need better).

## Backlog (not scheduled)
- **Link shows to the standard TV databases (`sameAs`)** — added Nov 29. Each show page already outputs schema.org `TVSeries`/`TVEpisode` JSON-LD; add a `sameAs` array with the show's IMDb, Wikidata, TMDB and TVmaze URLs so Google and AI tools can tie the page to the right show. Look up IDs once via each show's Wikidata entry and keep a per-show ID map (in data.js or showpages.py), then rebuild. Optional: visible "More on IMDb · TVmaze" links on show pages. Small job, helps the AI-citation side goal.
  - Data rules: **TVmaze** (free API, CC BY-SA, attribution required) stays a *cross-check* only, never copied into schedule.json, because share-alike could carry over to our data. Its US schedule endpoint (`/schedule?country=US&date=`) could flag episodes the daily task missed. **IMDb**: link only (no free API, bulk data is non-commercial only, no scraping). **TheTVDB**: skip (paid licence for commercial use).
- Per-show calendar feeds (after the single feed ships).
- **Alert if the daily task fails** (Gemini review): a small scheduled check that pings Brent when main has no daily-refresh commit by ~7 AM ET. A blind auto-rebuild won't help, because check.js deliberately fails on stale data; that failure is the safety net, so the fix is a fast alert.
- **Weekly share image** (Gemini review): build.py renders a clean "This Week on Bravo" 9:16 + square image every Sunday (/this-week.png) for Stories/TikTok/Reddit with a small clubhousetonight.com credit. Pairs with outreach and /weekly.md.
- **Holiday skip page** (Gemini review): /holiday-schedule each Nov–Jan (Thanksgiving, Christmas, New Year's, Super Bowl Sunday skips) plus "Is [show] new tonight? No, back Tue Dec 1" lines on show pages. Big search spike in those weeks.
- **My Shows filter:** star shows, "My shows only" toggle, localStorage only (no cookies, no accounts).
- **Time zone switch** (ET/CT/MT/PT, auto-detected, clearly labelled). Maybe later; ET is now printed on show-page times.
- **/peacock and /premieres landing pages.**
- Considered and not adopted: listing Peacock-first shows' Bravo runs (MAFS) and NBC News specials; the "What's listed" note covers it.

## Findings before Phase 1 (Nov 29)
- "bravo tv shows tonight": ~#8 on Google, snippet was the homepage footer. Search Console Nov 25–27: 84 impressions, 0 clicks, avg position 12, all homepage. Show pages had ~240 visible words (now 350–480).
- Umami week 1: 119 visitors, ~45–50 data-center bots.
