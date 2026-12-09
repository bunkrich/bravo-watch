"""Migrate the Clubhouse Extras v1 prototype data into the unified data layer in data/extras/ (SPEC section 3).

Reads the prototype as it stood at commit 8a386fc (git history, so nothing is copied by hand and the run is
repeatable after the pages became templates):
  extras/src/watch.html      const D            -> franchises.json, seasons.json, editorial/start-here.json
  extras/src/christmas.html  picks, list, FAQ   -> editorial/holiday.json, episodes/*.json, sources.json
  git 65feae5:extras/src/christmas.html const E -> original air dates for all 29 holiday episodes
  extras/src/hub.html        iconic rail        -> editorial/iconic.json
  extras/src/cards.html      embedded JSON      -> editorial/cards/rhobh-s01.json, episodes/rhobh.json
  extras/src/trips.html      HOME, COL          -> franchises.json homeCity / colorToken
  extras/data/trips.json                        -> editorial/trips.json

These are the v1.1 sources (Gemini-audit fixes and Brent's Dec 6-7 content calls included), which are newer than
the extras-handoff/raw/ files the spec names; that folder was never added to the repo.

Editorial files are hand-owned once written: this script refuses to overwrite them unless --force is given.
Prints a report: records in, records out, values it couldn't map, references that don't resolve.

Run: python3 scripts/extras/migrate.py [--force] [--dry-run]
"""
import html
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, HOLIDAY, dumps, ep_id, path  # noqa: E402

CHECKED = "2026-12-07"  # the Christmas page's links and blurbs were sourced on Dec 7 (commit 8a386fc)
REPORT = {"in": {}, "out": {}, "unmapped": [], "notes": []}

ABBR_KEY = {"RHOBH": "rhobh", "RHONY": "rhony", "RHOA": "rhoa", "RHOC": "rhoc", "RHONJ": "rhonj", "RHOP": "rhop",
            "RHOSLC": "rhoslc", "RHOM": "rhom", "RHOD": "rhod", "RHODC": "rhodc", "RHODubai": "rhodubai",
            "RHORI": "rhori", "RHUGT": "rhugt"}
FULL = {"rhugt": "The Real Housewives Ultimate Girls Trip"}
EXTRA_HOME = {  # city-level centres for the franchises the Trip Atlas has no home pin for (no trips mapped yet)
    "rhodubai": ("Dubai", 25.2, 55.27), "rhori": ("Providence, RI", 41.82, -71.41), "rhodc": ("Washington, D.C.", 38.9, -77.04)}
HOME_NAME = {"rhobh": "Beverly Hills", "rhony": "New York City", "rhoa": "Atlanta", "rhoslc": "Salt Lake City",
             "rhop": "Potomac", "rhoc": "Orange County", "rhom": "Miami", "rhonj": "New Jersey", "rhod": "Dallas"}
HOLIDAY_KEY = {v.replace("’", "'"): k for k, v in HOLIDAY.items()} | {v: k for k, v in HOLIDAY.items()}
CONF = {"confirmed": "confirmed", "ok": "confirmed", "inferred": "inferred", "cast claim": "cast_claim",
        "conflict": "conflict", "unconfirmed": "unconfirmed", "title-only": "title_only", "listed": "listed"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

SOURCES = {}


def src(id_, title, publisher, url, accessed=CHECKED, licence=None, label=None):
    """Register a source; ids are unique across the project. Same id twice must mean the same thing."""
    rec = {"id": id_, "title": title, "publisher": publisher, "url": url, "accessed": accessed}
    if licence:
        rec["licence"] = licence
    if label and label != publisher:
        rec["label"] = label
    old = SOURCES.get(id_)
    if old and old["url"] != url:
        raise SystemExit(f"source id clash: {id_}: {old['url']} vs {url}")
    SOURCES.setdefault(id_, rec)
    return id_


PROTO = "8a386fc"  # last commit with the v1 prototype pages hand-written (the Dec 7 Christmas redesign)


def git_show(rev_path):
    try:
        return subprocess.run(["git", "show", rev_path], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        raise SystemExit(f"needs git history ({rev_path.split(':')[0]}); fetch full history first: {e}")


def read(name):
    """The prototype page source as it was before Phase 1 turned it into a template."""
    return git_show(f"{PROTO}:extras/src/{name}")


def unmapped(what):
    REPORT["unmapped"].append(what)


def const_json(text, name):
    m = re.search(r"const " + name + r"=(\[.*?\]|\{.*?\});\n", text)
    return json.loads(m.group(1))


def js_obj(text, name):
    """Parse a one-line JS object literal with bare keys, e.g. const HOME={RHOBH:[34.07,-118.4],...}."""
    m = re.search(r"const " + name + r"=(\{[^}]*\})", text)
    return json.loads(re.sub(r"([{,])([A-Za-z]+):", r'\1"\2":', m.group(1)))


# ---------------------------------------------------------------- watch guide

def migrate_watch():
    w = read("watch.html")
    D = const_json(w, "D")
    t = read("trips.html")
    home, col = js_obj(t, "HOME"), js_obj(t, "COL")
    REPORT["in"]["watch franchises"] = len(D)
    REPORT["in"]["watch seasons"] = sum(len(f["s"]) for f in D)
    tv = src("tvmaze", "Episode guides for the Real Housewives franchises", "TVmaze", "https://www.tvmaze.com/",
             accessed="2026-12-06", licence="CC BY-SA 4.0")
    sched = src("ct-schedule", "Clubhouse Tonight schedule (data.js), sourced from Bravo's schedule", "Clubhouse Tonight",
                "https://clubhousetonight.com/", accessed="2026-12-06")
    franchises, seasons, start = [], [], []
    for f in D:
        k = f["k"]
        abbr = f["a"]
        if ABBR_KEY.get(abbr) != k:
            unmapped(f"franchise {k}/{abbr}")
        if abbr in home:
            hc = {"name": HOME_NAME[k], "lat": home[abbr][0], "lng": home[abbr][1]}
        elif k in EXTRA_HOME:
            n, la, ln = EXTRA_HOME[k]
            hc = {"name": n, "lat": la, "lng": ln}
        else:
            hc = None  # RHUGT travels; no home city
        nxt = None
        if f["next"]:
            nxt = {"value": f["next"], "sources": [sched], "checked": "2026-12-06", "confidence": "confirmed"}
        franchises.append({
            "key": k, "abbr": abbr, "name": FULL.get(k, f"The Real Housewives of {f['n']}"), "short": f["n"],
            "homeCity": hc, "colorToken": f"--fr-{k}", "color": col.get(abbr), "tvmazeId": 745 if k == "rhobh" else None,
            "statusLabel": f["st"], "streaming": f["stream"], "crossover": f["cross"], "nextPremiere": nxt})
        for s in f["s"]:
            num, n_eps, prem, fin, smin, partial = s
            seasons.append({"franchise": k, "season": num, "year": int(prem[:4]), "premiere": prem, "finale": fin,
                            "episodeCount": n_eps, "slotMin": 60, "streamMinEst": smin, "partial": bool(partial),
                            "source": tv})
        start.append({"franchise": k,
                      "startHere": {"season": f["start"], "reason": f["why"]},
                      "altStart": {"season": f["alt"]["season"], "reason": f["alt"]["reason"]} if f.get("alt") else None,
                      "eras": [{"name": n, "from": a, "to": b} for n, a, b in f["eras"]]})
    return franchises, seasons, start


# ---------------------------------------------------------------- holiday

def old_holiday_rows():
    """The v1.1 page's data array (29 rows, with original air dates) from git history."""
    return const_json(git_show("65feae5:extras/src/christmas.html"), "E")


def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s))


def migrate_holiday(fr_by_short):
    c = read("christmas.html")
    body = c.split("@@body", 1)[1]
    E = old_holiday_rows()
    dates = {(ABBR_KEY[r[1]], r[2], r[3]): r[5] for r in E}
    REPORT["in"]["holiday rows (page list)"] = 0
    REPORT["in"]["holiday picks (page)"] = 0

    picks = {}
    for m in re.finditer(r'<article class="pick glass rv" id="pick-(\d+)">(.*?)</article>', body, re.S):
        REPORT["in"]["holiday picks (page)"] += 1
        n, a = int(m.group(1)), m.group(2)
        key = re.search(r"var\(--fr-([a-z]+)\)", a).group(1)
        s, e = map(int, re.search(r"Season (\d+), Episode (\d+)", a).groups())
        eid = ep_id(key, s, e)
        blurb = strip_tags(re.search(r'<p class="pick-b">(.*?)</p>', a, re.S).group(1))
        pk = re.search(r'<a class="pkw" href="([^"]+)"', a).group(1)
        srcs = []
        for href, label in re.findall(r'<a href="([^"]+)">([^<]+)</a>', re.search(r'<p class="src">(.*?)</p>', a).group(1)):
            label = html.unescape(label)
            slug = {"Peacock": "peacock", "Bravo": "bravo", "AJC recap": "ajc", "Bravo: the party": "bravo-party"}.get(label)
            if not slug:
                unmapped(f"holiday source label {label!r} on {eid}")
                continue
            pub = {"peacock": "Peacock", "bravo": "Bravo", "bravo-party": "Bravo", "ajc": "The Atlanta Journal-Constitution"}[slug]
            srcs.append(src(f"{slug}-{eid}", f"{label} page for {eid}", pub, html.unescape(href), label=label))
        picks[eid] = {"n": n, "blurb": blurb, "peacock": html.unescape(pk), "sources": srcs}

    rows, episodes = [], {}
    for m in re.finditer(r'<li><span class="n">(\d+)</span><div><b>(.*?)</b><span class="m">(.*?)</span><span class="d">(.*?)</span></div></li>', body):
        REPORT["in"]["holiday rows (page list)"] += 1
        rank, title, meta, line = int(m.group(1)), strip_tags(m.group(2)), strip_tags(m.group(3)), strip_tags(m.group(4))
        short, se, hol, year = [x.strip() for x in meta.split("·")]
        key = fr_by_short.get(short)
        hk = HOLIDAY_KEY.get(hol)
        s, e = map(int, re.match(r"S(\d+) E(\d+)", se).groups())
        if not key or not hk:
            unmapped(f"holiday row {rank}: {meta}")
            continue
        eid = ep_id(key, s, e)
        aired = dates.get((key, s, e))
        if not aired or aired[:4] != year:
            unmapped(f"holiday row {rank}: air date {aired} vs year {year}")
        episodes[eid] = {"id": eid, "franchise": key, "season": s, "number": e, "title": title, "aired": aired,
                         "type": "episode", "runtimeMin": None, "tvmazeUrl": None}
        p = picks.pop(eid, None)
        row = {"episodeId": eid, "playlistRank": rank, "holiday": hk, "hook": line}
        if p:
            if p["n"] != rank:
                unmapped(f"pick {p['n']} has list rank {rank}")
            row["blurb"] = p["blurb"]
            row["peacock"] = {"url": p["peacock"], "exact": True, "checked": CHECKED}
            row["sources"] = p["sources"]
        else:
            row["peacock"] = None
            row["sources"] = ["tvmaze"]
        row["confidence"] = "confirmed"
        row["checked"] = CHECKED if p else "2026-12-06"
        rows.append(row)
    for eid in picks:
        unmapped(f"pick {eid} not in the full list")

    faq = []
    for q, a in re.findall(r'<details class="glass"><summary>(.*?)</summary><p>(.*?)</p></details>', body):
        faq.append({"q": strip_tags(q), "a": strip_tags(a)})
    REPORT["in"]["holiday FAQ"] = len(faq)
    holiday = {
        "about": "Hand-owned. The Christmas page (/extras/watch/christmas/) renders from this file only. Rows with a blurb are the picks at the top of the page, in playlistRank order. Brent (Dec 6-7): no planner, no advent calendar; RHONY S13E13 is 'Sort-of Christmas'; RHOBH S12E12 is a holiday episode; RHODC S1 is not.",
        "episodes": rows, "faq": faq}
    return holiday, episodes


# ---------------------------------------------------------------- iconic

UNCONFIRMED_MOMENTS = [  # from the holiday guide plan; episode numbers not checked yet, so hidden
    ("rhonj", "The Season 1 finale table flip", "The table flip that defined New Jersey."),
    ("rhony", "Season 3 'Scary Island'", "The Saint John trip that gave the franchise its scariest night."),
    ("rhoa", "Sheree's 'Who gon' check me, boo'", "Four words that became a catchphrase."),
    ("rhobh", "Season 9 'Puppygate'", "The dog adoption that took over a whole season."),
    ("rhoslc", "Season 2: Jen Shah's arrest", "The arrest that happened while cameras rolled on a cast trip."),
]


def migrate_iconic(fr_by_short):
    h = read("hub.html")
    out = []
    for m in re.finditer(r'<a class="card glass" href="([^"]+)"><span class="code">(.*?)</span><h3>(.*?)</h3><p>(.*?)</p>', h):
        REPORT["in"]["iconic (hub rail)"] = REPORT["in"].get("iconic (hub rail)", 0) + 1
        href, code, title, why = m.groups()
        short, se, year = [x.strip() for x in html.unescape(code).split("·")]
        s, e = map(int, re.match(r"S(\d+) E(\d+)", se).groups())
        key = fr_by_short[short]
        eid = ep_id(key, s, e)
        kind = "holiday" if "christmas" in href else "moment"
        sources = ["tvmaze"] if kind == "holiday" else ["rhobh-s01-wiki", "rhobh-s01-bravoDPFH"]
        out.append({"episodeId": eid, "why": strip_tags(why), "kind": kind, "confidence": "confirmed",
                    "sources": sources, "checked": CHECKED})
    for key, label, why in UNCONFIRMED_MOMENTS:
        out.append({"episodeId": None, "franchise": key, "label": label, "why": why, "kind": "moment",
                    "confidence": "unconfirmed", "sources": [], "checked": "2026-12-06"})
    return {"about": "Hand-owned. Only confirmed flags show on the site; unconfirmed ideas stay here, hidden, until a source pins the episode.",
            "iconic": out}


# ---------------------------------------------------------------- episode cards

def migrate_cards():
    c = read("cards.html")
    d = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', c, re.S).group(1))
    REPORT["in"]["card episodes"] = len(d["episodes"])
    REPORT["in"]["card facts"] = sum(len(e["facts"]) for e in d["episodes"])
    pre = "rhobh-s01-"
    for sid, s in d["sources"].items():
        if "ipfs" in s["url"]:
            unmapped(f"mirror source {sid}")
            continue
        lic = "CC BY-SA 4.0" if s["publisher"].startswith(("Wikipedia", "TVmaze")) else None
        src(pre + sid, s["title"], s["publisher"], s["url"], accessed=d["generated"], licence=lic)

    def conf(v):
        if v not in CONF:
            unmapped(f"card status {v!r}")
        return CONF.get(v, v)

    def refs(lst):
        return [pre + x for x in lst]

    episodes, cards = {}, []
    for e in d["episodes"]:
        eid = e["id"]
        episodes[eid] = {"id": eid, "franchise": "rhobh", "season": e["s"], "number": e["e"], "title": e["title"],
                         "aired": e["aired"], "type": e["type"], "runtimeMin": None, "tvmazeUrl": e["tvmaze"]}
        card = {"episodeId": eid, "logline": e["logline"], "drama": e["drama"], "dramaSources": refs(e["dramaSrc"]),
                "locations": [{"name": l["name"], "kind": l["kind"], "note": l["note"], "sources": refs(l["src"]),
                               "confidence": conf(l["status"])} for l in e["locations"]],
                "facts": [{"text": f["text"], "sources": refs(f["src"]), "confidence": conf(f["status"])} for f in e["facts"]],
                "cast": e["cast"], "guests": e["guests"], "viewersM": e.get("viewersM"),
                "peacock": {"url": e["peacock"], "exact": e["peacockEpisode"], "checked": d["generated"]}}
        if e.get("castNote"):
            card["castNote"] = e["castNote"]
        cards.append(card)
    season = dict(d["season"])
    season["franchise"] = "rhobh"
    season["sources"] = [pre + "wiki", pre + "tvmaze"]
    out = {"about": "Hand-owned. RHOBH Season 1 is the episode-card template season (SPEC Phase 4).",
           "checked": d["generated"], "season": season, "episodes": cards}
    return out, episodes


# ---------------------------------------------------------------- trips

def parse_trip_eps(fr, label):
    """'S10 E11–12' -> [rhobh-s10e11, rhobh-s10e12]; anything less clean keeps only its label."""
    m = re.fullmatch(r"S(\d+) E(\d+)(?:[–-](\d+))?", label)
    if not m:
        return []
    s, a, b = int(m.group(1)), int(m.group(2)), int(m.group(3) or m.group(2))
    return [ep_id(fr, s, e) for e in range(a, b + 1)]


def migrate_trips():
    raw = json.loads(git_show(f"{PROTO}:extras/data/trips.json"))
    REPORT["in"]["trips"] = len(raw["trips"])
    REPORT["in"]["trip stops"] = sum(len(t["stops"]) for t in raw["trips"])
    urls = {}
    out, counters = [], {}
    for t in raw["trips"]:
        fr = ABBR_KEY.get(t["franchise"])
        if not fr:
            unmapped(f"trip franchise {t['franchise']}")
            continue
        counters[(fr, t["season"])] = counters.get((fr, t["season"]), 0) + 1
        tid = f"{fr}-s{t['season']:02d}-t{counters[(fr, t['season'])]:02d}"
        u = t["source"]
        if u not in urls:
            host = re.sub(r"^https?://(www\.)?", "", u).split("/")[0]
            pub = {"bravotv.com": "Bravo", "en.wikipedia.org": "Wikipedia", "peacocktv.com": "Peacock"}.get(host, host)
            urls[u] = src(f"trip-src-{len(urls) + 1:03d}", f"Trip source ({pub})", pub, u, accessed=raw["generated"],
                          licence="CC BY-SA 4.0" if pub == "Wikipedia" else None)
        conf = CONF.get(t["status"])
        if not conf:
            unmapped(f"trip status {t['status']!r} on {t['id']}")
        stops = []
        for s in t["stops"]:
            sc = CONF.get(s["status"])
            if not sc:
                unmapped(f"stop status {s['status']!r} on {t['id']}")
            stops.append({"name": s["name"], "type": s["type"], "lat": s["lat"], "lng": s["lng"],
                          "precision": s["precision"], "confidence": sc})
        out.append({"id": tid, "legacyId": t["id"], "franchise": fr, "season": t["season"], "year": t["year"],
                    "episodeIds": parse_trip_eps(fr, t["episodes"]), "episodesLabel": t["episodes"],
                    "destination": t["destination"], "country": t["country"], "hook": t["hook"],
                    "confidence": conf, "sources": [urls[u]], "stops": stops})
    return {"about": "Hand-owned. extras/data/trips.json (the Trip Atlas's file until Phase 3) is generated from this by extras/make.py.",
            "generated": raw["generated"], "note": raw["note"], "trips": out}


# ---------------------------------------------------------------- main

def main():
    force = "--force" in sys.argv
    dry = "--dry-run" in sys.argv
    franchises, seasons, start = migrate_watch()
    fr_by_short = {f["short"]: f["key"] for f in franchises}
    holiday, h_eps = migrate_holiday(fr_by_short)
    cards, c_eps = migrate_cards()
    iconic = migrate_iconic(fr_by_short)
    trips = migrate_trips()

    episodes = {}
    for e in list(h_eps.values()) + list(c_eps.values()):
        episodes.setdefault(e["franchise"], {})[e["id"]] = e
    files = {
        "franchises.json": {"about": "Script + hand. One record per US franchise.", "franchises": franchises},
        "seasons.json": {"about": "Script-owned (weekly TVmaze refresh, Phase 2). streamMinEst is the streaming length per episode; slotMin the TV slot.", "seasons": seasons},
        "editorial/start-here.json": {"about": "Hand-owned. Where to start each franchise, the other way in, and its eras.", "franchises": start},
        "editorial/holiday.json": holiday,
        "editorial/iconic.json": iconic,
        "editorial/cards/rhobh-s01.json": cards,
        "editorial/trips.json": trips,
        "sources.json": {"about": "Hand-owned. Every source id used anywhere in data/extras/.", "sources": sorted(SOURCES.values(), key=lambda s: s["id"])},
    }
    for fr, eps in sorted(episodes.items()):
        files[f"episodes/{fr}.json"] = {
            "about": "Script-owned. Phase 1 holds only the episodes Extras pages reference; the weekly TVmaze refresh (Phase 2) fills in every episode.",
            "episodes": sorted(eps.values(), key=lambda e: (e["season"], e["number"]))}

    REPORT["out"] = {
        "franchises": len(franchises), "seasons": len(seasons), "start-here": len(start),
        "holiday episodes": len(holiday["episodes"]), "holiday picks": sum(1 for r in holiday["episodes"] if "blurb" in r),
        "iconic flags": len(iconic["iconic"]), "iconic confirmed": sum(1 for i in iconic["iconic"] if i["confidence"] == "confirmed"),
        "card episodes": len(cards["episodes"]), "card facts": sum(len(e["facts"]) for e in cards["episodes"]),
        "trips": len(trips["trips"]), "trip stops": sum(len(t["stops"]) for t in trips["trips"]),
        "episodes": sum(len(v) for v in episodes.values()), "sources": len(SOURCES)}

    written, kept = [], []
    for rel, obj in files.items():
        p = path(*rel.split("/"))
        hand = rel.startswith("editorial/") or rel == "sources.json"
        if hand and os.path.exists(p) and not force:
            if open(p, encoding="utf-8").read() != dumps(obj):
                kept.append(rel)
            continue
        if not dry:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w", encoding="utf-8").write(dumps(obj))
        written.append(rel)

    print("Clubhouse Extras migration report")
    print("  records in: " + ", ".join(f"{k} {v}" for k, v in REPORT["in"].items()))
    print("  records out: " + ", ".join(f"{k} {v}" for k, v in REPORT["out"].items()))
    print(f"  unmapped values: {len(REPORT['unmapped'])}")
    for u in REPORT["unmapped"]:
        print("    - " + u)
    print(f"  {'would write' if dry else 'wrote'}: {len(written)} files" + (f" ({', '.join(written)})" if written else ""))
    if kept:
        print(f"  kept (hand-owned and edited since migration; --force to overwrite): {', '.join(kept)}")
    print("  unresolved references: run scripts/extras/validate.py")
    return 1 if REPORT["unmapped"] else 0


if __name__ == "__main__":
    sys.exit(main())
