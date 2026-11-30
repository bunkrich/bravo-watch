"""Episode archive (history.json).

data.js only keeps the last 8 days of aired episodes, so every build copies aired rows into history.json
and never deletes them. Show pages read it for their "Season N So Far" list and WWHL's past guests.
history.json is committed with the build output. It is data, not a generated page: to fix a mistake in an
archived row, edit history.json directly (a row still in data.js is simply refreshed from data.js).

Format (one row per line so diffs stay readable):
  episodes: EPISODES rows exactly as in data.js [date, time, show, "S E · title · note", status, synopsis,
            peacock, peacockEpisodeUrl, runtime]
  wwhl:     {"<viewing night>": {"ep": 192, "at": "YYYY-MM-DD HH:MM", "guests": "A & B", "st": "ok"}}
"""
import json, re

PATH = "history.json"
ABOUT = ("Every Bravo episode and WWHL night Clubhouse Tonight has listed, kept after it leaves the 7-day schedule. "
         "Times are Eastern. Built by build.py from data.js; https://clubhousetonight.com")


def key(row):
    """Show + season/episode, so a corrected air date replaces the old row instead of adding a second one."""
    m = re.match(r"S(\d+) E(\d+(?:[–-]\d+)?)", row[3])
    return f"{row[2]}|S{m.group(1)}E{m.group(2)}" if m else f"{row[2]}|{row[0]}"


def merge_row(old, new):
    """Newer data wins, but an empty field never wipes one that was already filled in."""
    out = list(old)
    for i, v in enumerate(new):
        if i >= len(out):
            out.append(v)
        elif v not in (None, ""):
            out[i] = v
    while len(out) > 5 and out[-1] in (None, ""):
        out.pop()
    return out


def load():
    try:
        h = json.load(open(PATH))
    except FileNotFoundError:
        h = {}
    return {"about": ABOUT, "episodes": h.get("episodes", []), "wwhl": h.get("wwhl", {})}


def dump(h):
    """Stable, line-per-row JSON so the daily commit only shows the rows that changed."""
    j = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    eps = ",\n".join(j(r) for r in h["episodes"])
    ww = ",\n".join(f"{j(k)}:{j(h['wwhl'][k])}" for k in sorted(h["wwhl"]))
    return f'{{"about":{j(h["about"])},\n"episodes":[\n{eps}\n],\n"wwhl":{{\n{ww}\n}}}}\n'


def add(h, c, before):
    """Fold the aired rows of one data.js (dict from showpages.load) into archive h. before = first TV day not yet aired."""
    rows = {key(r): r for r in h["episodes"]}
    for r in c.get("EPISODES", []):
        if r[0] < before:
            k = key(r)
            rows[k] = merge_row(rows.get(k, []), r)
    h["episodes"] = sorted(rows.values(), key=lambda r: (r[0], r[1] or "", r[2]))
    w = c.get("WWHL", {})
    for night, a in (w.get("airings") or {}).items():  # only Bravo's real airtimes (no invented default times)
        if night < before:
            n = h["wwhl"].setdefault(night, {})
            n.update({"ep": a[0], "at": a[1], "st": a[2]})
            if len(a) > 3 and a[3]:
                n["mins"] = a[3]
    for night, g in (w.get("guests") or {}).items():
        if night < before and g and g[0]:
            n = h["wwhl"].setdefault(night, {})
            n["guests"] = g[0]
            n.setdefault("st", g[1])
    return h


def update(c, today):
    """Called by showpages.run on every build. Returns the archive (with today's data.js folded in)."""
    h = add(load(), c, today)
    out = dump(h)
    try:
        same = open(PATH).read() == out
    except FileNotFoundError:
        same = False
    if not same:
        open(PATH, "w").write(out)
    return h
