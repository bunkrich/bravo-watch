"""Builds the Clubhouse Extras pages.

Each page's source is extras/src/<name>.html: a few `key: value` lines, then `@@head` (extra <head> tags,
page CSS), then `@@body` (the page). This script wraps every page in the shared head, nav and footer so all
Extras pages look the same, and writes <out>/index.html.

Since Phase 1 the numbers and lists come from data/extras/ (see scripts/extras/): `{{token}}` placeholders in a
source are filled from the page bundles in scripts/extras/bundle.py, and extras/data/trips.json is generated from
data/extras/editorial/trips.json. Edit the data, not the built pages.

Run: python3 extras/make.py            build
     python3 extras/make.py --check    exit 1 if any built file is out of date with its source or data

It is separate from build.py on purpose: the daily refresh never touches Extras, and Extras never touches
the schedule data.
"""
import datetime, os, re, html, json, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "extras"))
import bundle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://clubhousetonight.com"
NAV = [("watch", "/extras/watch/", "Watch guide"), ("christmas", "/extras/watch/christmas/", "Christmas"),
       ("trips", "/extras/trips/", "Trips"), ("episodes", "/extras/episodes/rhobh/season-1/", "Episodes"),
       ("tonight", "/", "Tonight")]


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
WORDS = {n: w for n, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
PLAY = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M3 1.8v8.4L10 6z" fill="currentColor"/></svg>'


def long_date(iso):
    y, m, d = map(int, iso.split("-"))
    return f"{MONTHS[m - 1]} {d}, {y}"


def pick_html(r):
    e, f = r["ep"], r["fr"]
    where = f"{f['short']} · Season {e['season']}, Episode {e['number']}"
    foot = ""
    if r["watch"]:
        label = f"Watch {f['short']} Season {e['season']} Episode {e['number']}, {e['title']}, on Peacock"
        foot += f'<a class="pkw" href="{E(r["watch"])}" aria-label="{E(label)}">{PLAY}Watch on Peacock</a>'
    foot += '<p class="src">Sources: ' + " · ".join(f'<a href="{E(u)}">{E(t)}</a>' for u, t in r["sourceLinks"]) + "</p>"
    return (f'<article class="pick glass rv" id="pick-{r["playlistRank"]}">\n'
            f'  <div class="pick-top"><span class="pick-n" aria-hidden="true">{r["playlistRank"]:02d}</span><p class="pick-meta">'
            f'<i style="background:var({f["colorToken"]})" aria-hidden="true"></i>{E(where)}<span class="sep"> · </span>'
            f'<span class="aired">First aired {long_date(e["aired"])}</span></p></div>\n'
            f'  <h3>{E(e["title"])}</h3>\n'
            f'  <p class="pick-b">{E(r["blurb"])}</p>\n'
            f'  <div class="pick-foot">{foot}</div>\n'
            f'</article>')


def christmas_tokens(data, today):
    x = bundle.christmas(data, today)
    rows = "".join(
        f'<li><span class="n">{r["playlistRank"]}</span><div><b>{E(r["ep"]["title"])}</b><span class="m">'
        f'{E(r["fr"]["short"])} · S{r["ep"]["season"]} E{r["ep"]["number"]} · {E(r["holidayLabel"])} · {r["ep"]["aired"][:4]}</span>'
        f'<span class="d">{E(r["hook"])}</span></div></li>' for r in x["rows"])
    faq = "".join(f'<details class="glass"><summary>{E(q["q"])}</summary><p>{E(q["a"])}</p></details>' for q in x["faq"])
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in x["faq"]]}
    return {"picks_html": "\n".join(pick_html(r) for r in x["picks"]), "alllist": f'<ol class="alllist">{rows}</ol>',
            "faq": faq, "faq_jsonld": f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>',
            "holiday_count": x["count"], "picks_count": len(x["picks"]), "holiday_franchises": x["franchises"]}


def hub_tokens(data):
    h = bundle.hub(data)
    rail = "".join(
        f'<a class="card glass" href="{i["href"]}"><span class="code">{E(i["fr"]["short"])} · S{i["ep"]["season"]} E{i["ep"]["number"]} · {i["ep"]["aired"][:4]}</span>'
        f'<h3>{E(i["ep"]["title"])}</h3><p>{E(i["why"])}</p><span class="star" style="align-self:flex-start;margin-top:auto">Iconic</span></a>'
        for i in h["iconic"])
    t = {k: v for k, v in h.items() if not isinstance(v, (list, dict))}
    t.update({"episodes_fmt": f"{h['episodes']:,}", "hours_fmt": f"{h['hours']:,}", "trips_fmt": f"{h['trips']:,}",
              "picks_word": WORDS.get(h["picks"], h["picks"]), "iconic_rail": rail})
    return t


def tokens(data, today):
    t = {}
    t.update(christmas_tokens(data, today))
    t.update(hub_tokens(data))
    t["watch_D"] = json.dumps(bundle.watch_D(data), ensure_ascii=False, separators=(",", ":"))
    return t


def fill(text, t, where):
    def sub(m):
        if m.group(1) not in t:
            raise SystemExit(f"{where}: unknown token {{{{{m.group(1)}}}}}")
        return str(t[m.group(1)])
    return re.sub(r"\{\{(\w+)\}\}", sub, text)


def build(today=None):
    """Return {path relative to the repo root: content} for every generated Extras file."""
    today = today or datetime.date.fromisoformat(os.environ.get("EXTRAS_TODAY") or datetime.date.today().isoformat())
    data = bundle.load_all()
    t = tokens(data, today)
    out = {"extras/data/trips.json": json.dumps(bundle.trips_legacy(data), ensure_ascii=False, indent=1)}
    src = os.path.join(HERE, "src")
    for name in sorted(os.listdir(src)):
        if not name.endswith(".html"):
            continue
        raw = fill(open(os.path.join(src, name), encoding="utf-8").read(), t, name)
        top, rest = raw.split("@@head", 1)
        head, body = rest.split("@@body", 1)
        meta = {}
        for line in top.strip().splitlines():
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
        out[os.path.join(meta["out"].lstrip("/"), "index.html")] = page(meta, head, body)
    return out, data, today


def main():
    root = os.path.dirname(HERE)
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
