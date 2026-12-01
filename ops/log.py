"""Operating log for Clubhouse Tonight's AI runs (portfolio evidence, Brent's standard for automated projects).

Two records, one page:
  ops/runs.jsonl      one line per daily refresh run (written by the daily task)
  ops/accuracy.jsonl  one line per weekly deep dive: how much of the site it re-checked, how much was wrong,
                      and a right/wrong tally per source (written by the Saturday deep dive)
  ops/README.md       generated from both: run history (missed days filled in), site accuracy, source scorecard

Usage (run from the repo root, after build.py passes and before committing):
  python3 ops/log.py run --status ok|partial|failed [--errors N] [--needs "what needed Brent"] [--note "..."]
      ok = published with nothing left uncertain; partial = published but something couldn't be confirmed or a
      source was unreadable; failed = nothing published. --errors = how many check.js errors the run had to fix.
      Change counts are worked out automatically by comparing data.js with the last commit.
  python3 ops/log.py week --checked N --wrong N [--sources '{"Interbridge":[right,wrong], ...}'] [--note "..."]
      checked = facts the deep dive re-derived from scratch (dates, times, titles, episode numbers, guests, links);
      wrong = how many of those the site had wrong before the fix. --sources: for facts the site took from a
      non-Bravo source, how many that source got right and wrong once checked against Bravo/Peacock.
  python3 ops/log.py render      just rebuild ops/README.md

Never edit the .jsonl files by hand except to fix a mistaken line; never delete history from them.
"""
import argparse, datetime, json, os, subprocess, sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS, ACC, PAGE = (os.path.join(HERE, f) for f in ("runs.jsonl", "accuracy.jsonl", "README.md"))
NY = ZoneInfo("America/New_York")
ICON = {"ok": "✅", "partial": "🟡", "failed": "❌", "missed": "⚪"}

LOAD = r"""
const vm=require("vm"),src=require("fs").readFileSync(0,"utf8"),c={};vm.createContext(c);
try{vm.runInContext(src.replace(/^const /gm,"var "),c)}catch(e){console.log("null");process.exit(0)}
const W=c.WWHL||{};
console.log(JSON.stringify({ep:c.EPISODES||[],air:W.airings||{},gu:W.guests||{},radar:(c.RADAR||[]).map(r=>r[0]),
  prem:(c.PREMIERES||[]).map(p=>p.date+" "+p.title)}));
"""


def now():
    return datetime.datetime.now(NY)


def load(src):
    if not src:
        return None
    out = subprocess.run(["node", "-e", LOAD], input=src, capture_output=True, text=True).stdout.strip()
    return json.loads(out) if out and out != "null" else None


def counts():
    """What this run changed in data.js compared with the last commit."""
    try:
        old = subprocess.run(["git", "show", "HEAD:data.js"], capture_output=True, text=True).stdout
    except FileNotFoundError:
        old = ""
    a, b = load(old), load(open("data.js").read())
    if not a or not b:
        return {}
    k = lambda e: f"{e[2]}|{e[3].split(' · ')[0]}"
    A, B = {k(e): e for e in a["ep"]}, {k(e): e for e in b["ep"]}
    link = lambda e: len(e) > 7 and bool(e[7])
    return {
        "episodes_added": sum(1 for x in B if x not in A),
        "episodes_updated": sum(1 for x in B if x in A and A[x] != B[x]),
        "peacock_links_added": sum(1 for x in B if link(B[x]) and not (x in A and link(A[x]))),
        "wwhl_nights_added": sum(1 for n in b["air"] if n not in a["air"]),
        "wwhl_guests_added": sum(1 for n in b["gu"] if n not in a["gu"]),
        "premieres_added": len(set(b["prem"]) - set(a["prem"])),
        "radar_changed": len(set(a["radar"]) ^ set(b["radar"])),
    }


def read(path):
    if not os.path.exists(path):
        return []
    rows = []
    for i, line in enumerate(open(path), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except ValueError:
                sys.exit(f"{os.path.basename(path)} line {i} is not valid JSON; fix that line")
    return rows


def append(path, row):
    with open(path, "a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def pct(a, b):
    return f"{100 * a / b:.1f}%" if b else "–"


def cell(s):
    return str(s or "").replace("|", "/").replace("\n", " ")


def render():
    runs, weeks = read(RUNS), read(ACC)
    today = now().date()
    by_day = {}
    for r in runs:
        by_day.setdefault(r["date"], []).append(r)
    days = []
    if runs:
        d = datetime.date.fromisoformat(min(by_day))
        while d <= today:
            ds = d.isoformat()
            if ds in by_day:
                days += [(ds, r) for r in by_day[ds]]
            elif d < today:  # today isn't "missed" until it's over
                days.append((ds, {"date": ds, "status": "missed"}))
            d += datetime.timedelta(days=1)
    tally = {s: 0 for s in ICON}
    for _, r in days:
        tally[r["status"]] = tally.get(r["status"], 0) + 1
    scheduled = len({ds for ds, _ in days})
    good_days = len({ds for ds, r in days if r["status"] in ("ok", "partial")})

    checked = sum(w["checked"] for w in weeks)
    wrong = sum(w["wrong"] for w in weeks)
    src = {}
    for w in weeks:
        for name, (right, bad) in (w.get("sources") or {}).items():
            s = src.setdefault(name, [0, 0])
            s[0] += right
            s[1] += bad

    L = ["# Clubhouse Tonight · Operating Log", "",
         "An honest record of the AI that keeps [clubhousetonight.com](https://clubhousetonight.com) up to date: a daily refresh "
         "at 6:13 AM ET and an independent deep-dive fact-check every Saturday. Generated by `ops/log.py` from "
         "`runs.jsonl` and `accuracy.jsonl`; days with no run are shown as missed.", "",
         f"_Updated {now():%b %-d, %Y %-I:%M %p} ET_", "", "## At a glance", ""]
    if days:
        L.append(f"- **Daily refresh:** {good_days} of {scheduled} days published ({pct(good_days, scheduled)}) since "
                 f"{days[0][0]} · {ICON['ok']} {tally['ok']} ok · {ICON['partial']} {tally['partial']} partial · "
                 f"{ICON['failed']} {tally['failed']} failed · {ICON['missed']} {tally['missed']} missed")
        logged = [r for _, r in days if "errors" in r]
        if logged:
            L.append(f"- **Errors caught before publishing:** {sum(r['errors'] for r in logged)} across {len(logged)} logged runs "
                     "(check.js stopped the build until each was fixed)")
        L.append(f"- **Runs that needed Brent:** {sum(1 for _, r in days if r.get('needs'))}")
    else:
        L.append("- No runs logged yet.")
    if weeks:
        L.append(f"- **Accuracy (weekly audits):** {pct(checked - wrong, checked)} of {checked} re-checked facts were already "
                 f"correct · {wrong} fixed")
    L += ["", "## Daily runs (last 30 days)", "",
          "| Date | Run | Episodes +/~ | Peacock links | WWHL nights/guests | Errors caught | Needed Brent | Notes |",
          "|---|---|---|---|---|---|---|---|"]
    for ds, r in reversed(days[-30:]):
        c = r.get("counts") or {}
        n = lambda key: c.get(key, 0)
        L.append(f"| {ds} | {ICON.get(r['status'], '?')} {r['status']} | "
                 + (f"{n('episodes_added')}/{n('episodes_updated')} | {n('peacock_links_added')} | "
                    f"{n('wwhl_nights_added')}/{n('wwhl_guests_added')}" if c else "– | – | –")
                 + f" | {r.get('errors', '–') if r['status'] != 'missed' else '–'} | {cell(r.get('needs'))} | {cell(r.get('note'))} |")
    L += ["", "## Weekly accuracy audits", ""]
    if weeks:
        L += ["| Week of | Facts re-checked | Already correct | Fixed | Notes |", "|---|---|---|---|---|"]
        for w in reversed(weeks):
            L.append(f"| {w['date']} | {w['checked']} | {pct(w['checked'] - w['wrong'], w['checked'])} | {w['wrong']} | {cell(w.get('note'))} |")
    else:
        L.append("First audit runs Saturday, December 5, 2026.")
    L += ["", "## Source scorecard (all time)", "",
          "Facts the site first took from a source other than Bravo, graded once Bravo or Peacock confirmed them.", ""]
    if src:
        L += ["| Source | Facts graded | Right | Wrong | Track record |", "|---|---|---|---|---|"]
        for name, (right, bad) in sorted(src.items(), key=lambda kv: -(kv[1][0] + kv[1][1])):
            L.append(f"| {cell(name)} | {right + bad} | {right} | {bad} | {pct(right, right + bad)} |")
    else:
        L.append("No sources graded yet.")
    tmp = PAGE + ".tmp"
    open(tmp, "w").write("\n".join(L) + "\n")
    os.replace(tmp, PAGE)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--status", required=True, choices=["ok", "partial", "failed"])
    r.add_argument("--errors", type=int, default=0)
    r.add_argument("--needs", default="")
    r.add_argument("--note", default="")
    w = sub.add_parser("week")
    w.add_argument("--checked", type=int, required=True)
    w.add_argument("--wrong", type=int, required=True)
    w.add_argument("--sources", default="{}")
    w.add_argument("--note", default="")
    sub.add_parser("render")
    a = p.parse_args()
    t = now()
    if a.cmd == "run":
        row = {"date": t.date().isoformat(), "time": t.strftime("%H:%M"), "status": a.status, "errors": max(a.errors, 0)}
        if a.status != "failed":
            row["counts"] = counts()
        if a.needs: row["needs"] = a.needs
        if a.note: row["note"] = a.note
        append(RUNS, row)
    elif a.cmd == "week":
        if a.checked < 0 or not 0 <= a.wrong <= a.checked:
            sys.exit("--wrong must be between 0 and --checked")
        try:
            srcs = json.loads(a.sources)
            assert isinstance(srcs, dict)
            srcs = {k: [int(v[0]), int(v[1])] for k, v in srcs.items()}
            assert all(x >= 0 for v in srcs.values() for x in v)
        except Exception:
            sys.exit('--sources must look like {"Interbridge":[5,0],"TV Buzz Daily":[2,1]}')
        row = {"date": t.date().isoformat(), "checked": a.checked, "wrong": a.wrong, "sources": srcs}
        if a.note: row["note"] = a.note
        append(ACC, row)
    render()
    print("ops log updated: ops/README.md")


if __name__ == "__main__":
    main()
