"""Builds the Clubhouse Extras pages and data files. The one entry point for Extras, on v2 as on main.

Run: python3 extras/make.py            build
     python3 extras/make.py --check    exit 1 if any built file is out of date with its source or data

Since v2's Phase 4A (docs/v2/PLAN.md) it builds two kinds of page:

  - Five pages are v2's: the hub, the Iconic page, the Christmas guide, the RHOBH Season 1 episode guide and Trip
    Atlas. src/build/extras.py works out what they say and src/build/extras.js draws them from the templates in
    src/pages/extras/, on the shared bar, footer and stylesheet. This file only asks for them.
  - The watch guide and the 13 franchise pages are still v1's until Phase 4B: each is a source in extras/src/ (a few
    `key: value` lines, then `@@head`, then `@@body`) with `{{token}}` placeholders filled from the page bundles in
    scripts/extras/bundle.py, wrapped in v1's own head, nav and footer below.

It also writes extras/data/trips.json (from data/extras/editorial/trips.json) and extras/data/watch.json.
Edit the data, never the built pages.

python3 build.py runs this on every build, with its build ID. Run on its own (main's two Extras workflows do:
extras.yml with --check, extras-refresh.yml after the weekly data check) it stamps v2's pages with the build ID in
version.txt, so what it writes matches what the last full build published. The date comes from the site's one
clock (New York's date; EXTRAS_TODAY=YYYY-MM-DD overrides it for a test).
"""
import datetime, os, re, html, json, math, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts", "extras"))
import bundle  # noqa: E402
import plan  # noqa: E402
sys.path.insert(0, ROOT)
from src.build import extras as v2  # noqa: E402  (the five pages v2 builds)
from src.data import clock  # noqa: E402  (the site's one clock)

SITE = "https://clubhousetonight.com"
NAV = [("watch", "/extras/watch/", "Watch guide"), ("christmas", "/extras/watch/christmas/", "Christmas"),
       ("trips", "/extras/trips/", "Trips"), ("iconic", "/extras/iconic/", "Iconic"),
       ("episodes", "/extras/episodes/rhobh/season-1/", "Episodes"), ("tonight", "/", "Tonight")]


def page(meta, head, body):
    canon = meta["canon"]
    links = "".join(f'<a href="{u}"{" aria-current=page" if k == meta.get("nav") else ""}>{t}</a>' for k, u, t in NAV)
    foot_links = "".join(f'<a href="{u}">{t}</a>' for k, u, t in [("hub", "/extras/", "All Extras")] + NAV[:-1]) + '<a href="/">Tonight on Bravo</a><a href="/holiday-schedule">Holiday schedule</a><a href="/about">About</a>'
    credits = "".join(f"<p>{c.strip()}</p>" for c in meta.get("credits", "").split("||") if c.strip())
    t = html.escape(meta["title"])
    d = html.escape(meta["desc"])
    return f"""<!DOCTYPE html>
<html lang="en" class="no-js"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{SITE}{canon}">
<meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{SITE}{canon}"><meta property="og:type" content="website"><meta property="og:image" content="{SITE}/og.jpg">
<meta name="theme-color" content="#f5f5f7" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
<link rel="icon" href="/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/extras/ui/extras.css">
<script src="/extras/ui/extras.js"></script>
{"".join(f'<script src="{u.strip()}" defer></script>' for u in meta.get("js", "").split(",") if u.strip())}
{head.strip()}
</head><body{' class="' + meta["body"] + '"' if meta.get("body") else ''}>
<a class="skip" href="#main">Skip to content</a>
<div class="mesh" aria-hidden="true"></div>
<nav class="xnav" aria-label="Clubhouse Extras"><div class="wrap"><a class="brand" href="/extras/" aria-label="Clubhouse Extras home"><i aria-hidden="true"></i><span>Clubhouse Extras</span></a><div class="links">{links}</div><button class="themebtn" type="button" aria-label="Theme"></button></div></nav>
<main id="main">
{body.strip()}
</main>
<footer class="xfoot"><div class="wrap"><nav aria-label="More from Clubhouse Tonight">{foot_links}</nav>
<p>Fan-made, not affiliated with Bravo, NBCUniversal or Peacock. No network logos, key art or cast photos; every summary and fact is in our own words with its source linked.</p>
{credits}
<p>Clubhouse Extras is a v1 prototype (Dec 2026). Part of <a href="/">Clubhouse Tonight</a>, the free Bravo schedule.</p></div></footer>
</body></html>
"""


E = lambda s: html.escape(str(s))
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def tokens(data, today):
    x = bundle.christmas(data, today)   # the watch guide names how many holiday episodes and picks there are
    t = {"holiday_count": x["count"], "picks_count": len(x["picks"])}
    t.update(watch_tokens(data))
    return t


# ---------- watch guide (Phase 2) ----------
N = lambda n: f"{n:,}"
H = lambda h: N(round(h)) if h >= 100 else f"{h:.1f}"
DOT = lambda k: f'<i class="dot" style="background:var(--fr-{k})" aria-hidden="true"></i>'
STAR = '<span class="star">Iconic</span>'


def nights_label(a, b):
    return f"Night {a}" if a == b else f"Nights {N(a)}–{N(b)}"


def when(r):
    """Prerendered dates: night numbers, which extras/ui/watch.js turns into calendar dates from today."""
    return f'<time data-d0="{r["firstDay"]}" data-d1="{r["lastDay"]}">{nights_label(r["firstNight"], r["lastNight"])}</time>'


def season_li(fr, s, r):
    note = (" · still airing" if s[5] else "") + (f" {STAR}" if s[0] in fr["ic"] else "")
    return f'<li><b>S{s[0]}</b><span>{s[2][:4]} · {s[1]} eps{note}</span>{when(r)}</li>'


def watch_ticket(D, p, o):
    by = {f["k"]: f for f in D}
    fin = f'<strong data-d="{p["finishDay"]}">in {plan.span(p["finishDay"] + 1)}</strong>'
    if o["f"] == "all":
        return (f'<p class="tk-name">The whole Housewives universe</p><p class="tk-sub">{len(D)} US franchises, in the order we’d watch them</p>'
                f'<div class="big"><div><span>Episodes</span><strong>{N(p["episodes"])}</strong></div><div><span>Hours</span><strong>{H(p["hours"])}</strong></div>'
                f'<div><span>Watch nights</span><strong>{N(p["nights"])}</strong></div><div><span>You’d finish</span>{fin}</div></div>'
                '<p class="why">Start small with Rhode Island, take the fresh New York reboot next, then work through the big four. Save Ultimate Girls Trip until you know the casts.</p>')
    f = by[o["f"]]
    start = f["start"] if o["rec"] else 1
    return (f'<p class="tk-name">{E(f["n"])}</p><p class="tk-sub">{E(f["st"])} · streaming: {E(f["stream"])}</p>'
            f'<div class="big"><div><span>Start at</span><strong>Season {start}</strong></div><div><span>Episodes</span><strong>{N(p["episodes"])}</strong></div>'
            f'<div><span>Hours</span><strong>{H(p["hours"])}</strong></div><div><span>You’d finish</span>{fin}</div></div><p class="why">{E(f["why"])}</p>')


def watch_itinerary(D, p):
    by = {f["k"]: f for f in D}
    seas = {(f["k"], s[0]): s for f in D for s in f["s"]}
    out = []
    for k in p["keys"]:
        rows = [r for r in p["rows"] if r["k"] == k]
        f = by[k]
        lis = "".join(season_li(f, seas[(k, r["season"])], r) for r in rows)
        span = {"firstNight": rows[0]["firstNight"], "lastNight": rows[-1]["lastNight"], "firstDay": rows[0]["firstDay"], "lastDay": rows[-1]["lastDay"]}
        eps = sum(r["episodes"] for r in rows)
        out.append(f'<details><summary>{DOT(k)}<b>{E(f["n"])}</b><span>{len(rows)} season{"s" if len(rows) != 1 else ""} · {N(eps)} eps</span>{when(span)}</summary><ol class="stops">{lis}</ol></details>')
    return "".join(out)


def timeline(D):
    """Every season at true time scale, as positioned HTML (no JavaScript needed). Start-here outlined, stars for iconic."""
    def yr(iso):
        d = datetime.date.fromisoformat(iso)
        return d.year + (d.timetuple().tm_yday - 1) / 365.25

    def end(s):
        if s[3]:
            return s[3]
        return (datetime.date.fromisoformat(s[2]) + datetime.timedelta(days=max(1, s[1] - 1) * 7)).isoformat()
    y0 = 2006
    y1 = math.floor(max(yr(end(s)) for f in D for s in f["s"])) + 1
    x = lambda t: (t - y0) / (y1 - y0) * 100
    by = {f["k"]: f for f in D}
    ticks = "".join(f'<span style="left:{x(y):.2f}%">{y}</span>' for y in range(y0, y1 + 1, 2))
    rows = []
    for k in plan.ORDER:
        f = by[k]
        bars = ""
        for s in f["s"]:
            a, b = yr(s[2]), yr(end(s))
            cls = "b" + (" st" if s[0] == f["start"] else "") + (" pa" if s[5] else "")
            bars += f'<i class="{cls}" style="left:{x(a):.2f}%;width:{max(0.35, x(b) - x(a)):.2f}%" title="{E(f["a"])} S{s[0]}: {s[1]} episodes, premiered {s[2]}"></i>'
            if s[0] in f["ic"]:
                bars += f'<b class="ts" style="left:{x((a + b) / 2):.2f}%" aria-hidden="true">★</b>'
        rows.append(f'<div class="tr" data-k="{k}" style="--c:var(--fr-{k})"><button type="button" class="tl-lab" data-k="{k}" aria-label="{E(f["a"])}: plan {E(f["n"])}">{E(f["a"])}</button><div class="tt">{bars}</div></div>')
    return (f'<div class="tl" data-y0="{y0}" data-y1="{y1}"><div class="tax" aria-hidden="true">{ticks}</div>{"".join(rows)}'
            '<i class="now" hidden aria-hidden="true"></i></div>')


def bars(D, st=True):
    hrs = sorted(((sum(s[1] * (s[4] if st else s[6]) for s in f["s"]) / 60, f) for f in D), key=lambda x: -x[0])
    mx = hrs[0][0]
    return "".join(f'<button type="button" class="bar" data-k="{f["k"]}" aria-pressed="false"><span>{E(f["n"])}</span>'
                   f'<span class="t"><i style="width:{h / mx * 100:.1f}%"></i></span><b>{H(h)} h</b></button>' for h, f in hrs)


def facts(D, o):
    every = plan.plan(D, dict(o, f="all", rec=False))
    rec = plan.plan(D, dict(o, f="all", rec=True))
    big = max(((f, s) for f in D for s in f["s"]), key=lambda x: x[1][1])
    live = ", ".join(f["a"] for f in D if any(s[5] for s in f["s"]))
    years = (every["finishDay"] + 1) / 365.25
    F = [(N(every["episodes"]), f"episodes across {sum(len(f['s']) for f in D)} seasons and {len(D)} US franchises"),
         (f"{every['hours'] / 24:.0f} days", f"of nonstop viewing ({N(round(every['hours']))} hours) to see every one"),
         (f"{years:.1f} years", f"to watch it all at {o['pace']} a night, {o['nights']} nights a week"),
         (f"{N(round(rec['hours']))} hours", "if you take every recommended start point instead"),
         (f"{big[1][1]} episodes", f"in the longest single season: {big[0]['a']} Season {big[1][0]}")]
    if live:
        F.append((live, "are still airing, so those totals will grow"))
    return "".join(f'<div class="fact"><strong>{E(a)}</strong><p>{E(b)}</p></div>' for a, b in F)


def season_table(D):
    by = {f["k"]: f for f in D}
    rows = "".join(f'<tr><td>{E(by[k]["a"])}</td><td class="n">{s[0]}{"*" if s[5] else ""}</td><td class="n">{s[1]}</td><td>{s[2]}</td><td class="n">{s[1] * s[4] / 60:.1f}</td></tr>'
                   for k in plan.ORDER for s in by[k]["s"])
    return f'<thead><tr><th>Franchise</th><th class="n">Season</th><th class="n">Episodes</th><th>Premiered</th><th class="n">Hours</th></tr></thead><tbody>{rows}</tbody>'


def watch_tokens(data):
    D = bundle.watch(data)
    o = dict(plan.DEFAULT)
    p = plan.plan(D, o)
    chips = '<button class="chip" type="button" data-k="all" aria-pressed="true">All of them</button>' + "".join(
        f'<button class="chip" type="button" data-k="{k}" aria-pressed="false">{DOT(k)}{E(f["n"])}</button>'
        for k in plan.ORDER for f in D if f["k"] == k)
    first = min(s[2] for f in D for s in f["s"])
    return {"watch_json": json.dumps(D, ensure_ascii=False, separators=(",", ":")),
            "watch_chips": chips, "watch_ticket": watch_ticket(D, p, o), "watch_itin": watch_itinerary(D, p),
            "watch_tl": timeline(D), "watch_bars": bars(D), "watch_facts": facts(D, o), "watch_table": season_table(D),
            "watch_seasons": sum(len(f["s"]) for f in D), "watch_first_year": first[:4],
            "franchise_links": "".join(f'<a class="chip" href="/extras/watch/{k}/">{DOT(k)}{E(f["n"])}</a>' for k in plan.ORDER for f in D if f["k"] == k)}


# ---------- iconic episodes ----------
def ep_code(e):
    return f'S{e["season"]} E{e["number"]}'


def iconic_links(data, x):
    e = x["ep"]
    f, s, n = e["franchise"], e["season"], e["number"]
    out = []
    if (f, s) in data["cards"]:
        out.append(f'<a href="/extras/episodes/{f}/season-{s}/#e{n}">Episode card</a>')
    if any(r["episodeId"] == x["episodeId"] for r in data["holiday"]["episodes"]):
        out.append('<a href="/extras/watch/christmas/">Christmas guide</a>')
    out.append(f'<a href="{bundle.watch_link(f, s)}">Season {s} in the watch guide</a>')
    return " · ".join(out)


def iconic_item(data, x, show_fr=False):
    e, fr = x["ep"], x["fr"]
    label = f'{E(fr["short"])} · ' if show_fr else ""
    return (f'<li class="ic glass"><p class="code">{label}{ep_code(e)} · {e["aired"][:4]} {STAR}</p><h3>{E(e["title"])}</h3>'
            f'<p>{E(x["why"])}</p><p class="go">{iconic_links(data, x)}</p></li>')


# ---------- franchise pages ----------
def franchise_tokens(data, key, premieres):
    x = bundle.franchise(data, key, premieres)
    f = x["fr"]
    n_s = len(x["seasons"])
    start = x["start"]["season"]
    title = f'Where to Start {f["abbr"]}: Seasons, Hours & Watch Order'
    desc = (f'Start {f["name"]} at Season {start}: why, the other way in, all {n_s} season{"s" if n_s != 1 else ""} with episode counts and hours'
            f'{", iconic episodes" if x["iconic"] else ""}{" and cast trips" if x["trips"] else ""}.')
    # eras band
    eras = "".join(f'<li style="flex:{e["to"] - e["from"] + 1}"><b>{E(e["name"])}</b><span>S{e["from"]}{"–" + str(e["to"]) if e["to"] != e["from"] else ""}</span></li>' for e in x["eras"])
    rows = ""
    for s in x["seasons"]:
        tags = (' <span class="tag">Start here</span>' if s["season"] == start else "") + (f" {STAR}" if s["season"] in x["stars"] else "") + (" <span class=\"tag\">Still airing</span>" if s["partial"] else "")
        rows += (f'<tr id="season-{s["season"]}"><th scope="row">Season {s["season"]}{tags}</th><td>{s["year"]}</td><td class="n">{s["episodeCount"]}</td>'
                 f'<td class="n">{s["episodeCount"] * s["streamMinEst"] / 60:.1f}</td></tr>')
    nx = x["next"]
    if nx:
        d = datetime.date.fromisoformat(nx["date"])
        nxt = f'{"Season " + str(nx["season"]) + ": " if nx["season"] else ""}{d.strftime("%a")}, {MONTHS[d.month - 1][:3]} {d.day}, {d.year}'
        nxt_note = f'<span class="s">{E(nx["when"])} · from the <a href="/">Clubhouse Tonight schedule</a></span>'
    else:
        nxt, nxt_note = "Not announced", '<span class="s">Nothing dated on the <a href="/">Clubhouse Tonight schedule</a> yet</span>'
    other = x["other"]
    other_html = (f'<div class="glass box"><p class="lab">The other way in</p><h2 class="h3">Season {other["season"]}</h2><p>{E(other["reason"])}</p>'
                  f'<a class="btn" href="/extras/watch/?f={key}&amp;start={"s1" if other["season"] == 1 and start > 1 else "rec"}#plan">Plan it</a></div>') if other else ""
    iconic = ""
    if x["iconic"]:
        iconic = ('<section class="band" aria-labelledby="h-ic"><div class="wrap"><h2 id="h-ic">Iconic episodes</h2><ul class="ics">'
                  + "".join(iconic_item(data, i) for i in x["iconic"]) + '</ul><p class="note"><a href="/extras/iconic/">Every iconic episode →</a></p></div></section>')
    trips = ""
    if x["trips"]:
        lis = "".join(f'<li><a href="/extras/trips/#{E(t.get("legacyId", t["id"]))}"><b>S{t["season"]}</b> {E(t["destination"])}</a><span>{E(t["episodesLabel"])}</span></li>' for t in x["trips"])
        trips = (f'<section class="band" aria-labelledby="h-tr"><div class="wrap"><h2 id="h-tr">{f["abbr"]} cast trips</h2>'
                 f'<p class="h2s">{len(x["trips"])} confirmed trip{"s" if len(x["trips"]) != 1 else ""}, oldest first. Each opens on the Trip Atlas map.</p><ul class="trips">{lis}</ul></div></section>')
    ld = {"@context": "https://schema.org", "@type": "TVSeries", "name": f["name"], "alternateName": f["abbr"],
          "numberOfSeasons": n_s, "numberOfEpisodes": x["episodes"], "url": f"{SITE}/extras/watch/{key}/"}
    return {"fp_title": title, "fp_desc": desc, "fp_key": key, "fp_abbr": f["abbr"], "fp_name": E(f["name"]), "fp_short": E(f["short"]),
            "fp_status": E(f["statusLabel"]), "fp_stream": E(f["streaming"] or "Not known"), "fp_start": start, "fp_why": E(x["start"]["reason"]),
            "fp_other": other_html, "fp_eras": eras, "fp_rows": rows, "fp_seasons": n_s, "fp_seasons_word": "season" if n_s == 1 else "seasons",
            "fp_episodes": N(x["episodes"]), "fp_hours": H(x["hours"]), "fp_rec_episodes": N(x["rec_episodes"]), "fp_rec_hours": H(x["rec_hours"]),
            "fp_next": nxt, "fp_next_note": nxt_note, "fp_iconic": iconic, "fp_trips": trips,
            "fp_jsonld": f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'}


def fill(text, t, where):
    def sub(m):
        if m.group(1) not in t:
            raise SystemExit(f"{where}: unknown token {{{{{m.group(1)}}}}}")
        return str(t[m.group(1)])
    return re.sub(r"\{\{(\w+)\}\}", sub, text)


def today_is():
    """Today's date for every Extras page: New York's, from the site's one clock. EXTRAS_TODAY overrides it for a test."""
    return datetime.date.fromisoformat(os.environ.get("EXTRAS_TODAY") or clock.today())


def published_build():
    """This build's ID: build.py hands it over (CT_BUILD); a run on its own uses the last full build's (version.txt)."""
    if os.environ.get("CT_BUILD"):
        return os.environ["CT_BUILD"]
    try:
        v = open(os.path.join(ROOT, "version.txt"), encoding="utf-8").read().strip()
    except OSError:
        v = ""
    if not re.match(r"^[0-9a-f]{12}$", v):
        raise SystemExit("extras/make.py: version.txt holds no build ID, so v2's Extras pages cannot be stamped. Run python3 build.py first.")
    return v


def build(today=None, build_id=None):
    """Return {path relative to the repo root: content} for every generated Extras file."""
    today = today or today_is()
    data = bundle.load_all()
    t = tokens(data, today)
    out = {"extras/data/trips.json": json.dumps(bundle.trips_legacy(data), ensure_ascii=False, indent=1)}
    src = os.path.join(HERE, "src")
    out["extras/data/watch.json"] = t["watch_json"]

    def render(name, toks):
        raw = fill(open(os.path.join(src, name), encoding="utf-8").read(), toks, name)
        top, rest = raw.split("@@head", 1)
        head, body = rest.split("@@body", 1)
        meta = {}
        for line in top.strip().splitlines():
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
        out[os.path.join(meta["out"].lstrip("/"), "index.html")] = page(meta, head, body)

    for name in sorted(os.listdir(src)):   # v1's pages: the watch guide (Phase 4B moves it)
        if name.endswith(".html") and not name.startswith("_"):
            render(name, t)
    premieres = bundle.schedule_premieres(today)
    for f in data["franchises"]:  # one static page per franchise (SPEC section 4)
        render("_franchise.html", dict(t, **franchise_tokens(data, f["key"], premieres)))
    try:
        mine = v2.pages(build_id or published_build(), today, data)   # v2's five pages
    except RuntimeError as ex:
        raise SystemExit(f"extras/make.py: {ex}")
    clash = sorted(set(mine) & set(out))
    if clash:
        raise SystemExit(f"extras/make.py: v1's sources and v2's builder both make {', '.join(clash)}. Delete the v1 source in extras/src/.")
    out.update(mine)
    return out, data, today


def main():
    root = ROOT
    files, data, today = build()
    stale = bundle.stale_peacock(data, today)
    if stale:
        print(f"note: {len(stale)} Peacock episode link(s) not rechecked in {bundle.PEACOCK_FRESH_DAYS} days, so their buttons are hidden: {', '.join(stale)}")
    if "--check" in sys.argv:
        bad = [rel for rel, text in files.items()
               if not os.path.exists(os.path.join(root, rel)) or open(os.path.join(root, rel), encoding="utf-8").read() != text]
        for rel in bad:
            print(f"out of date: {rel} (run python3 extras/make.py)")
        if not bad:
            print(f"extras pages up to date ({len(files)} files)")
        return 1 if bad else 0
    for rel, text in files.items():
        p = os.path.join(root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        if os.path.exists(p) and open(p, encoding="utf-8").read() == text:
            continue
        open(p, "w", encoding="utf-8").write(text)
        print("wrote", rel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
