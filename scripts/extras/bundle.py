"""Join data/extras/ into per-page bundles (SPEC section 3: pages never read raw files directly).

extras/make.py calls these to prerender the pages, so every number and list on a page comes from the data:
  hub(data)              stats tiles, tool-card stats, the iconic rail
  christmas(data, today) the ranked holiday list, the picks and the FAQ, with the Peacock rule applied
  watch_D(data)          the watch guide's franchise array (until Phase 2 rebuilds that page)
  trips_legacy(data)     extras/data/trips.json in the shape the v1 Trip Atlas reads (until Phase 3)
"""
import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

PEACOCK_FRESH_DAYS = 30  # SPEC: a Peacock episode button shows only when exact and checked within 30 days


def load_all(data_dir=None):
    d = data_dir or common.DATA

    def j(*p):
        import json
        with open(os.path.join(d, *p), encoding="utf-8") as f:
            return json.load(f)

    data = {
        "franchises": j("franchises.json")["franchises"],
        "seasons": j("seasons.json")["seasons"],
        "start": j("editorial", "start-here.json")["franchises"],
        "holiday": j("editorial", "holiday.json"),
        "iconic": j("editorial", "iconic.json")["iconic"],
        "trips": j("editorial", "trips.json"),
        "sources": {s["id"]: s for s in j("sources.json")["sources"]},
        "episodes": {},
        "cards": {},
    }
    for name in sorted(os.listdir(os.path.join(d, "episodes"))):
        for e in j("episodes", name)["episodes"]:
            data["episodes"][e["id"]] = e
    for name in sorted(os.listdir(os.path.join(d, "editorial", "cards"))):
        doc = j("editorial", "cards", name)
        data["cards"][(doc["season"]["franchise"], doc["season"]["number"])] = doc
    data["fr"] = {f["key"]: f for f in data["franchises"]}
    return data


def peacock_ok(p, today):
    if not p or not p["exact"]:
        return False
    age = (today - datetime.date.fromisoformat(p["checked"])).days
    return 0 <= age <= PEACOCK_FRESH_DAYS


def stale_peacock(data, today):
    """Exact Peacock links not rechecked within the window (for a person to recheck)."""
    out = [r["episodeId"] for r in data["holiday"]["episodes"] if r["peacock"] and r["peacock"]["exact"] and not peacock_ok(r["peacock"], today)]
    return out


def shown(x):
    return x["confidence"] in common.PUBLIC


def christmas(data, today):
    rows = []
    for r in sorted(data["holiday"]["episodes"], key=lambda r: r["playlistRank"]):
        if not shown(r):
            continue
        e = data["episodes"][r["episodeId"]]
        f = data["fr"][e["franchise"]]
        rows.append({**r, "ep": e, "fr": f, "holidayLabel": common.HOLIDAY[r["holiday"]],
                     "sourceLinks": [(data["sources"][s]["url"], data["sources"][s].get("label", data["sources"][s]["publisher"])) for s in r["sources"]],
                     "watch": r["peacock"]["url"] if peacock_ok(r["peacock"], today) else None})
    picks = [r for r in rows if r.get("blurb")]
    return {"rows": rows, "picks": picks, "count": len(rows), "faq": data["holiday"].get("faq", []),
            "franchises": len({r["fr"]["key"] for r in rows})}


def episode_link(data, eid):
    """Where an iconic episode points: its card when one exists, else the holiday guide when it's a holiday episode."""
    f, s, n = common.parse_ep_id(eid)
    if (f, s) in data["cards"]:
        return f"/extras/episodes/{f}/season-{s}/#e{n}"
    if any(r["episodeId"] == eid for r in data["holiday"]["episodes"]):
        return "/extras/watch/christmas/"
    return "/extras/watch/"


def hub(data):
    seasons = data["seasons"]
    trips = data["trips"]["trips"]
    eps = sum(s["episodeCount"] for s in seasons)
    hours = round(sum(s["episodeCount"] * s["streamMinEst"] for s in seasons) / 60)
    cards = sorted(data["cards"].items())
    iconic = []
    for x in data["iconic"]:
        if not shown(x) or not x["episodeId"]:
            continue
        e = data["episodes"][x["episodeId"]]
        iconic.append({"ep": e, "fr": data["fr"][e["franchise"]], "why": x["why"], "href": episode_link(data, x["episodeId"])})
    xmas = christmas(data, datetime.date.today())
    first_card = cards[0][1] if cards else None
    return {
        "episodes": eps, "hours": hours, "franchises": len(data["franchises"]),
        "trips": len(trips), "trips_confirmed": sum(1 for t in trips if t["confidence"] == "confirmed"),
        "countries": len({t["country"] for t in trips}),
        "holiday": xmas["count"], "holiday_franchises": xmas["franchises"], "picks": len(xmas["picks"]),
        "iconic": iconic,
        "card_label": f"{data['fr'][first_card['season']['franchise']]['abbr']} Season {first_card['season']['number']} · {len(first_card['episodes'])} episodes" if first_card else "",
    }


def watch_D(data):
    start = {s["franchise"]: s for s in data["start"]}
    out = []
    for f in data["franchises"]:
        sh = start[f["key"]]
        out.append({
            "k": f["key"], "n": f["short"], "a": f["abbr"], "st": f["statusLabel"], "stream": f["streaming"],
            "cross": f["crossover"], "next": f["nextPremiere"]["value"] if f["nextPremiere"] else None,
            "start": sh["startHere"]["season"], "why": sh["startHere"]["reason"],
            "alt": {"season": sh["altStart"]["season"], "reason": sh["altStart"]["reason"]} if sh["altStart"] else None,
            "eras": [[e["name"], e["from"], e["to"]] for e in sh["eras"]],
            "s": [[s["season"], s["episodeCount"], s["premiere"], s["finale"], s["streamMinEst"], 1 if s["partial"] else 0]
                  for s in data["seasons"] if s["franchise"] == f["key"]],
        })
    return out


LEGACY_STATUS = {"confirmed": "confirmed", "title_only": "title-only", "unconfirmed": "unconfirmed",
                 "listed": "confirmed", "inferred": "confirmed", "cast_claim": "unconfirmed", "conflict": "unconfirmed"}


def trips_legacy(data):
    t = data["trips"]
    out = []
    for x in t["trips"]:
        out.append({
            "franchise": data["fr"][x["franchise"]]["abbr"], "season": x["season"], "year": x["year"],
            "destination": x["destination"], "country": x["country"], "episodes": x["episodesLabel"],
            "status": LEGACY_STATUS[x["confidence"]], "source": data["sources"][x["sources"][0]]["url"], "hook": x["hook"],
            "stops": [{"name": s["name"], "type": s["type"], "lat": s["lat"], "lng": s["lng"], "precision": s["precision"],
                       "status": LEGACY_STATUS[s["confidence"]]} for s in x["stops"]],
            "id": x.get("legacyId", x["id"])})
    return {"generated": t["generated"], "note": t["note"], "trips": out}
