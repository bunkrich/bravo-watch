# Clubhouse Tonight — Design Guidelines

The rulebook for how the site looks and behaves. Every change to `template.html`, `showpages.py`, the widget or any new page follows this. If a change needs to break a rule, update this file in the same PR and say why.

**North star:** the fastest, calmest answer to "when is it on, and when is it on Peacock?" Liquid glass, lightweight, polished on the newest iPhone (Pro Max, 440 px) first, still fine on older devices.

---

## 1. Core principles

1. **One look per job.** The same kind of thing always looks the same, everywhere: same component, same label, same spot. No "first one is special, the rest are different." If two elements do the same job and look different, that's a bug.
2. **Answer first.** The top of every page answers the question in one line (next episode, time, Peacock day). Details come after.
3. **Quiet by default, one bright thing.** Most UI is glass and muted text. Brand color is for meaning (show color, Peacock gold), not decoration.
4. **No bloat.** No repeated buttons, no filler copy, no cookie banner, no ads, no new trackers.
5. **A blank beats a guess.** Never show a made-up time, title or link. If it's unknown, show nothing (or "not announced yet").
6. **Progressive enhancement.** Base CSS works everywhere. Newer CSS (oklch P3, scroll-driven animations, `:has()`, view transitions, `interpolate-size`) always sits behind `@supports`. Always respect `prefers-reduced-motion`.

---

## 2. Tokens (source of truth: `:root` in template.html)

| Token | Value | Use |
|---|---|---|
| `--bg` | `#07041a` | Page background |
| `--ink` | `#f7f3ff` | Primary text |
| `--mut` | `#b9aed6` | Secondary text, synopses |
| `--dim` | `#9488b5` | Tertiary text, fine print |
| `--line` / `--line2` | white 11% / 20% | Hairlines, card borders |
| `--glass` / `--glass2` | white 5.5% / 10% | Card fill / hover fill |
| `--bravo1→2` | `#4dc9ff → #a67aff` | Bravo view accent |
| `--pea1→2` | `#ffe000 → #ffa800` | Peacock (gold) |
| `--ok` / `--rep` / `--chk` | green / amber / pink | Source status: official / reported / sources disagree |
| `--sun` | `#ffd25a` | Air times only (warm yellow). Never a button or link color |
| `--r` | `22px` | Card radius |
| pills | `99px` | Every pill and button is fully rounded |
| `--ease` | `cubic-bezier(.2,.7,.2,1)` | All transitions |

**Show colors:** `SHOWS[show][1..2]` in data.js = [bright, deep], sampled from the show's current Bravo key art. Show pages are lit with `--c1/--c2`. Badges pick dark or white text, whichever has more contrast.

**Type:** `--font` (system / SF Pro) for text; `--num` (SF Pro Rounded) for times, countdowns and numbers. Body 16 px. Times are written `9:00 PM ET` (never "p.m.", never "TBA" for something that already aired).

---

## 3. Layout

- Content width `min(1200px, 100% − 2×edge)`, edge = `max(16px, 4vw)`, safe-area aware.
- Day cards: **1 column or a full 7-day strip**, never anything in between.
- In the 7-day strip (1440 px+), the day you opened **last** gets the one wider column (JS sets `data-wide`). Close it and the next most recent open day takes over. Never let CSS rule order pick the wide column.
- Cards are `.glass`: glass fill, 1 px `--line` border, 22 px radius, soft shadow.
- Spacing inside cards: 12–18 px (`--gap`).
- Check every change at **430 px (phone), 1180 px (iPad), 1920 px (desktop)** before a PR.

---

## 4. Components

### 4.1 Peacock actions (the rule Brent called out on Dec 3)
There are exactly three Peacock states. Each has one look, used everywhere:

| State | Component | Label | Where |
|---|---|---|---|
| **Coming** (not on Peacock yet) | neutral glass pill `.pk` | `Peacock · Fri 6 AM` | Any episode that hasn't dropped |
| **Watch now, the main action** | solid gold pill `.pk.live` | `▶ Watch on Peacock` | The single "Tonight / Next new episode" card on a show page; the open row on the homepage |
| **Watch now, in a list** | gold outline pill `.pk.pko` | `▶ Watch on Peacock` | Every aired episode in a list ("Season N So Far", drawers, WWHL nights) — **every row the same** |
| **Watch now, compact** | gold outline pill `.pk.pko.lpk` | `▶ Peacock` | Tight one-line layouts only: the homepage Weekly Lineup |

- Same label, same place in every row: under the title and synopsis, left-aligned.
- Every button gets an `aria-label` naming the episode ("Watch S12 E2 on Peacock").
- Only real Peacock links found on Peacock. Never build one. No link → no button.
- Retired everywhere (Dec 3): the round icon-only play button (`.pli`). It looked like a different feature and gave no label.

### 4.2 Buttons and pills
- Min height 34–36 px visible, **44 px tap target** (pad with `::after` if smaller). Space neighbors so the invisible targets meet but never overlap (pill rows sit 10 px apart; 14 px in the 7-day strip and the lineup).
- Inline text links (show names in the lineup, history) get the 44 px through vertical padding, so the line still wraps naturally. Links inside a sentence are exempt.
- Order inside an open row: line 1 = facts (time + source pill such as ✓ Confirmed / Listing); line 2 = actions, primary first on the left, then the text link.
- Hover/focus: outline pills fill with their gradient; neutral pills brighten the border. Always a visible `:focus-visible` state.

### 4.3 Status / source pills
`✓ Confirmed` (ok, green; Bravo or Peacock confirmed it) · `Listing` · `Reported` (amber) · `Unconfirmed` (pink, sources disagree). Same words on every page. Small, quiet, never louder than the episode title. Not shown on aired rows in archives.
- **Anything not confirmed shows its pill on the collapsed row**, next to the summary line, so a quick scan never reads a listing as Bravo's word. The open panel then doesn't repeat it (it shows only `✓ Confirmed`).
- WWHL keeps guest and airtime confidence apart: an unconfirmed guest pair reads `Guests: Listing`; an unconfirmed time reads `Listing`.

### 4.4 Rows and drawers
- Homepage rows: one `row()` builder; each row is a real `<button aria-expanded>` plus a panel.
- **History:** the button always has a visible label (`Past 7 days`, then `Back to tonight`, which also scrolls Tonight back into view). Icon-only only below 350 px.
- Long lists: newest 4 shown, the rest in a `<details class="drawer">` ("8 earlier episodes"). Drawer rows look identical to the visible ones.
- "On now" pulse uses the episode's runtime (default 60, WWHL 30).
- **Show pages: a list never repeats the next-up card.** The airing in the "Tonight / Next episode" card is hidden from the list below it (`data-key` on the row); the roll script brings it back once the card rolls on. The answer line plus the card is enough. (Brent, Dec 6)

### 4.5 Top bar and section jumps
- Sticky glass bar. On phones it hides on scroll down and returns on scroll up.
- Section jumps (This week / Lineup / Coming up / More) must land the heading **just below the bar, every time**: the page measures the real bar height (`--barH`), keeps the bar shown during the jump, and re-checks the landing spot when scrolling stops. Don't hard-code header heights.

---

## 5. Color rules

- **Gold = Peacock, and only Peacock.** Solid gold appears once per view (the main Watch action). Lists use the outline version.
- **Show color = identity.** Badges, show-page lighting, the "On now" dot. Not for generic buttons.
- **View accent** (Bravo blue-violet or Peacock gold) drives the switch, progress line and section icons.
- Text on color must pass WCAG AA (4.5:1 body, 3:1 large).
- No new glows. Glows are soft (`0 0 16px -4px`) and only on the one bright thing (the Bravo/Peacock switch thumb, the main Peacock action, the Tonight ring). Section icons, headings, the calendar button and the progress line don't glow.
- **Time color vs Peacock gold:** times are warm yellow `--sun`; Peacock actions are gold `--pea`. Don't use one for the other's job.

---

## 6. Motion

- Transitions 0.2–0.35 s on `--ease`. Nothing bounces.
- Scroll-driven reveals (cards rise in) and the progress line live behind `@supports (animation-timeline:view())`.
- `prefers-reduced-motion: reduce` turns off smooth scroll, reveals and pulses.
- Motion never moves the thing you're about to tap.

---

## 7. Copy

- Short, plain, fan-friendly. Lead with the fan name (RHONY, not "The Real Housewives of New York City") in titles. Show-page heroes: fan name big, full name underneath.
- Show pages: the next-episode card carries its own date and time (`Wed, Dec 9 · 8:00 PM ET`), then the title, then Peacock.
- Holiday page: nights still waiting on listings share one compact "Not listed yet" card per run of nights; nights with anything confirmed get a full card. Always chronological.
- Synopses in our own words, one or two lines.
- Numbers and times: `S12 E3`, `8:00 PM ET`, `Fri 6 AM`.
- No exclamation points in UI. No "click here."

---

## 8. Accessibility checklist (every PR)

- [ ] 44 px tap targets
- [ ] Visible focus on everything interactive
- [ ] `aria-label` on any button whose text doesn't name the episode/show
- [ ] Contrast AA
- [ ] Works with JavaScript off (prerendered HTML) and with reduced motion
- [ ] Failures say so: offline shows "Offline · saved <date>", an unsaved page offline gets the offline page (never the homepage under another address), a failed copy shows a selectable link
- [ ] Section jumps land correctly at 430 px

## 9. Before you ship

1. Does anything that does the same job look different? Fix it (rule 1.1).
2. Rebuild with `python3 build.py` (never hand-edit generated files).
3. Screenshot 430 / 1180 / 1920.
4. Open a PR; Brent checks the Netlify preview before merging.

*Last updated Dec 4, 2026 — UX audit pass: one wide day in the strip, collapsed source pills, 44 px targets, labeled History, quieter glows, show-page hero, compact holiday nights, honest offline states.*
