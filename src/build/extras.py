"""What the Extras pages v2 builds say (PLAN 8, Phase 4A): the hub, the Iconic page, the Christmas guide, the RHOBH
Season 1 episode guide and Trip Atlas.

This module works out every fact, from data/extras/ through scripts/extras/bundle.py (main's rules, unchanged: which
flags are public, when a Peacock button may show, how a trip's status reads), and hands one model per page to
src/build/extras.js, which draws them. It writes nothing itself.

    pages(build, today)   {"extras/index.html": "<html>...", ...} for the five pages
    PAGES                 those five files, for whoever needs the list (extras/make.py, the checks, the tests)
    ASSETS                the files in /assets/ only Extras pages load

Who calls it: extras/make.py, which build.py runs on every build and which still works on its own
(python3 extras/make.py, --check in CI). The 14 Extras pages not migrated yet (the watch guide and the franchise
pages, Phase 4B) are still drawn by v1's code in extras/make.py.
"""
import datetime
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "scripts", "extras"))
import bundle  # noqa: E402  (main's: joins data/extras/ into what each page shows)

PAGES = ["extras/index.html", "extras/iconic/index.html", "extras/watch/christmas/index.html",
         "extras/episodes/rhobh/season-1/index.html", "extras/trips/index.html"]
ASSETS = ["extras.css", "trips.js"]   # built into /assets/, loaded only by Extras pages (the service worker saves them when asked)
CARDS = os.path.join(ROOT, "src", "pages", "extras", "rhobh-s01.json")
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
WORDS = {n: w for n, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}


def long_date(iso):
    y, m, d = map(int, iso.split("-"))
    return f"{MONTHS[m - 1]} {d}, {y}"            # December 5, 2012


def short_date(iso):
    d = datetime.date.fromisoformat(iso)
    return d.strftime("%a, %b ") + f"{d.day}, {d.year}"   # Thu, Dec 16, 2010


def hub(data):
    h = bundle.hub(data)
    checked = bundle.data_checked()
    return {
        "episodes_fmt": f"{h['episodes']:,}", "hours_fmt": f"{h['hours']:,}", "trips_fmt": f"{h['trips']:,}",
        "franchises": h["franchises"], "trips_confirmed": h["trips_confirmed"], "countries": h["countries"],
        "holiday": h["holiday"], "holiday_franchises": h["holiday_franchises"], "picks": h["picks"],
        "picks_word": WORDS.get(h["picks"], h["picks"]), "card_label": h["card_label"],
        "checked": checked, "checked_long": long_date(checked) if checked else "", "stale_after": bundle.STALE_AFTER_DAYS,
        "iconic": [{"key": i["fr"]["key"], "short": i["fr"]["short"], "season": i["ep"]["season"], "number": i["ep"]["number"],
                    "year": i["ep"]["aired"][:4], "title": i["ep"]["title"], "why": i["why"], "href": i["href"]} for i in h["iconic"]],
    }


def _iconic_links(data, x):
    """Where an iconic episode leads: its card when it has one, the Christmas guide when it is on it, and its season in the watch guide."""
    e = x["ep"]
    f, s, n = e["franchise"], e["season"], e["number"]
    out = []
    if (f, s) in data["cards"]:
        out.append([f"/extras/episodes/{f}/season-{s}/#e{n}", "Episode card"])
    if any(r["episodeId"] == x["episodeId"] for r in data["holiday"]["episodes"]):
        out.append(["/extras/watch/christmas/", "Christmas guide"])
    out.append([bundle.watch_link(f, s), f"Season {s} in the watch guide"])
    return out


def iconic(data):
    groups = bundle.iconic(data)
    return {
        "count": sum(len(xs) for _, xs in groups), "franchises": len(groups),
        "groups": [{"key": fr["key"], "short": fr["short"],
                    "items": [{"code": f'S{x["ep"]["season"]} E{x["ep"]["number"]}', "year": x["ep"]["aired"][:4], "title": x["ep"]["title"],
                               "why": x["why"], "links": _iconic_links(data, x)} for x in xs]} for fr, xs in groups],
    }


def christmas(data, today):
    x = bundle.christmas(data, today)
    row = lambda r: {"rank": r["playlistRank"], "key": r["fr"]["key"], "short": r["fr"]["short"], "season": r["ep"]["season"],
                     "number": r["ep"]["number"], "title": r["ep"]["title"], "year": r["ep"]["aired"][:4],
                     "holiday": r["holidayLabel"], "hook": r["hook"]}
    pick = lambda r: dict(row(r), aired_long=long_date(r["ep"]["aired"]), blurb=r["blurb"], watch=r["watch"],
                          label=f'Watch on Peacock: {r["fr"]["short"]} Season {r["ep"]["season"]} Episode {r["ep"]["number"]}, {r["ep"]["title"]}',  # starts with the button's own words (WCAG 2.5.3)
                          sources=[[u, t] for u, t in r["sourceLinks"]])
    return {"picks": [pick(r) for r in x["picks"]], "rows": [row(r) for r in x["rows"]], "faq": x["faq"],
            "count": x["count"], "franchises": x["franchises"]}


def episodes():
    with open(CARDS, encoding="utf-8") as f:
        d = json.load(f)
    d.pop("_about", None)
    d["season"]["premiere_fmt"] = short_date(d["season"]["premiere"])
    for e in d["episodes"]:
        e["aired_fmt"] = short_date(e["aired"])
    return d


def trips(data):
    """The four numbers Trip Atlas shows before its script runs: what the script itself counts for the view it opens
    in (confirmed trips; a pin for every stop that is confirmed too)."""
    all_trips = bundle.trips_legacy(data)["trips"]
    sure = [t for t in all_trips if t["status"] == "confirmed"]
    stops = [s for t in sure for s in t["stops"]]
    pins = [s for s in stops if s["status"] == "confirmed"]
    abbr = {f["abbr"]: f["key"] for f in data["franchises"]}
    return {
        "total": len(all_trips), "trips": len(sure), "shows": len({t["franchise"] for t in all_trips}),
        "countries": len({t["country"] for t in sure}), "pins": len(pins), "hidden": len(stops) - len(pins),
        "venues": sum(1 for s in pins if s["precision"] == "venue"),
        "keys": sorted([a, abbr[a]] for a in {t["franchise"] for t in all_trips}),
    }


def models(data, today):
    return {"hub": hub(data), "iconic": iconic(data), "christmas": christmas(data, today), "episodes": episodes(), "trips": trips(data)}


def pages(build, today, data=None):
    """The five pages, drawn. Raises RuntimeError with Node's own message if a page cannot be drawn."""
    data = data or bundle.load_all()
    r = subprocess.run(["node", os.path.join(HERE, "extras.js")], input=json.dumps(dict(models(data, today), build=build)),
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("the Extras pages could not be drawn:\n" + r.stderr.strip()[-1500:])
    out = json.loads(r.stdout)
    if sorted(out) != sorted(PAGES):
        raise RuntimeError(f"the Extras builder drew {sorted(out)}, not the five pages it is meant to")
    return out
