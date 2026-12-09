#!/usr/bin/env python3
"""Failure-alert decision for the two Claude routines (Track P1, decision D-01).

The Heartbeat workflow runs this after every push that adds a row to logs/ops-log.csv (daily refresh) or
logs/deep-dive-log.csv (weekly deep dive). It reads the newest row and says which Healthchecks ping to send.
It never touches the network and never reads the clock: the workflow passes today's New York date in, so the
same code can be replayed against old rows (tests/replay_alert.py) and unit-tested (tests/test_heartbeat.py).

Daily refresh: a FAIL ping is sent only when
  1. the newest row's outcome is anything but ok or partial (failed, missed, blank, unreadable), or
  2. the newest row says manual_help_needed = yes, or
  3. UPDATED in data.js isn't today (New York date): the run is missing or shipped nothing.
"partial" never alerts on its own. A run that never pushes sends no ping at all; Healthchecks' own schedule
(6:13 AM ET + 75 minutes' grace) catches that.

Weekly deep dive: FAIL only when the newest row's outcome is anything but ok or partial. A missing Saturday run
is caught by Healthchecks' schedule for that check.

Usage (prints one line: "success<TAB>reason" or "fail<TAB>reason"; exit code is always 0 unless the arguments are wrong):
  python3 .github/heartbeat.py --kind daily  --log logs/ops-log.csv --data data.js --today 2026-12-08
  python3 .github/heartbeat.py --kind weekly --log logs/deep-dive-log.csv --today 2026-12-12
"""
import argparse, csv, io, re, sys

GOOD = ("ok", "partial")


def read_rows(text):
    """Log text -> list of dicts (header -> cell). Short rows are padded with blanks."""
    rows = list(csv.reader(io.StringIO(text)))
    rows = [r for r in rows if any(c.strip() for c in r)]
    if len(rows) < 2:
        return []
    head = [h.strip() for h in rows[0]]
    return [dict(zip(head, r + [""] * (len(head) - len(r)))) for r in rows[1:]]


def read_updated(data_js):
    """UPDATED = "YYYY-MM-DD" from data.js text ('' when it can't be found)."""
    m = re.search(r'^\s*(?:const|var|let)\s+UPDATED\s*=\s*"(\d{4}-\d{2}-\d{2})"', data_js or "", re.M)
    return m.group(1) if m else ""


def decide(kind, rows, today, updated=None):
    """-> ("success" | "fail", reason). kind is "daily" or "weekly"; rows come from read_rows()."""
    if kind not in ("daily", "weekly"):
        raise ValueError("kind must be daily or weekly")
    if not rows:
        return "fail", "the log has no rows (or could not be read)"
    row = rows[-1]
    outcome = (row.get("outcome") or "").strip().lower()
    date = (row.get("date") or "").strip() or "no date"
    if outcome not in GOOD:
        return "fail", f"newest row ({date}) has outcome={outcome or 'blank'}"
    if kind == "daily":
        if (row.get("manual_help_needed") or "").strip().lower() == "yes":
            return "fail", f"newest row ({date}) is {outcome} with manual_help_needed=yes"
        if (updated or "") != today:
            return "fail", f"UPDATED in data.js is {updated or 'unreadable'}, not today ({today}): the run is missing or shipped nothing"
    return "success", f"newest row ({date}) is {outcome}" + (", no help needed, UPDATED is today" if kind == "daily" else "")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--kind", required=True, choices=["daily", "weekly"])
    ap.add_argument("--log", required=True)
    ap.add_argument("--data", help="data.js (needed for --kind daily)")
    ap.add_argument("--today", required=True, help="today's date in America/New_York, YYYY-MM-DD")
    a = ap.parse_args(argv)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.today):
        ap.error("--today must be YYYY-MM-DD")
    try:
        with open(a.log, encoding="utf-8") as f:
            rows = read_rows(f.read())
    except (OSError, ValueError, csv.Error):
        rows = []
    updated = None
    if a.kind == "daily":
        try:
            with open(a.data or "data.js", encoding="utf-8") as f:
                updated = read_updated(f.read())
        except OSError:
            updated = ""
    verdict, reason = decide(a.kind, rows, a.today, updated)
    print(f"{verdict}\t{reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
