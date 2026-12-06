# Daily task: prefetch step (LIVE since Dec 4, 2026, 5:49 PM ET; re-applied 8:36 PM ET)

Brent approved it in chat on Dec 4 ("Yes"), and Claude applied it to the scheduled task "🤖 Bravo calendar daily refresh" (trig_01UvLGEcw4VQVe4NF2ZkX1sW). The first run using it is Sat Dec 5, 6:13 AM ET.

**Note (8:36 PM):** a second Claude session, which had read the task before the 5:49 PM edit, applied the same change again on Brent's "Yes do it". Its text replaced the 5:49 PM text. The rules are the same (prefetch first, bravo_grid.js only if it isn't usable, TVmaze as one listing only); only the wording differs (e.g. no "FALLBACK" label). The exact live text is in claude/daily-task.md.

Why: the morning prefetch (PR #34, merged Dec 4) read Bravo's grid on its first run (341 rows, 29 network premieres, 16 date tabs, Dec 3–18). The same morning, the daily task's own `bravo_grid.js` failed twice (`net::ERR_TUNNEL_CONNECTION_FAILED`).

## What changed in the live instructions
1. **Step 2:** "anything in prefetch/ or .github/" added to the never-change list.
2. **Step 2a:** PREFETCH FIRST. Read prefetch/status.json. If date_et is today and bravo_grid.ok is true, use prefetch/bravo-grid.json (premiere:true rows only) as Bravo's schedule (status ok, bravo_schedule), count it as 1 page, skip bravo_grid.js, and log "prefetch grid read_at …". Otherwise run bravo_grid.js as before.
3. **TVmaze file:** one backup listing and one WWHL guest source only. WWHL episode numbers run one lower and its WWHL times are placeholders, so never used. Bravo wins on disagreement (Dec 4 example: RHONJ S15 E1, TVmaze Dec 17 vs Bravo Jan 19).
4. **Step 2b:** the prefetch TVmaze file added to backup sources; manual_help_needed = yes only if the prefetch grid, bravo_grid.js and the backups all fail.
5. **Step 4:** prefetch TVmaze added to the WWHL guest sources (2-listing rule still applies).
6. **Step 10 notes:** say where Bravo's grid came from (prefetch, bravo_grid.js, or failed).

## Still to do
- Mirror the prefetch step in the weekly deep dive (needs Brent's OK; it changes a scheduled task).
- Check the Dec 5 ops-log row: notes should say "prefetch grid read_at …".

## First run evidence (Dec 4, 4:37 PM ET, manual)
- prefetch/run-log.csv: ok · bravo_grid ok, 341 rows, 29 premieres · TVmaze ok, 16/16 days, 18 Bravo rows, 5 WWHL rows · no errors.
- TVmaze has WWHL guest names for Dec 6–10 (the daily task found none in any source on Dec 2–4). They're one listing, so the 2-listing rule still applies.
