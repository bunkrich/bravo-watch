"""Weekly "Extras data refresh" (SPEC section 7). Run by .github/workflows/extras-refresh.yml: only GitHub Actions
has open internet, and TVmaze's API is the only automated pull.

  python3 scripts/extras/refresh.py run [--data DIR] [--fixtures DIR] [--today YYYY-MM-DD] [--summary FILE]
      Pull TVmaze seasons and episodes for the 13 franchises and rewrite ONLY the script-owned files:
      franchises.json status fields (tvmazeId when empty, statusLabel, nextPremiere), seasons.json, episodes/*.json.
      Editorial files are never opened for writing. Writes nothing when no franchise could be read (outcome failed).
  python3 scripts/extras/refresh.py log --summary FILE [--pr URL] [--log FILE]
      Append the run's row to logs/extras-log.csv (append-only), after a "missed" row for each week with no row.

Rules it keeps
  - Never raises a confidence: a refreshed fact keeps the lower of its old and new confidence. Only a hand edit promotes.
  - Never shrinks: a season or episode that TVmaze no longer lists stays in the data and counts as a conflict.
  - Counts a season once its premiere date has passed; unannounced future seasons never make a run partial.
  - New seasons get the usual 60-minute slot and 43-minute streaming estimate; existing seasons keep theirs.
  - outcome: ok = every franchise read and the validator passed; partial = some franchises unread or validator
    errors; failed = nothing written.
"""
import argparse
import csv
import datetime
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bundle  # noqa: E402
import common  # noqa: E402
import validate  # noqa: E402

API = "https://api.tvmaze.com"
UA = "clubhouse-extras-refresh/1.0 (GitHub Actions; weekly)"
NEW_SLOT, NEW_STREAM = 60, 43
RANK = {c: i for i, c in enumerate(common.CONFIDENCE)}  # lower index = stronger
ST_CONF = {"ok": "confirmed", "li": "listed", "rep": "unconfirmed", "chk": "unconfirmed"}  # schedule status -> confidence
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


class Fetcher:
    """GET a TVmaze API path. With fixtures, read <dir>/<path with / ? = & replaced by _>.json instead."""

    def __init__(self, fixtures=None):
        self.fixtures = fixtures
        self.calls = 0

    def get(self, path):
        if self.fixtures:
            name = re.sub(r"[/?=&]+", "_", path.strip("/")) + ".json"
            p = os.path.join(self.fixtures, name)
            if not os.path.exists(p):
                raise urllib.error.HTTPError(path, 404, "no fixture", None, None)
            with open(p, encoding="utf-8") as f:
                return json.load(f)
        for attempt in range(4):
            if self.calls:
                time.sleep(0.6)  # TVmaze allows about 20 calls per 10 seconds
            self.calls += 1
            req = urllib.request.Request(API + path, headers={"User-Agent": UA, "Accept": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    return json.load(r)
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 3:
                    time.sleep(5 * (attempt + 1))
                    continue
                raise
        raise RuntimeError("unreachable")


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def weaker(a, b):
    return a if RANK[a] >= RANK[b] else b


def find_id(fetch, fr):
    """TVmaze id for a franchise with none yet: accept singlesearch only on an exact name match on Bravo or Peacock."""
    q = urllib.request.quote(fr["name"])
    try:
        show = fetch.get(f"/singlesearch/shows?q={q}")
    except urllib.error.HTTPError:
        return None, f"{fr['abbr']}: no TVmaze show found by name; add tvmazeId by hand"
    nets = " ".join(filter(None, [(show.get("network") or {}).get("name"), (show.get("webChannel") or {}).get("name")]))
    if norm(show.get("name", "")) == norm(fr["name"]) and re.search(r"bravo|peacock", nets, re.I):
        return show["id"], None
    return None, f"{fr['abbr']}: TVmaze's best match ({show.get('name')}, id {show.get('id')}) isn't an exact match; confirm tvmazeId by hand"


def pull(fetch, fid):
    seasons = {s["number"]: s for s in fetch.get(f"/shows/{fid}/seasons")}
    eps = [e for e in fetch.get(f"/shows/{fid}/episodes") if e.get("number") is not None and e.get("season") is not None]
    return seasons, eps


def build_franchise(key, tv_seasons, tv_eps, old_seasons, old_eps, today):
    """New season and episode records for one franchise, plus what changed. Pure function (tested)."""
    t = today.isoformat()
    by_season = {}
    for e in tv_eps:
        by_season.setdefault(e["season"], []).append(e)
    seasons, eps, notes = [], [], {"conflicts": []}
    old_s = {s["season"]: s for s in old_seasons}
    for n in sorted(by_season):
        rows = sorted(by_season[n], key=lambda e: e["number"])
        info = tv_seasons.get(n, {})
        dates = sorted(e["airdate"] for e in rows if e.get("airdate"))
        premiere = dates[0] if dates else info.get("premiereDate")
        if not premiere or premiere > t:
            continue  # not premiered yet: unannounced or future, never counted
        last = dates[-1] if dates else None
        finale = info.get("endDate") or last
        order = info.get("episodeOrder") or 0
        partial = (finale is None or finale > t or any(not e.get("airdate") or e["airdate"] > t for e in rows)
                   or (order and len(rows) < order))
        o = old_s.get(n, {})
        seasons.append({"franchise": key, "season": n, "year": int(premiere[:4]), "premiere": premiere, "finale": finale,
                        "episodeCount": len(rows), "slotMin": o.get("slotMin", NEW_SLOT), "streamMinEst": o.get("streamMinEst", NEW_STREAM),
                        "partial": bool(partial), "source": "tvmaze"})
        for e in rows:
            eps.append({"id": common.ep_id(key, n, e["number"]), "franchise": key, "season": n, "number": e["number"],
                        "title": (e.get("name") or f"Episode {e['number']}").strip(), "aired": e.get("airdate") or None,
                        "type": "reunion" if re.search(r"\breunion\b", e.get("name") or "", re.I) else "episode",
                        "runtimeMin": e.get("runtime") or None, "tvmazeUrl": e.get("url") if (e.get("url") or "").startswith("https://www.tvmaze.com/") else None})
    got_s = {s["season"] for s in seasons}
    for n, o in old_s.items():  # never shrink
        if n not in got_s:
            seasons.append(o)
            notes["conflicts"].append(f"{key} S{n}: in our data, not on TVmaze (kept)")
    seasons.sort(key=lambda s: s["season"])
    got_e = {e["id"] for e in eps}
    for e in old_eps:
        if e["id"] not in got_e:
            eps.append(e)
            notes["conflicts"].append(f"{e['id']}: in our data, not on TVmaze (kept)")
    eps.sort(key=lambda e: (e["season"], e["number"]))
    return seasons, eps, notes


def peacock_links(data_dir):
    """Every exact Peacock link in the editorial files (holiday and cards), as (where, checked)."""
    out = []
    hol = json.load(open(os.path.join(data_dir, "editorial", "holiday.json"), encoding="utf-8"))
    for r in hol["episodes"]:
        if r.get("peacock") and r["peacock"].get("exact"):
            out.append((r["episodeId"], r["peacock"]["checked"]))
    cdir = os.path.join(data_dir, "editorial", "cards")
    for name in sorted(os.listdir(cdir)):
        doc = json.load(open(os.path.join(cdir, name), encoding="utf-8"))
        for c in doc["episodes"]:
            p = c.get("peacock")
            if isinstance(p, dict) and p.get("exact"):
                out.append((c["episodeId"], p["checked"]))
    return out


def editorial_refs(data_dir):
    ids = []
    ed = os.path.join(data_dir, "editorial")
    ids += [r["episodeId"] for r in json.load(open(os.path.join(ed, "holiday.json"), encoding="utf-8"))["episodes"]]
    ids += [x["episodeId"] for x in json.load(open(os.path.join(ed, "iconic.json"), encoding="utf-8"))["iconic"] if x["episodeId"]]
    for name in sorted(os.listdir(os.path.join(ed, "cards"))):
        ids += [c["episodeId"] for c in json.load(open(os.path.join(ed, "cards", name), encoding="utf-8"))["episodes"]]
    return ids


def open_conflicts(data_dir):
    """Facts recorded as conflict in the editorial data (both values shown on the site until someone settles them)."""
    n = 0

    def walk(x):
        nonlocal n
        if isinstance(x, dict):
            if x.get("confidence") == "conflict":
                n += 1
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    for root, _, files in os.walk(os.path.join(data_dir, "editorial")):
        for name in files:
            if name.endswith(".json"):
                walk(json.load(open(os.path.join(root, name), encoding="utf-8")))
    return n


def status_label(old, seasons, nxt, today):
    airing = [s for s in seasons if s["partial"] and s["premiere"] <= today.isoformat()]
    if airing:
        return f"Airing now (S{airing[-1]['season']})"
    if nxt and nxt.get("season"):
        d = datetime.date.fromisoformat(nxt["date"])
        return f"Season {nxt['season']} premieres {MONTHS[d.month - 1]} {d.day}, {d.year}"
    if old.startswith("Airing now") or re.match(r"Season \d+ premieres", old):
        return "Between seasons"
    return old  # hand-written labels (ended, cast announced) stay


def next_premiere(old, nxt, today):
    if not nxt:
        return old if old and str(old.get("value", "")) >= today.isoformat() else None
    conf = ST_CONF.get(nxt.get("status"), "unconfirmed")
    if old and old.get("value") == nxt["date"]:
        conf = weaker(conf, old["confidence"])  # never raise
    return {"value": nxt["date"], "sources": ["ct-schedule"], "checked": today.isoformat(), "confidence": conf}


def run(data_dir, fetch, today, premieres=None):
    """Refresh data_dir in place. Returns the summary dict (the log row's numbers plus `changed`)."""
    load = lambda *p: json.load(open(os.path.join(data_dir, *p), encoding="utf-8"))
    fdoc, sdoc = load("franchises.json"), load("seasons.json")
    before = {p: open(os.path.join(data_dir, p), encoding="utf-8").read() for p in owned_files(data_dir)}
    if premieres is None:
        premieres = bundle.schedule_premieres(today)
    old_eps = {}
    for name in sorted(os.listdir(os.path.join(data_dir, "episodes"))):
        for e in load("episodes", name)["episodes"]:
            old_eps.setdefault(e["franchise"], []).append(e)
    needs, conflicts, read = [], [], 0
    new_seasons, new_eps = [], {}
    for fr in fdoc["franchises"]:
        k = fr["key"]
        olds = [s for s in sdoc["seasons"] if s["franchise"] == k]
        try:
            if not fr["tvmazeId"]:
                fid, why = find_id(fetch, fr)
                if why:
                    needs.append(why)
                if not fid:
                    raise LookupError(why)
                fr["tvmazeId"] = fid
            tv_s, tv_e = pull(fetch, fr["tvmazeId"])
        except Exception as ex:  # one franchise failing never stops the others
            if not isinstance(ex, LookupError):
                needs.append(f"{fr['abbr']}: TVmaze read failed ({ex})")
            new_seasons += olds
            new_eps[k] = old_eps.get(k, [])
            continue
        read += 1
        seasons, eps, notes = build_franchise(k, tv_s, tv_e, olds, old_eps.get(k, []), today)
        conflicts += notes["conflicts"]
        nxt = premieres.get(k)
        if nxt and nxt.get("season") in tv_s and tv_s[nxt["season"]].get("premiereDate") not in (None, nxt["date"]):
            conflicts.append(f"{k} S{nxt['season']}: schedule says {nxt['date']}, TVmaze says {tv_s[nxt['season']]['premiereDate']}")
        fr["statusLabel"] = status_label(fr["statusLabel"], seasons, nxt, today)
        fr["nextPremiere"] = next_premiere(fr["nextPremiere"], nxt, today)
        new_seasons += seasons
        new_eps[k] = eps
    old_keys = {(s["franchise"], s["season"]): s for s in sdoc["seasons"]}
    new_keys = {(s["franchise"], s["season"]): s for s in new_seasons}
    old_ids = {e["id"] for v in old_eps.values() for e in v}
    new_ids = {e["id"] for v in new_eps.values() for e in v}
    summary = {
        "outcome": "failed" if read == 0 else "ok",
        "franchises_checked": read,
        "seasons_added": len(set(new_keys) - set(old_keys)),
        "episodes_added": len(new_ids - old_ids),
        "counts_changed": sum(1 for k, s in new_keys.items() if k in old_keys and old_keys[k]["episodeCount"] != s["episodeCount"]),
        "partial_cleared": sum(1 for k, s in new_keys.items() if k in old_keys and old_keys[k]["partial"] and not s["partial"]),
        "stale_peacock_links": sum(1 for _, c in peacock_links(data_dir) if (today - datetime.date.fromisoformat(c)).days > bundle.PEACOCK_FRESH_DAYS),
        "broken_refs": sum(1 for i in editorial_refs(data_dir) if i not in new_ids),
        "conflicts_found": len(conflicts),
        "conflicts_open": open_conflicts(data_dir),
        "conflicts": conflicts,
        "validation_errors": 0,
        "needs_brent": needs,
        "changed": False,
    }
    if read == 0:
        summary["needs_brent"] = needs or ["no franchise could be read from TVmaze"]
        return summary
    order = list(dict.fromkeys([s["franchise"] for s in sdoc["seasons"]] + common.FRANCHISES))  # keep the file's order: small diffs
    sdoc["seasons"] = sorted(new_seasons, key=lambda s: (order.index(s["franchise"]), s["season"]))
    common_save(fdoc, data_dir, "franchises.json")
    common_save(sdoc, data_dir, "seasons.json")
    about = "Script-owned: written by the weekly Extras data refresh from TVmaze (CC BY-SA 4.0). Never edit by hand."
    for k, eps in new_eps.items():
        if eps or os.path.exists(os.path.join(data_dir, "episodes", f"{k}.json")):
            common_save({"about": about, "episodes": eps}, data_dir, "episodes", f"{k}.json")
    errs, _, _ = validate.validate(data_dir)
    summary["validation_errors"] = len(errs)
    summary["errors"] = errs[:20]
    if errs:
        summary["needs_brent"].append(f"{len(errs)} validation error(s), first: {errs[0]}")
    if read < len(fdoc["franchises"]) or errs:
        summary["outcome"] = "partial"
    after = {p: open(os.path.join(data_dir, p), encoding="utf-8").read() for p in owned_files(data_dir)}
    summary["changed"] = before != after
    return summary


def owned_files(data_dir):
    return ["franchises.json", "seasons.json"] + [f"episodes/{n}" for n in sorted(os.listdir(os.path.join(data_dir, "episodes")))]


def common_save(obj, data_dir, *parts):
    p = os.path.join(data_dir, *parts)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(common.dumps(obj))


def now_et():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("America/New_York"))
    except Exception:  # pragma: no cover
        return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5)))


def log_rows_to_add(rows, summary, pr, run_at):
    """The rows to append: a 'missed' row per week with no row since the last one, then this run's row."""
    out = []
    last = max((r["run_at"][:10] for r in rows if r.get("run_at")), default=None)
    day = datetime.date.fromisoformat(run_at[:10])
    if last:
        d = datetime.date.fromisoformat(last) + datetime.timedelta(days=7)
        while (day - d).days > 1:  # more than a week and a day since the last row
            out.append({c: "" for c in bundle.LOG_COLUMNS} | {"run_at": f"{d.isoformat()}T00:00", "outcome": "missed",
                                                             "needs_brent": "No refresh row for this week"})
            d += datetime.timedelta(days=7)
    row = {c: summary.get(c, "") for c in bundle.LOG_COLUMNS}
    row.update({"run_at": run_at, "needs_brent": "; ".join(summary.get("needs_brent") or []), "pr": pr or ""})
    out.append(row)
    return out


def append_log(path, summary, pr=None, run_at=None):
    rows = bundle.log_rows(path)
    add = log_rows_to_add(rows, summary, pr, run_at or now_et().isoformat(timespec="minutes"))
    new_file = not os.path.exists(path) or os.path.getsize(path) == 0
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=bundle.LOG_COLUMNS, lineterminator="\n")
    if new_file:
        w.writeheader()
    for r in add:
        w.writerow(r)
    with open(path, "a", encoding="utf-8", newline="") as f:
        f.write(buf.getvalue())
    return add


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--data", default=common.DATA)
    r.add_argument("--fixtures")
    r.add_argument("--today")
    r.add_argument("--summary")
    lg = sub.add_parser("log")
    lg.add_argument("--summary", required=True)
    lg.add_argument("--pr", default="")
    lg.add_argument("--log", default=bundle.LOG)
    a = ap.parse_args(argv)
    if a.cmd == "run":
        today = datetime.date.fromisoformat(a.today) if a.today else now_et().date()
        try:
            s = run(a.data, Fetcher(a.fixtures), today)
        except Exception as ex:  # anything unexpected: nothing more is written, the row still goes in the log
            s = {"outcome": "failed", "franchises_checked": 0, "needs_brent": [f"refresh crashed: {ex}"], "changed": False}
        text = json.dumps(s, indent=1, ensure_ascii=False)
        if a.summary:
            open(a.summary, "w", encoding="utf-8").write(text)
        print(text)
        return 0 if s["outcome"] != "failed" else 1
    s = json.load(open(a.summary, encoding="utf-8"))
    for row in append_log(a.log, s, a.pr):
        print("logged:", row["run_at"], row["outcome"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
