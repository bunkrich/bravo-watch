# Clubhouse Extras build note

## 2026-12-08 · Phase 1 foundation: one data layer for Extras (draft PR)
- **Shipped:** `data/extras/` (franchises, seasons, episodes, sources, plus hand-owned `editorial/` files for start-here, holiday, iconic, trips and the RHOBH S1 cards), JSON Schemas for every file, `scripts/extras/migrate.py` (prototype → unified format, with a report), `scripts/extras/validate.py` (schemas + cross-file rules, stdlib only), `scripts/extras/bundle.py` (per-page joins), and a new CI workflow `.github/workflows/extras.yml`. `extras/make.py` now fills the Christmas page (picks, the full list, FAQ + JSON-LD), the hub (stat tiles, tool stats, iconic rail) and the watch guide's franchise array from that data, and writes `extras/data/trips.json` from `editorial/trips.json`.
- **Same pages, new source:** the Christmas page, the watch guide and `trips.json` come out byte-identical to what's live. The hub changed only two apostrophes ("Who’s Been Naughty…" now matches the Christmas page). Accessibility fixes from the axe scan: light-mode caption grey #76767c → #6a6a70 (4.14 → about 5:1), the logo link got a name, the Christmas picks got a hidden heading. Axe now finds zero issues on the hub and the Christmas page at 375 and 1280 px, light and dark.
- **Data counts:** 13 franchises, 121 seasons, 2,222 episodes counted (46 episode records so far), 29 holiday episodes (8 picks, 8 franchises), 14 iconic flags (9 confirmed, 5 unconfirmed ideas hidden), 166 trips (143 confirmed, 23 title-only), 194 stops, 47 card facts (38 confirmed, 6 inferred, 2 cast_claim, 1 conflict), 119 sources. Migration report: 0 unmapped values.
- **Decisions where the spec was silent or out of date:**
  - The Christmas page stays as Brent approved it on Dec 7 (B-05: no planner, no advent calendar, picks first). The super prompt's 1b planner was written a day earlier, so the later decision wins. 1b here means rendering the shipped page from the new data, not redesigning it.
  - 1c (nav, footer, sitemap, redirect) is already live from v1 (the "More" section link, five sitemap entries, the /real-housewives-christmas-episodes/ 301), and D-06 moves the main nav link to v2 Phase 4. So no PR 1c.
  - The migration reads the v1.1 prototype from git (commit 8a386fc, plus 65feae5 for the 29 air dates). Those files are newer than the `extras-handoff/raw/` files the spec names, which were never added to the repo.
  - Peacock links live in the editorial files (holiday, cards), not in the script-owned `episodes/*.json`, so the weekly TVmaze refresh can never wipe a hand-copied link.
  - Peacock rule: a "Watch on Peacock" button shows only when the link is exact and was checked within 30 days. Today's 8 were checked Dec 7, so a rebuild after Jan 6 hides them until someone rechecks (and `make.py --check` fails in CI to flag it).
  - New holiday word `sort_of_christmas` for RHONY S13E13 (Brent's Dec 6 call).
  - Trip episode ids are checked against `seasons.json` episode counts, because `episodes/*.json` holds only the 46 episodes the pages use until the weekly TVmaze pull (Phase 2). TVmaze is blocked from this session's network.
  - Design tokens and components stay in `extras/ui/` as they are. v2 Phase D (PR #57) is setting the one design system, so no visual redesign here.
- **Not checked:** real iPhone Safari, VoiceOver/NVDA, Lighthouse (it isn't set up for /extras/ pages yet). Chromium only.
- **Needs Brent:** see the PR's 💜 list (hiding `/data/extras/` and `/scripts/` on the live site needs a netlify.toml change; a one-line CLAUDE.md pointer to `data/extras/`).

## 2026-12-06 · v1.1 fixes from the Gemini audit
- **Facts fixed:** removed 5 trips that came from punny episode titles but were parties at home (RHONY S16 "Havana Fights", RHONJ S14 "Trouble in Tulum", RHOC S20 "Lei It on Me", RHONY S14 "Connecticut-ing the Dots", RHOD S4 "Remember the Alamo"): now 166 trips, 37 countries (143 confirmed, unchanged). RHOBH S1: Brandi and Dana removed as Friends (both debuted S2; Faye Resnick is the only named friend, per Wikipedia); Lisa and Adrienne added to Ep 9 and Ep 17, Camille to Ep 13. RHOP: three original Housewives are full-time in S11 (Bravo cast page). D.C. streams on Peacock (Peacock show page). Christmas: RHONY S11E17 blurb fixed (cabaret started in S10), S10E9 blurb now says the arrest is a cliffhanger tease, "LuAnn" spelling.
- **Holiday checks closed:** BH S12E12 confirmed (Bravo: Diana's holiday party aired that night), "Being checked" badge removed. NY S13E13 "Ho Ho Holidays" added as #29 with its own "Sort-of Christmas" label (Brent, Dec 6): Bravo's synopsis is Luann's music video shoot after her E12 holiday song, aired Aug 2021, no holiday party. List is now 29 episodes. DC S1 stays off (the State Dinner crash, not a Christmas episode).
- **Bugs fixed:** finish date was off (one watch night at 1 night/week showed 6 days out); "Airing now" now flips to "Between seasons" by itself after each season's end date; hub banner has post-Christmas copy for Dec 26-Jan 1; Christmas list now shows the longer blurbs; the holiday toggle is now honestly labeled "Skip New Year's"; no "Try the Iconic 8" when already on Iconic 8; static list matches JS; Trip Atlas deep links clear a saved season filter; "1 trips" plurals; busiest-year ties; pin outline color reads the real background; confirmed trips with an unverified stop say "this stop unverified"; 3 Bravo source links cleaned (index%2ephp removed).
- **Gemini claims checked and rejected:** "Producers Cut" title stays as is (matches TVmaze); NY S13E13 is not a holiday episode.

## v2 backlog (deferred from the Gemini audit, do in the rebuild)
- Trip pins: RHOA S6 Mexico pinned inland near Merida (should be Riviera Maya coast); RHONY S9 Mexico pinned only at Tequila (stayed Puerto Vallarta/Punta Mita area); RHONY S6 Montana pinned at Missoula airport; RHOC S6 "Shameless in Seattle" may be Vicki's solo trip, not a cast trip (check).
- Missing trips: RHOBH S1 Las Vegas (E3) and New York (E5-6), RHOC S18 London, RHONY S15 Puerto Rico, RHONY S16 Moskito Island (BVI), RHUGT S5, plus RHODubai, RHORI and RHODC (Atlas covers 10 of 13 franchises).
- One country-counting rule (overseas territories vs Hong Kong/China) and say it on the page.
- Trip "year" is the season premiere year, chart says first-air year: store the trip episode's air year.
- 7 confirmed trips have an unverified stop (rhony-4-027, rhoa-6-061, rhoa-7-063, rhoc-13-095, rhop-5-132, rhop-9-136, rhugt-3-169): verify the stops.
- CSS light-dark() has no fallback (needs Safari 17.5+); add a fallback for older iPhones.
- Keyboard access for the map pins and the watch-guide timeline rows (tabindex, role, keydown).
- Iconic cards should link to the exact episode, not just the playlist.
- RHOBH S1 cards are JS-only: prerender them for SEO like the Christmas list.
- Add /extras/ to sitemap.xml and the main nav/footer (Brent decides).
- Move Extras facts that go stale (airing status, cast counts, streaming homes) onto the weekly refresh.

## 2026-12-06 · v1 prototype (branch extras-v1)
- **Shipped:** /extras/ hub, /extras/watch/ (watch guide), /extras/watch/christmas/ (Christmas playlist + full holiday guide, no advent calendar), /extras/trips/ (Trip Atlas), /extras/episodes/rhobh/season-1/ (17 episode cards). One shared design system in extras/ui/ (Apple-style glass, follows the phone's light/dark with a toggle).
- **Data counts:** 2,222 episodes / 121 seasons / 13 franchises (watch guide); 28 holiday episodes, 8 iconic; 171 trips (143 confirmed, 27 title-only, 1 unconfirmed), 199 pins, no home pins; RHOBH S1: 17 episodes, 47 facts.
- **Decisions where the spec was silent:**
  - Map is our own SVG (Natural Earth shapes, public domain), no Leaflet, no tile provider, so no account or key is needed and nothing third-party loads. Real tiles can come in the rebuild.
  - Removed 4 RHOBH S1 facts that rested only on the IPFS Wikipedia mirror (spec rule: no copies or mirrors). The mirror is gone from every source list.
  - Unverified trips are hidden by default behind "+ Unverified".
  - RHOBH S12E12 "Beverly Hills Blackout" stays on the holiday list with a "Being checked" badge until the Christmas-party opening is confirmed.
  - Pages are static HTML built by extras/make.py; the daily build.py never touches them and they never touch data.js.
- **Not checked:** real iPhone Safari (tested in Chromium at 430/1180/1920, light and dark); VoiceOver; Lighthouse. Per-trip pages, franchise pages, /extras/iconic/, the weekly TVmaze refresh and schemas are rebuild-phase work.
- **Needs Brent:** whether to add an "Extras" link to the main site's nav/footer; the 3 holiday episodes still to confirm (NY S13E13, DC S1 White House party, BH S12E12).
