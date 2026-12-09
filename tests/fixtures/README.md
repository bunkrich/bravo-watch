# Fixture days

Frozen copies of the site's data, used by the tests and by the parity script (`tests/parity/run.py`, PLAN 6.5).
Nothing here is ever published: `/tests/*` is blocked in `netlify.toml`.

| Folder | What it is |
|---|---|
| `dec5/` | Dec 5, 2026: Bravo's grid, TVmaze and the `data.js` from the morning the daily run missed 7 grid facts. Used by `test_reconcile.py` and `test_apply_grid.py`. Owned by `main`. |
| `day-dec08/` | Dec 8, 2026, exactly as the live site had it. Real data, nothing edited. |
| `day-dec08-late/` | `day-dec08` with five check dates moved one day, so the build runs between midnight and 6:00 AM. |
| `day-dec08-cases/` | `day-dec08` with test rows added: a quiet night, a `SKIPS` row, a `chk` tag, an early Peacock drop, a `"streaming"` row, a TBA time and a WWHL off week. |

Each `day-*` folder has a `parity.json` that says where the data came from, what was edited by hand (`synthetic`),
what it covers, and the frozen moments parity builds it at. A folder with a `base` holds only the files it changes.

The two edited days are made by `derive_days.py`. Run it to rebuild them; it stops if an edit no longer matches the real file.

A fixture never holds a log. The logs are append-only, so a parity copy always keeps `main`'s.
