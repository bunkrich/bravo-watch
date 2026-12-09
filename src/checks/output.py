"""Output rules new in v2 (PLAN 5.4). Each function looks at a built site folder and returns a list of problems.
An empty list means the rule holds. validate.py runs them inside every build; the parity script runs the two that
need both sides. Each rule has a test with the same ID that breaks one thing and proves the rule fires.

Rules that switch on in later phases (N05 to N08, N13, N15, N17, N22) are not here yet.
"""
import datetime as dt
import json
import os
import re

from . import netlify_rules as nr

# Folders and files that are never part of the published site (git-ignored, or build leftovers).
NOT_SITE = {".git", "node_modules", "__pycache__", ".netlify", ".screenshots", ".parity", ".pytest_cache",
            ".lighthouseci", ".lighthouseci-reports", ".prerender.html", ".index.build.html"}
HERE = os.path.dirname(os.path.abspath(__file__))


def site_files(base):
    """Every file in the folder Netlify would publish, as paths with forward slashes."""
    out = []
    for d, dirs, names in os.walk(base):
        dirs[:] = sorted(x for x in dirs if x not in NOT_SITE)
        for n in sorted(names):
            if n not in NOT_SITE and not n.endswith(".tmp"):
                out.append(os.path.relpath(os.path.join(d, n), base).replace(os.sep, "/"))
    return out


def _read(base, path):
    with open(os.path.join(base, path), encoding="utf-8") as f:
        return f.read()


# ------------------------------------------------------------------------------------------------- N09 feed formats
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
CLOCK = r"(?:1[0-2]|[1-9]):[0-5]\d (?:AM|PM)"
TIME = re.compile(r"^(?:TBA|(?:(Sun|Mon|Tue|Wed|Thu|Fri|Sat) )?(%s))$" % CLOCK)
CODED = re.compile(r"S\d+\s*E\d+")                       # an episode code anywhere in a title
CODE_FIRST = re.compile(r"^S\d+ E\d+(?:[–-]\d+)?(?: · .+)?$")   # "S16 E12 · Title", "S16 E12", "S2 E1–2 · Title"
BRAVO_KEYS = {"show", "code", "color", "time", "title", "url", "start", "mins", "status"}
PEACOCK_KEYS = {"show", "code", "color", "time", "title", "url"}
TOP_KEYS = {"version", "docs", "updated", "site", "source", "attribution", "timezone", "note", "text", "days"}


def _lum(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4 for c in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def feed_formats(base, data=None):
    """N09: schedule.json keeps the field formats the widget and outside users read (PLAN 2.7.4).

    - every row keeps its fields; colours are bright six-digit #RRGGBB (the first colour of the show's pair in data.js);
    - an episode title keeps the "S16 E12 · Title" shape;
    - a time reads "9:00 PM", and an airing after midnight carries its weekday, "Wed 3:30 AM".
    """
    p = []
    try:
        sj = json.loads(_read(base, "schedule.json"))
    except (OSError, ValueError) as ex:
        return [f"N09 schedule.json: unreadable ({ex})"]
    if data is None:
        from src.data import loader
        data = loader.data(base)
    shows = data.get("SHOWS") or {}
    for s, m in shows.items():
        pair = m[1:3] if isinstance(m, list) else []
        if len(pair) < 2 or not all(isinstance(c, str) and HEX.match(c) for c in pair):
            p.append(f'N09 data.js SHOWS["{s}"]: the colour pair must be two six-digit #RRGGBB colours (the widget reads them as they are)')
        elif _lum(pair[0]) <= _lum(pair[1]):
            p.append(f'N09 data.js SHOWS["{s}"]: the first colour ({pair[0]}) must be the bright one and the second ({pair[1]}) the deep one')
    miss = TOP_KEYS - set(sj)
    if miss:
        p.append(f"N09 schedule.json: lost its field(s) {', '.join(sorted(miss))}")
    for day in sj.get("days", []):
        d = day.get("date")
        for kind, keys in (("bravo", BRAVO_KEYS), ("peacock", PEACOCK_KEYS)):
            if kind not in day:
                p.append(f"N09 schedule.json {d}: lost its {kind} list")
                continue
            for row in day[kind]:
                at = f"N09 schedule.json {d} {kind} {row.get('show', '?')}"
                miss = keys - set(row)
                if miss:
                    p.append(f"{at}: lost its field(s) {', '.join(sorted(miss))}")
                c = row.get("color", "")
                if not (isinstance(c, str) and HEX.match(c)):
                    p.append(f'{at}: colour "{c}" must be a six-digit #RRGGBB colour')
                elif row.get("show") in shows and isinstance(shows[row["show"]], list) and len(shows[row["show"]]) > 1 and c != shows[row["show"]][1]:
                    p.append(f'{at}: colour {c} is not the show\'s bright colour in data.js ({shows[row["show"]][1]})')
                title = row.get("title", "")
                if not isinstance(title, str) or not title.strip():
                    p.append(f"{at}: empty title")
                elif row.get("show") != "WWHL" and CODED.search(title) and not CODE_FIRST.match(title):
                    p.append(f'{at}: title "{title}" must keep the "S16 E12 · Title" shape')
                t = row.get("time", "")
                m = TIME.match(t) if isinstance(t, str) else None
                if not m:
                    p.append(f'{at}: time "{t}" must read like "9:00 PM", or "Wed 3:30 AM" after midnight')
                    continue
                if kind == "bravo" and t != "TBA" and isinstance(row.get("start"), str):
                    try:
                        st = dt.datetime.fromisoformat(row["start"])
                    except ValueError:
                        p.append(f'{at}: start "{row["start"]}" is not a timestamp')
                        continue
                    clock = f"{st.hour % 12 or 12}:{st.minute:02d} {'PM' if st.hour >= 12 else 'AM'}"
                    if m.group(2) != clock:
                        p.append(f'{at}: time "{t}" and start {row["start"]} disagree')
                    late = st.date().isoformat() > (d or "")
                    if late and m.group(1) != st.strftime("%a"):
                        p.append(f'{at}: it airs after midnight, so its time must carry the weekday ("{st.strftime("%a")} {clock}"), not "{t}"')
                    if not late and m.group(1):
                        p.append(f'{at}: time "{t}" carries a weekday but the airing is on {d} itself')
    return p


# ---------------------------------------------------------------------------------------------- N12 old addresses
def _serves(base, cfg, url, files):
    """Does this build answer the address: with a file, or with a 301?"""
    if nr.moved(cfg, url):
        return True
    if nr.blocked(cfg, url):
        return False
    return any(url in nr.addresses(f) for f in files)


def public_addresses(base):
    """The address people use for every file the public can open."""
    cfg = nr.load(base)
    return sorted({nr.open_addresses(cfg, f)[0] for f in site_files(base) if nr.is_public(cfg, f)})


# Addresses v1 answers by accident. v2 closes them on purpose (N03), so N12 does not ask for them back.
CLOSED_ON_PURPOSE = {
    "/template": "the homepage's build template; v1 blocks /template.html but Netlify also serves it at /template",
    "/widget.tpl": "the widget page's build template, same gap",
    "/developers.tpl": "the developers page's build template, same gap",
}


def old_addresses(main_dir, v2_dir):
    """N12, with the live site at hand: every address main serves, v2 serves too, or v2 sends on with a 301."""
    cfg, files = nr.load(v2_dir), site_files(v2_dir)
    gone = [u for u in public_addresses(main_dir) if u not in CLOSED_ON_PURPOSE and not _serves(v2_dir, cfg, u, files)]
    out = [f"N12 {u}: main serves this address; v2 neither serves it nor sends it on with a 301" for u in gone]
    listed = set(_v1_list())
    fresh = [u for u in public_addresses(main_dir) if u not in listed and u not in CLOSED_ON_PURPOSE and not V1_FOLLOWS_DATA.match(u)]
    if fresh:
        out.append("N12 src/checks/v1_addresses.txt is out of date: main now also serves " + ", ".join(fresh[:6]) + (" …" if len(fresh) > 6 else "")
                   + ". Add them, so the build keeps guarding them")
    return out


V1_FOLLOWS_DATA = re.compile(r"^/(?:weekly-)?[a-z0-9-]+(?:\.md)?$")   # show pages and their weekly files come and go with data.js


def _v1_list():
    with open(os.path.join(HERE, "v1_addresses.txt"), encoding="utf-8") as f:
        return [x.strip() for x in f if x.strip() and not x.startswith("#")]


def v1_addresses_kept(base):
    """N12, inside a build (no copy of main at hand): every address on the recorded v1 list is still served or sent on."""
    cfg, files = nr.load(base), site_files(base)
    return [f"N12 {u}: v1 served this address (src/checks/v1_addresses.txt); this build neither serves it nor sends it on with a 301"
            for u in _v1_list() if not _serves(base, cfg, u, files)]
