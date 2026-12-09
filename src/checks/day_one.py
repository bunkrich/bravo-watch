"""Known failures on day one (R-11).

When the size and title checks first walked every folder (Phase 1), a few v1 Extras pages were already over. They
are listed here, with what was measured and the phase that fixes each, so the checks can be switched on now without
hiding anything. The checks still fail when:
  - a listed page gets worse than the number recorded here;
  - any page that is not listed goes over;
  - a listed page passes again but is still on the list (take it off, so the list only ever shrinks);
  - the site goes live (src/stage.json) while this list is not empty.

Adding a row here, or raising a number, loosens a check, so it needs Brent's yes (PLAN 2.1.8). Removing a row or
lowering a number never does.

Changes since day one:
  - Dec 9, 2026: the two N01 rows were measured again, with Brent's yes (DECISIONS D-21). main's Extras Phase 2 added an
    "Iconic" link to the Extras menu and footer, which made both pages a little heavier: RHOBH season 1 from 15,174
    to 15,201 and Trip Atlas from 12,613 to 12,633. The 12,000 limit did not change.
  - Dec 9, 2026: the Watch guide's title row came off. main shortened that title to 62 characters.
"""
MEASURED = "2026-12-09"   # sizes are bytes after gzip -9; titles are characters after decoding entities

KNOWN = [
    # rule, file, measured, limit, fixed in, what it is
    ("N01", "extras/episodes/rhobh/season-1/index.html", 15_201, 12_000, "Phase 4", "RHOBH season 1 guide: page over the 12,000 budget"),
    ("N01", "extras/trips/index.html", 12_633, 12_000, "Phase 4", "Trip Atlas: page over the 12,000 budget (its inline script moves out)"),
    ("N02", "extras/index.html", 76, 62, "Phase 4", "Extras hub: title over 62 characters"),
    ("N02", "extras/watch/christmas/index.html", 63, 62, "Phase 4", "Christmas playlist: title over 62 characters"),
    ("N02", "extras/episodes/rhobh/season-1/index.html", 63, 62, "Phase 4", "RHOBH season 1 guide: title over 62 characters"),
]
