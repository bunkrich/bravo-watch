#!/usr/bin/env python3
"""Replay the failure-alert decision (.github/heartbeat.py) against the real rows in the run logs.

For every row in logs/ops-log.csv and logs/deep-dive-log.csv from the last N days it finds the commit that put
that row in the log, then asks the alert script what it would have pinged at that moment, using only what was
true in that commit: the log as it stood, UPDATED in that commit's data.js, and the commit's date in New York.

Two cases, both printed:
  as pushed  the row was the newest row in its commit and the commit landed on the row's own date, so this is
             exactly what the Heartbeat workflow would have seen.
  row only   the row was written into the log later (a backfill), so there was no push to replay. The decision
             uses the row's own fields and assumes UPDATED was that day's date. Marked with an asterisk.

Nothing is sent anywhere. Usage:  python3 tests/replay_alert.py [--days 7] [--through YYYY-MM-DD]
"""
import argparse, csv, datetime as dt, importlib.util, io, os, subprocess, sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
_spec = importlib.util.spec_from_file_location("heartbeat", os.path.join(ROOT, ".github", "heartbeat.py"))
hb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hb)
NY = ZoneInfo("America/New_York")
LOGS = (("daily", "logs/ops-log.csv"), ("weekly", "logs/deep-dive-log.csv"))


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def show(commit, path):
    r = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=ROOT, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def cells(line):
    """A log line as a tuple of cells with trailing blanks dropped (columns added later pad old rows with blanks)."""
    row = next(csv.reader(io.StringIO(line)), [])
    while row and not row[-1].strip():
        row.pop()
    return tuple(row)


def old_rule(row):
    """The workflow's rule before P1: ok or partial = success, anything else = fail."""
    return "success" if (row.get("outcome") or "").strip() in ("ok", "partial") else "fail"


def replay(days, through, ref="HEAD"):
    out = []
    for kind, path in LOGS:
        lines = [l for l in show(ref, path).splitlines() if l.strip()]
        if len(lines) < 2:
            continue
        head = lines[0]
        commits = [l.split("\t") for l in git("log", "--first-parent", "--reverse", "--format=%H\t%ct\t%s", ref, "--", path).splitlines()]
        history = [(c, int(ts), subj, [l for l in show(c, path).splitlines() if l.strip()]) for c, ts, subj in commits]
        last = dt.date.fromisoformat(through) if through else max(dt.date.fromisoformat(l.split(",")[0]) for l in lines[1:])
        first = last - dt.timedelta(days=days - 1)
        for line in lines[1:]:
            row = hb.read_rows(head + "\n" + line + "\n")[-1]
            day = dt.date.fromisoformat(row["date"])
            if not first <= day <= last:
                continue
            want, found = cells(line), None
            for c, ts, subj, then in history:
                idx = next((i for i, l in enumerate(then[1:], 1) if cells(l) == want), None)
                if idx is not None:
                    found = (c, ts, subj, then, idx)
                    break
            rec = {"kind": kind, "date": row["date"], "started": row.get("started_et", ""), "outcome": row.get("outcome", ""),
                   "help": row.get("manual_help_needed", "") if kind == "daily" else "n/a", "old": old_rule(row)}
            if found:
                c, ts, subj, then, idx = found
                pushed_on = dt.datetime.fromtimestamp(ts, NY).date().isoformat()
                newest = idx == len(then) - 1
                rec.update(commit=c[:7], pushed_on=pushed_on)
                if newest and pushed_on == row["date"]:
                    updated = hb.read_updated(show(c, "data.js"))
                    verdict, why = hb.decide(kind, hb.read_rows("\n".join(then) + "\n"), pushed_on, updated)
                    rec.update(mode="as pushed", updated=updated, new=verdict, why=why)
                    out.append(rec)
                    continue
            verdict, why = hb.decide(kind, [row], row["date"], row["date"])
            rec.setdefault("commit", "none")
            rec.setdefault("pushed_on", "")
            rec.update(mode="row only*", updated=f"{row['date']} (assumed)", new=verdict, why=why)
            out.append(rec)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--through", help="last day to include (default: the newest row's date)")
    ap.add_argument("--ref", default="HEAD")
    a = ap.parse_args()
    recs = replay(a.days, a.through, a.ref)
    print("| Log | Row date | Started | Outcome | Help needed | Commit | Pushed (ET) | UPDATED then | Old rule | New rule | Why | Replay |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in recs:
        mark = lambda v: "✅ success" if v == "success" else "🚨 FAIL"
        print(f"| {r['kind']} | {r['date']} | {r['started'] or 'n/a'} | {r['outcome']} | {r['help']} | {r['commit']} | {r['pushed_on'] or 'n/a'} | "
              f"{r['updated']} | {mark(r['old'])} | {mark(r['new'])} | {r['why']} | {r['mode']} |")
    changed = sum(1 for r in recs if r["old"] != r["new"])
    print(f"\n{len(recs)} rows replayed; {sum(1 for r in recs if r['new']=='fail')} would alert under the new rule, "
          f"{sum(1 for r in recs if r['old']=='fail')} under the old one; {changed} changed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
