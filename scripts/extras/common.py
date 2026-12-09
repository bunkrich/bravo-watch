"""Shared paths, vocab and JSON helpers for the Clubhouse Extras data scripts (stdlib only)."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, "data", "extras")
SCHEMA = os.path.join(DATA, "schema")

FRANCHISES = ["rhobh", "rhony", "rhoa", "rhoc", "rhonj", "rhop", "rhoslc", "rhom", "rhod", "rhodc", "rhodubai", "rhori", "rhugt"]

# One confidence vocabulary for every fact (SPEC section 3). PUBLIC ones are shown on the site.
CONFIDENCE = ["confirmed", "listed", "inferred", "cast_claim", "conflict", "title_only", "unconfirmed"]
PUBLIC = {"confirmed", "listed", "inferred", "cast_claim", "conflict"}

HOLIDAY = {  # key -> label shown on the page
    "christmas": "Christmas",
    "holiday_party": "Holiday party",
    "new_years_eve": "New Year’s Eve",
    "lunar_new_year": "Lunar New Year",
    "hanukkah": "Hanukkah",
    "sort_of_christmas": "Sort-of Christmas",  # Brent, Dec 6: RHONY S13E13
}

# Script-owned files (the weekly refresh may rewrite these) vs hand-owned editorial files (never auto-written).
SCRIPT_OWNED = ["franchises.json", "seasons.json", "episodes"]
EDITORIAL = "editorial"


def path(*parts):
    return os.path.join(DATA, *parts)


def load(*parts):
    with open(path(*parts), encoding="utf-8") as f:
        return json.load(f)


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1) + "\n"


def save(obj, *parts):
    p = path(*parts)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(dumps(obj))
    return p


def ep_id(franchise, season, number):
    return f"{franchise}-s{season:02d}e{number:02d}"


def parse_ep_id(eid):
    fr, rest = eid.rsplit("-s", 1)
    s, e = rest.split("e")
    return fr, int(s), int(e)
