# Clubhouse Tonight — Audit & Change Log

## 2026-12-03 (late night) · Morning prefetch GitHub Action (PR #34, waiting on Brent's merge)
Brent asked if I needed anything to search the web better, then said "Build it, log it." Root problem from the ops log: the daily task's page reads keep failing (WebFetch PROVENANCE_REQUIRED, auto-mode refusals, Bravo's JS-only date tabs), and its shell has no internet, so `bravo_grid.js` can't run there.
- **PR #34 (`prefetch-action`):** `.github/workflows/prefetch.yml` runs at 9:20 UTC (4:20 AM EST / 5:20 AM EDT) plus a manual button. It runs `bravo_grid.js --all` in GitHub's open network and pulls TVmaze's US schedule filtered to Bravo for 16 days (`.github/prefetch.py`). Output in `prefetch/`: `bravo-grid.json`, `tvmaze-bravo.json`, `status.json` (what to trust today) and `run-log.csv` (honest log: ok/partial/failed, rows read, rows changed, errors, needs_brent). Never edits data.js; always exits 0. Commits use `[skip netlify]`, so no deploy. `/prefetch/*` and `/.github/*` 404 on the live site; build.py skips both folders.
- **Rights:** TVmaze's API is CC BY-SA 4.0 (credit with a link is enough). Credit added to the homepage footer and About page. TVmaze stays a cross-check source; Bravo still wins.
- **Tested:** failure path (no network here) logs `failed` cleanly and exits 0; mocked success/partial path gives correct rows, Bravo-only filter, change counts (a repeat run shows 0). build.py passes; footer checked at 430/1180/1920. Netlify preview + checks green, mergeable.
- **Not done:** the merge was blocked by the auto-mode check (Destructive or Unwanted Actions), so Brent merges #34 on GitHub. The live GitHub run is untested until then: after the merge, run Actions → Morning prefetch → Run workflow and check `prefetch/run-log.csv`. Risk: bravotv.com may block GitHub's servers; if so, the log shows bravo_grid failed and TVmaze still lands.
- **Next:** add a step 0 to the daily task's saved instructions: read `prefetch/status.json`; if it's from today and bravo_grid.ok is true, use `prefetch/bravo-grid.json` as Bravo's grid (cite bravotv.com/schedule); use `tvmaze-bravo.json` only for cross-checks and WWHL guest hints. Do this only after #34 is merged and one run has worked.

## 2026-11-30 (evening) · ChatGPT audit #3: verified, fixed and merged (PRs #11 → #14)
Brent pasted ChatGPT's Nov 30 audit (summary + full report) and said fix everything before more features. Each claim was checked first. **All four PRs merged Nov 30; live build df9e38b5f1bd confirmed on clubhousetonight.com.**
- **Verified on Bravo (grid + Daily Dish, Nov 30):** Southern Charm S12E5 Thu Dec 10 8 PM (network premiere); WWHL E201 Thu Dec 10 9 PM and E202 Mon Dec 14 3 AM; E197 Mon Dec 7 3:31 AM, 29 min; RHOP S11E10 Dec 13 8–9:30 PM (90 min); Nov 29 WWHL guests on Bravo's E192 page; RHOSLC reunion vote article dated Oct 30; Below Deck S13 premiere Oct 12 8 PM. history.py claims confirmed in code ({} accepted, non-atomic write).
- **PR #11 (`audit-data-fixes-nov30`, merged):** all of the above in data.js + Premiere History (Below Deck S13, STT).
- **PR #12 (`audit-logic-fixes-nov30-v2`, merged):** show pages answer tonight / next broadcast / next Peacock drop separately (Sunday-night "Not tonight → Dec 7" bug gone; time-travel tested Sun 7 PM, 9:40 PM, Mon 5:59/6:01 AM). Untimed premieres never "On now". WWHL FAQ gives the exact time; listed-only guests labelled "from TV listings". Drawer contrast. widget.js TV day from NY date+hour (DST-safe) and overnight weekday ("Wed 3:30"). Brent must re-copy the widget script.
- **PR #13 (`audit-build-safety-nov30`, merged):** staged build + validate.py bundle check; history.py guards (missing/empty/malformed/duplicate archive fails, no loss, atomic write, separate WWHL `gst`); no Chrome + no saved render fails, stale render flagged; check.js catches deleted episodes (numbering gaps, weekly GRID nights through LISTED_THROUGH, new `SKIPS` list), wrong-night WWHL, non-Peacock links; AFTERSHOWS `pkurl`. 10 failure tests in throwaway copies all fail with the tree untouched.
- **Merge conflict before merging:** main had moved ("Tidy Peacock lineup rows and show-page header", d07f409). Merged main into each branch in order (no force-push), hand-merged one `showpages.py` overlap (kept the new `<span class="slot">` header + the "aired tonight" fallback), rebuilt, re-ran the time-travel and failure tests.
- **PR #14 (`peacock-links-nov30`, merged):** Peacock links opened on peacocktv.com and matched by title + S/E: RHOP S11 E6–8, Southern Charm S12 E2–3 (E6 + SC E2 archive-only, added to history.json), RHONY After Show = Peacock's "The Real Housewives of NYC After Show Podcast" page (episodes labelled RHONY S16 E05+) → `AFTERSHOWS.pkurl`.
- **Still open:** stale branch `audit-logic-fixes-nov30` (never merged; force-push and branch delete both blocked from Claude). Brent can delete it on GitHub.
- **Changed judgment:** the Nov 26 "no staging directory" call is reversed. The no-Chrome cache fallback made failed builds look successful.
- **Daily task impact:** a skipped weekly night (e.g. Christmas) now needs a `SKIPS` entry; the error message says what to add. First daily run with the new checks: Dec 1, 6:13 AM.
- Not adopted yet (feature/backlog): permanent show pages through hiatus, mobile first-screen re-layout, changelog page, calendar feeds, growth plan.

## 2026-11-29 (late night) · Gemini review: verified, WWHL guests (PR #7), TBA safeguard + fixes (PR #9), daily task
Brent pasted Gemini's site audit (ChatGPT out of credits). Every claim was checked against the repo, the built pages and the web first.
- **Real finds:** (1) all 5 WWHL guest lineups Nov 29–Dec 3 missing; root cause: the daily task only checked Bravo + Seat42F, and Bravo's pages were unreadable that morning. (2) "Refresh overdue" text sat in the static HTML (hidden by CSS), so raw-text crawlers could read it. (3) Show-page titles up to 90 chars. (4) No visible note on why MAFS isn't listed. (5) No "ET" on show-page times.
- **Rejected:** "site stale, Nov 27 as Tonight" (Gemini read a cached copy; build said Nov 29), "duplicate hero cards" (2nd is the `hidden` roll-forward card), "STT E1 missing" (added in PR #5), "only 2 pages indexed" (site: undercounts; site is 4 days old), "Southern Charm Dec 10 at 8 PM" (TV Insider only; waits for Bravo's grid), "Salley Carson on Dec 3" (no source found; all say Austen Kroll).
- **PR #7 (`wwhl-guests-nov29`, 3226913):** guests for Nov 29–Dec 3 from Interbridge + LateNighter (+ TV Buzz Daily for 3 nights), status `li`; Interbridge + LateNighter added to SOURCES. Episode numbers stay 192–196: Peacock's own pages (Nov 1 = 177, Nov 4 = 180, Nov 8 = 182) match; TV Buzz Daily is one lower. Direct push to main was blocked by the auto-mode check, so it went through a PR.
- **PR #9 (`site-fixes-nov29`, b53628c, builds on #7):** check.js TBA rule: build fails if a WWHL night in the next 4 days has no guests or an episode in the next 7 nights has no time, unless `TBA_CHECK` (new in data.js) is stamped today with 2+ sources; guest rows validated, guests on a night not in WWHL.airings flagged. Tested: missing guests + old stamp fails; orphan guest night fails; current data passes. Show-page titles drop " · Clubhouse Tonight" (all ≤62 chars; WWHL = "WWHL Guests Tonight: Watch What Happens Live Schedule"). "ET" on show-page hero times and Peacock lines. "What's listed:" note (Bravo-first only; Peacock-first shows like MAFS, reruns and NBC News specials not included) in the homepage footer, About and llms.txt. "Refresh overdue" set by JS only when stale. Primetime WWHL rows say "Watch What Happens Live" instead of repeating the time. Screenshots at 430 px: homepage, footer, RHOSLC, WWHL.
- **Daily task updated** (live, copy in daily-task.md): guest sources (Bravo, Interbridge, LateNighter, Seat42F, TV Buzz Daily) checked daily for every night in the next 7 days without guests; 2-listing rule; Peacock numbering; new step 5 TBA sweep + TBA_CHECK stamp. The weekly deep dive prompt was not changed.
- **Merge order:** #7 first (data only; tonight's WWHL airs 3 AM), then #9. #6 and #8 conflict with #9 only in generated files (HTML pages, version.txt, schedule.json, prerendered.json); resolve by merging main into the branch and re-running build.py.
- Growth plan backlog: daily-task failure alert, weekly share image, holiday skip page, My Shows filter, time zone switch, /peacock + /premieres.

## 2026-11-29 (late night, cont.) · Cast line (PR #6) + calendar feed mockup
Brent: "yes do it" (to "calendar feed (mockup first) or cast line?"), done as both.
- **PR #6 (branch `cast-lines`, b0693c1):** "Season N Cast" card on show pages, a Quick Answer ("Who's in the RHOP Season 11 cast?") and `actor` in the TVSeries JSON-LD. New `CAST` map in data.js: RHONY S16, RHOSLC S7, RHOP S11, Below Deck S13, Southern Charm S12, STT S1, RHONJ S15, each from Bravo's official cast post, checked Nov 29. The card shows only when CAST.season = the show's current season, so an old cast never shows on a new season.
  - check.js validates CAST: show in FULL, integer season, names non-empty and unique, roles name listed people, https source, checked date valid and not in the future. Negative test: all 4 planted errors caught.
  - **Spelling catch:** RHONJ friend Vanessa Barrera. Bravo's cast announcement says "Barerra", her Bravo profile says "Barrera"; the profile wins (comment in data.js).
  - Deploy preview ready, CI green, mergeable. Waiting on Brent.
  - Heads-up: PRs #6, #7 (WWHL guests, other session) and #8 (/developers, other session) all touch generated files (index.html, version.txt, rhop.html…), so whichever merges second/third needs a merge of main + rebuild. Source edits don't overlap (#6 adds CAST at the end of data.js, #7 edits WWHL.guests).
- **Weekly deep dive update denied:** adding a "keep CAST current from Bravo's cast pages" step to the deep dive prompt was blocked by the auto-mode check. Not worked around; asked Brent.
- **Calendar feed mockup** — Design canvas "Clubhouse Tonight calendar feed mockup" (https://claude.ai/artifact/NzyZEMjAdF3uNddb3e3FNq), 3 clickable phone screens using this week's real data:
  1. Subscribe card on the homepage (Apple / Google / copy link, 3 steps, "to stop, delete the calendar").
  2. The week Nov 30–Dec 6 in a calendar list view: overnight WWHL at its real time ("WWHL #192 · Sunday night" at 3:00 AM Mon), WWHL guests from PR #7 marked "from TV listings" (status `li`). Tweak: Peacock drops in the notes (default) or as 6 AM events.
  3. One opened event (RHONY S16 E12) with its notes and the VEVENT behind it (stable UID, TZID America/New_York).
  Waiting on Brent's reactions before building.

## 2026-11-29 (late night) · Cleaner Peacock buttons, PR #5 merged, weekly deep dive
Brent (with a desktop screenshot of /rhony): "the 'watch on peacock' is repetitive, can we clean that up. merge merge" and "yes do a weekly DEEP dive and that can find the upcoming far out news!"
- **Buttons:** the newest aired episode keeps the gold "▶ Watch on Peacock"; every older row (season list, recent episodes, WWHL nights) gets a 34 px round play icon on the right (`.pli`, same look as the homepage), with an aria-label like "Watch S16 E10 on Peacock". Titles top-aligned with dates (icon overhangs 6 px). Play-icon taps count as Peacock clicks in Umami. Checked at 440 px and 1200 px.
- **Merged PR #5** (febe79c, includes the backfill + buttons). Netlify production deploy ready. The 6:40 AM PR check-in was deleted (nothing left to watch).
- **New scheduled task** "Clubhouse Tonight weekly deep dive" (trig_01GVwYtPUZPNHSCH8EFZ42fm), Saturdays 1:37 PM ET, cloud, automatic approval, push report. Independent 14-day audit re-derived from Bravo, archive check (history.json links/titles for the last 21 days, new-season backfill), long-range news into PREMIERES/RADAR. Copy in weekly-deep-dive.md.

## 2026-11-29 (night) · Merged #3 + #4, daily task fact-check step, fact-checked backfill (PR #5)
Brent: "LOVE IT … we want to maintain 100% accuracy at all times", "merge!", "do what you need" (daily task), "yes, let's back fill current, but make note somewhere … that we are new", drop day-of-week pages. New side goal: #1 search + most AI-cited for when/where shows air.

- **Merged** PR #3 (482df94) and PR #4 (a2d531c). Netlify production deploy ready (16 redirect rules incl. /history.py).
- **Daily task updated** (live instructions in daily-task.md): 100%-accuracy line, new step 5 fact-check pass, history.json in the commit step, never hand-edit history.json.
- **PR #5 (branch `season-backfill`)**: 34 earlier episodes added to history.json. RHONY S16 E1–10, RHOSLC S7 E1–9, RHOP S11 E1–6, Below Deck S13 E1–6, Southern Charm S12 E1.
  - Two sources per row: Peacock episode pages (titles + links) and TVmaze (air dates + titles), plus Wikipedia (RHOP, Below Deck) and DirecTV (RHOP E6). Premiere times from Bravo Daily Dish posts.
  - 36 Peacock links, each confirmed by a search result or by opening the page; automated check that every link's season/episode matches its row; every air date falls on the show's Bravo night. RHOP E6: no episode link found, uses the season link.
  - Times blank unless confirmed for that episode (premieres only); aired episodes with no time show just the date. JSON-LD uses a date-only startDate for them.
  - **Conflict caught:** Southern Charm S12 E1 = "Grey Area Gardens" (Peacock) vs "Before We Move On" (TVmaze, seriesreminder). Peacock's description matches the aired premiere → Peacock title, status chk, logged in history.json sources.
  - Existing archive re-checked: RHOSLC E11 + Below Deck E7 gain verified Peacock links; RHONY E11 li → ok; WWHL Nov 15–19 guests confirmed by Seat42F + Peacock, episode numbers 187–191 added; STT E1 confirmed by Peacock + Bravo.
  - About page + llms.txt: "launched November 2026" + how earlier episodes were added.
  - Page depth: show pages 350–480 words (were ~290).
- Not done: data.js rows for RHOSLC E11 / BD E7 still lack the Peacock link (homepage "Past 7 days" view); left for the daily task / weekly deep dive.

## 2026-11-29 (evening) · Phase 1 review + ship, Phase 2 archive (PRs #3, #4)
Brent asked to ship Phase 1 after checking it was our best work and the plan still made sense, then start Phase 2.

### Phase 1 review (PR #3, branch `seo-show-pages`, commit cc522c0)
The saved patch applied cleanly to main (8568d06). Built, then reviewed every generated title, description, answer line and FAQ. Found and fixed:
- **Google snippet root cause:** the homepage footer `#covered` ("Show schedules: …") was the only text naming the shows, so Google used it as the snippet for "bravo tv shows tonight". Footers (homepage + show pages) and the show nav are now `data-nosnippet`.
- RHONJ premiere (no time yet) read "Tue, Jan 19 at **TBA** ET" in the answer, description and FAQ → "time TBA"; card shows "time TBA"; premieres say "Season premiere".
- Meta descriptions were 170–217 characters and said "reunion news" on every page → ~150, answer first.
- WWHL answer line was static → rolls forward like the other shows. All answer lines say "On now" while airing and "No new episode listed yet" if every listed airing has ended.
- FAQ answers say "Season 11, Episode 8 ("Surprise Surprise")" instead of "S11 E8". "Season 11" no longer wraps. alternateName = "ClubhouseTonight".
- Checks: build passes, scripts + JSON-LD parse, screenshots at 440/320 px, time-travel tests.

### Phase 2a (PR #4, branch `episode-archive`, commit d8346e1)
- `history.py` + `history.json`: every build archives aired episodes + WWHL nights; never deletes; keyed by show + season/episode; empty fields never wipe filled ones.
- Backfilled from 13 earlier versions of data.js in git: 9 episodes + 5 WWHL guest nights (MAFS excluded).
- "Season N So Far" (newest 4 + drawer), Peacock gap line, outline buttons for older episodes, "Earlier WWHL Guests", archived season in JSON-LD, llms.txt link, /history.py hidden, README diagram.
- Checks: idempotent builds, simulated next-day build, simulated row drops, drawer stress test.

## 2026-11-27 · Logo, widget and Peacock polish (commit b93891a)
Brent asked for: one uniform gradient through the TV antenna, a cleaner widget, no repeated 6 AM in Peacock, and smaller play buttons.
- **Icon:** one `userSpaceOnUse` gradient shared by the antenna and the screen. Softer play mark. Regenerated icon-192/512; apple-touch-icon is now full-bleed (iOS rounds it).
- **Widget (widget.js):** fixed-width time column + show-coloured code pills; **Peacock mode has no time column**; notes after the episode title trimmed; "Guests TBA" dimmed; date beside each day label; fills the widget using a height budget. Brent has to re-copy the code from /widget, because Scriptable doesn't auto-update the script.
- **Site, Peacock view:** "Next 7 Days" shows "6:00 AM · date" once in each day header; Weekly Peacock Drops dropped its time column.
- **Play buttons (.pli):** 32 → 26 px, gold outline, fills gold on hover/focus; 44 px tap target kept via ::after.
- Rule going forward: Peacock drops are always 6 AM, so don't print the time per row anywhere.

## 2026-11-26 (late morning) · ChatGPT review #2, verified and fixed (commit 1f3efb1)
ChatGPT confirmed every schedule item for Nov 26–Dec 2, all nine WWHL airings, and the Wife Swap (Dec 30, 9 PM) and RHONJ (Jan 19, time TBA) premieres. Each finding was checked against the code and Bravo's grid before fixing, then re-tested (time travel, DST, no-Chrome build, emptied schedule, 320–440 px, interactions).

### Fixed
- **Midnight bug (High):** the site, show pages and widget now use a **TV day that rolls over at 6 AM**.
- **Runtimes (High):** optional runtime field (EPISODES 9th, WWHL 4th, default 60/30) drives "On now" and show-page roll-forward.
- **Build could publish empty sections without Chrome (High):** now reuses the last good render (`prerendered.json`).
- Show pages roll forward through every airing; check.js: emptied week fails unless `QUIET_THROUGH`; validates premiere dates, WWHL episode numbers, runtimes, radar dates.
- RHONY After Show Peacock drop (`pk:true`); RHONJ "time TBA"; refresh keeps focus; badge contrast; version reload hardening; JSON-LD fixes; accessibility fixes.

### Not changed (judgment calls)
- Full staging directory for build outputs (a failed build already stops the daily task before commit). *(Reversed Nov 30, PR #13.)*
- Badge gradients can't hit 4.5:1 at every pixel; badges are decorative and the show name is always printed next to them.

## 2026-11-26 (morning) · Claude QA pass #2
Fixed (commit 53ae3c1): dead links to missing show pages, hidden next episode on show pages, 320 px overflow, no-JS episode details, Home Screen installs stuck on old builds.
Data notes: RHOP S11 reunion entry is a placeholder ("Nothing announced yet", no source).

## 2026-11-26 · Review of ChatGPT's site audit #1
- **WWHL times were invented** ("~11 PM" every night). Now `WWHL.airings` with Bravo's exact times.
- **Married at First Sight** left off (already fully on Peacock = not new).
- Show pages roll forward after airing; check.js requires 7 nights; prerender only replaces index.html on success; RHONJ countdown date-only; stale banner after 2 days; CSP form-action.
- Found by Claude: **Southern Charm Dec 3 is 8 PM**, plus new episode titles from Bravo.
- Not adopted: NBC's *Heal* special (out of scope). ChatGPT's PRs #1/#2 superseded and can be closed.
