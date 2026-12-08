#!/usr/bin/env python3
"""Replay apply_grid.py against real mornings (Track P2 acceptance).

For each daily-refresh commit: take data.js and checked.json from the commit BEFORE it (the site as the run found it),
the grid the run used (prefetch/bravo-grid.json in the refresh commit), run apply_grid.py, then compare the grid-owned
facts (time, runtime, season/episode, title; WWHL number, airtime, runtime; which rows exist) with what the run
actually committed, for every night from that morning on. Needs a git history that reaches the commits.

Usage: python3 tests/replay_grid_apply.py [commit ...]      (default: the 7 mornings Dec 2-8, 2026)
Prints a markdown table per morning.
"""
import datetime as dt, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import apply_grid, reconcile  # noqa: E402

MORNINGS = ["b4cd822", "9691bb7", "d372a53", "935ab6e", "387c0b9", "15444bf", "e73a49c"]


def git(*a):
    r = subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def facts(data, today):
    out = {}
    for e in data["EPISODES"]:
        if e[0] < today or e[2] == "WWHL":
            continue
        s, ep, title = reconcile.parse_label(e[3])
        rt = e[8] if len(e) > 8 and e[8] else 60
        out[f"EP|{e[0]}|{e[2]}"] = {"time": e[1], "se": f"S{s} E{ep}" if s is not None else e[3], "title": reconcile.norm(title), "runtime": rt}
    for night, a in data["WWHL"].get("airings", {}).items():
        if night >= today:
            out[f"WWHL|{night}"] = {"number": a[0], "airtime": a[1], "runtime": a[3] if len(a) > 3 and a[3] else 30}
    return out


def compare(mine, theirs):
    rows = []
    for k in sorted(set(mine) | set(theirs)):
        a, b = mine.get(k), theirs.get(k)
        if a == b:
            continue
        if a is None:
            rows.append((k, "row only in the commit", "", json.dumps(b, ensure_ascii=False)))
        elif b is None:
            rows.append((k, "row only from the script", json.dumps(a, ensure_ascii=False), ""))
        else:
            for f in a:
                if a[f] != b.get(f):
                    rows.append((k, f, str(a[f]), str(b.get(f))))
    return rows


def replay(commit):
    subj = (git("log", "-1", "--format=%s", commit) or "").strip()
    when = (git("log", "-1", "--format=%cI", commit) or "").strip()
    grid_txt = git("show", f"{commit}:prefetch/bravo-grid.json")
    if not when:
        return {"commit": commit, "skip": "commit not in this clone's history"}
    now = dt.datetime.fromisoformat(when).astimezone(dt.timezone.utc)
    today = reconcile.read_date_et(now.isoformat())
    if not grid_txt:
        return {"commit": commit, "today": today, "subject": subj, "skip": "no prefetch/bravo-grid.json in that commit (the Action began Dec 4)"}
    tmp = tempfile.mkdtemp()
    data_p, log_p = os.path.join(tmp, "data.js"), os.path.join(tmp, "log.csv")
    with open(data_p, "w") as f:
        f.write(git("show", f"{commit}^:data.js"))
    checked = json.loads(git("show", f"{commit}^:checked.json") or "{}")
    grid = json.loads(grid_txt)
    results, _ = apply_grid.run(grid, data_p, checked, today, now)
    after = facts(reconcile.load_data(data_p), today)
    committed_p = os.path.join(tmp, "committed.js")
    with open(committed_p, "w") as f:
        f.write(git("show", f"{commit}:data.js"))
    theirs = facts(reconcile.load_data(committed_p), today)
    return {"commit": commit, "today": today, "subject": subj, "grid_read_at": grid.get("read_at"),
            "grid_age_h": round(apply_grid.grid_age_hours(grid, now), 1) if grid.get("read_at") else None,
            "results": results, "differences": compare(after, theirs)}


def main(argv):
    for c in (argv or MORNINGS):
        r = replay(c)
        print(f"\n### {r.get('today', '?')} · {c} · {r.get('subject', '')[:90]}")
        if "skip" in r:
            print(f"Skipped: {r['skip']}")
            continue
        print(f"Grid read {r['grid_read_at']} ({r['grid_age_h']} h before the commit)\n")
        print("| item | kind | result | reason |\n|---|---|---|---|")
        for x in r["results"]:
            print(f"| {x['item']} | {x['kind']} | {x['result']} | {x['reason'][:110]} |")
        if r["differences"]:
            print("\nScript vs committed (grid-owned fields only):\n\n| key | field | script | committed |\n|---|---|---|---|")
            for d in r["differences"]:
                print("| " + " | ".join(s.replace("|", "/")[:120] for s in d) + " |")
        else:
            print("\nScript result matches the committed grid-owned facts exactly.")


if __name__ == "__main__":
    main(sys.argv[1:])
