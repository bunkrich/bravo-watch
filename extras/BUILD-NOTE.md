# Clubhouse Extras build note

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
