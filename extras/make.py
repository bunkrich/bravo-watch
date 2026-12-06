"""Builds the Clubhouse Extras pages (v1 prototype).

Each page's source is extras/src/<name>.html: a few `key: value` lines, then `@@head` (extra <head> tags,
page CSS), then `@@body` (the page). This script wraps every page in the shared head, nav and footer so all
Extras pages look the same, and writes <out>/index.html. Run: python3 extras/make.py

It is separate from build.py on purpose: the daily refresh never touches Extras, and Extras never touches
the schedule data.
"""
import os, re, html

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
<nav class="xnav" aria-label="Clubhouse Extras"><div class="wrap"><a class="brand" href="/extras/"><i aria-hidden="true"></i><span>Clubhouse Extras</span></a><div class="links">{links}</div><button class="themebtn" type="button" aria-label="Theme"></button></div></nav>
<main id="main">
{body.strip()}
</main>
<footer class="xfoot"><div class="wrap"><nav aria-label="More from Clubhouse Tonight">{foot_links}</nav>
<p>Fan-made, not affiliated with Bravo, NBCUniversal or Peacock. No network logos, key art or cast photos; every summary and fact is in our own words with its source linked.</p>
{credits}
<p>Clubhouse Extras is a v1 prototype (Dec 2026). Part of <a href="/">Clubhouse Tonight</a>, the free Bravo schedule.</p></div></footer>
</body></html>
"""


def main():
    src = os.path.join(HERE, "src")
    root = os.path.dirname(HERE)
    for name in sorted(os.listdir(src)):
        if not name.endswith(".html"):
            continue
        raw = open(os.path.join(src, name), encoding="utf-8").read()
        top, rest = raw.split("@@head", 1)
        head, body = rest.split("@@body", 1)
        meta = {}
        for line in top.strip().splitlines():
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
        out = os.path.join(root, meta["out"].lstrip("/"), "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, "w", encoding="utf-8").write(page(meta, head, body))
        print("wrote", os.path.relpath(out, root))


if __name__ == "__main__":
    main()
