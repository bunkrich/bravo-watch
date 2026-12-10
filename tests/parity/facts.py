"""What the homepage tells a visitor, read off the HTML as a flat list of facts (PLAN 6.3).

Two readers, one vocabulary:

  v2(html)   reads the tags v2's render code puts on every fact: data-facts="<kind>" starts a record (a day, a row, a
             premiere card ...) and data-fact="<field>" marks one fact inside it. Nothing about v2's layout is known here,
             so a restyle cannot break the reader, and a fact that loses its tag goes missing and fails the comparison.
  v1(html)   reads the same facts off v1's markup (main's template.html), by its class names, and says them in v2's
             vocabulary. It is the only place that knows v1's layout. It goes away at cutover.

Both return [(path, value), ...], for example ("week/day[2026-12-09]/ep[1]/time", "8:00 PM").
differences(a, b) lists what one side says and the other does not.

Two audits close the gaps a reader could leave:
  unread(html)     words v1's page shows that the v1 reader did not read and that are not a known label. Without it,
                   a fact both readers miss (v1 shows it, v2 dropped it) would pass.
  untagged(html)   words v2's page shows outside any tagged fact that are not a known label. Without it, v2 could show
                   a fact v1 never had, untagged, and nothing would compare it.

What is NOT a fact (PLAN 6.3: order of sections, class names, wording of labels):
  - where on a row a status pill sits (v1: in the open panel; v2: on the collapsed row when the fact is not confirmed)
  - labels and headings v2 reworded on purpose. Each one is in SAME (src/checks/page_facts.py), both wordings side by side
  - "ET" after a time (v2 writes it everywhere; v1 only in some places). A time without it reads the same
"""
import datetime as dt
import os
import json
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from src.checks import dom, page_facts  # noqa: E402

say, v2 = page_facts.say, page_facts.tagged


# ------------------------------------------------------------------------------------------------------------- v1
class _Facts(list):
    """A list of facts that also remembers the raw strings its reader took off the page."""


class _Read(list):
    pass


def _dmd(iso):
    d = dt.date.fromisoformat(iso)
    return d.strftime("%a, %b ") + str(d.day)          # Wed, Dec 9


def v1(html):
    """The same facts off v1's homepage (main's template.html), said in v2's vocabulary.
    Every class name v1's script writes into a row, a card or a drawer is read here; a fact v1 shows in a place this
    reader does not know would be missing from the list, and v2 stating it would then fail the comparison."""
    root = html if isinstance(html, dom.Node) else dom.parse(html)
    out = _Facts()
    read = out.read = _Read()   # every string the reader took off the page, for the unread() audit

    def add(path, value):
        read.append(value or "")
        v = say(path, value) if value is not None else ""
        if v:
            out.append((path, v))

    def link(path, a):
        if a is not None:
            add(path, a.text)
            if a.get("href"):
                out.append((path + "@", a.get("href")))

    def pills(node):
        got = [p.text for p in node.all(".pill")]
        read.extend(got)
        return got

    not_pill = lambda n: "pill" in n.classes

    top = root.one("#upd")
    add("updated", top.text if top else "")
    h = root.one("#wkH")
    add("h1", h.text if h else "")
    pressed = root.one(".seg button[aria-pressed=true]")
    bravo = pressed is None or pressed.get("data-v") != "peacock"
    # v2 prints the TV day above the heading and repeats each row's day and time inside its open panel. v1 states both
    # once (the Tonight card's date; the card's date and the row's time), so the same facts are said here from those.
    tonight = root.one("#days article.day.now")
    if tonight is not None:
        out.append(("today", _dmd(tonight.get("data-date"))))

    # ---- the week ----
    for day in root.all("#days article.day"):
        base = f"week[1]/day[{day.get('data-date')}]"
        head = day.one(".dh")
        add(base + "/label", head.one("b").text)
        q = head.one(".nn")
        add(base + "/quiet", q.text if q else "")
        add(base + "/date", head.one(".dd").text)
        n = {"ep": 0, "ww": 0, "as": 0, "off": 0}
        for row in day.children():
            if "wwq" in row.classes:   # a week WWHL is off the air
                n["off"] += 1
                r = f"{base}/off[{n['off']}]"
                line = row.one("div div")
                add(r + "/text", re.sub(r"^WWHL · ", "", line.text))
                for st in pills(row):
                    add(r + "/status", st)
                continue
            if "row" not in row.classes:
                continue
            nm = row.one(".nm")
            vh = [x.text for x in nm.all(".vh")]
            name = nm.text_of(skip=lambda x: "vh" in x.classes)
            kind = "ww" if any(x.startswith("WWHL") for x in vh) else "as" if name.endswith(" After Show") else "ep"
            n[kind] += 1
            r = f"{base}/{kind}[{n[kind]}]"
            tm = row.one(".tm")
            clock = tm.text_of(skip=lambda x: "ovn" in x.classes or "onair" in x.classes)
            read.append(tm.text)
            add(r + "/time", clock)
            on = row.one(".onair")
            add(r + "/onnow", on.text if on else "")
            ds = row.one(".ds").children("span")
            desc = ds[0].text_of(skip=not_pill) if ds else ""
            at = _dmd(day.get("data-date"))
            if kind == "ww":
                out.append((r + "/show", "WWHL"))
                add(r + "/guests", name)
                if desc.startswith("Late "):      # an after-midnight airing: "Late Wed · airs Thu 3:00 AM ET"
                    add(r + "/when", desc)
                elif bravo:
                    out.append((r + "/at", at + (" · " + clock if clock else "")))
            else:
                add(r + "/show", name)
                if kind == "ep":
                    add(r + "/desc", desc)
                    if bravo:
                        out.append((r + "/at", at + " · " + ("time TBA" if clock in ("", "TBA") else clock)))
            for st in pills(row):
                add(r + "/status", st)
            more = row.one(".more")
            if kind == "ep":
                fn = more.one(".fn")
                add(r + "/full", fn.text if fn else "")
                syn = more.one(".syn")
                add(r + "/syn", syn.text if syn else "")
            aired = more.one(".aired")
            add(r + "/aired", aired.text if aired else "")
            for a in more.all(".pk"):
                words = a.text
                if words in ("Watch online", "Where to watch"):
                    link(r + "/online", a)
                    continue
                link(r + "/pk", a)
                if words == "Peacock · already streaming":
                    add(r + "/already", "Already on Peacock")
            link(r + "/page", more.one("a.intl"))

    # ---- the weekly lineup ----
    lu = root.one("#lu")
    add("lineup[1]/h2", root.one("#luT").text)
    for lr in lu.all(".lr"):
        dn = lr.one(".dn").text
        base = f"lineup[1]/lu[{dn}]"
        if "now" in lr.classes:
            add(base + "/today", dn)
        none = lr.one(".none")
        add(base + "/none", none.text if none else "")
        for i, sl in enumerate(lr.all(".sl"), 1):
            r = f"{base}/slot[{i}]"
            add(r + "/time", sl.one(".tm").text)
            who = sl.one(".who")
            a = who.one("a.pl")
            if a is not None:
                link(r + "/name", a)
            else:
                add(r + "/name", who.one("b").text)
            add(r + "/season", who.one(".ss").text)
            em = who.one("em")
            add(r + "/note", em.text if em else "")
            link(r + "/pk", sl.one("a.pk"))
    add("lineup[1]/note", lu.one("p.note").text)

    # ---- Coming Up: premiere cards ----
    cards = root.all("#prem article.prem")
    for i, c in enumerate(cards, 1):
        r = f"coming[1]/prem[{i}]"
        add(r + "/title", c.one("h3").text)
        add(r + "/when", c.one(".ph .ds").text)
        add(r + "/count", c.one(".cd").text)
        for j, li in enumerate(c.all("ul.list li"), 1):
            add(f"{r}/item[{j}]/k", li.one("b").text)
            add(f"{r}/item[{j}]/v", li.one("span").text)
        for st in pills(c):
            add(r + "/status", st)
        for x in c.all(".metaln .pk"):
            if "trl" in x.classes:
                link(r + "/trailer", x)
            else:
                add(r + "/early", x.text)
    if not cards:
        none = root.one("#prem p.sub")
        add("coming[1]/none", none.text if none else "")

    # ---- the drawers ----
    def source(path, node):
        link(path + "/src", node.one("a.srcl"))

    reunions = events = 0
    for ru in root.all("#s-reunion .ru"):
        is_event = bool(ru.one(".badge").children("svg"))
        ds = ru.one(".ds")
        if is_event:
            events += 1
            r = f"coming[1]/event[{events}]"
            when = ds.children("b")
            add(r + "/date", when[0].text if when else "")
            add(r + "/text", re.sub(r"^· ", "", ds.text_of(skip=lambda x: x.tag == "b")))
            read.append(ds.text_of(skip=lambda x: x.tag == "b"))
        else:
            reunions += 1
            r = f"coming[1]/reunion[{reunions}]"
            add(r + "/text", ds.text)
        add(r + "/title", ru.one(".nm").text)
        for st in pills(ru):
            add(r + "/status", st)
        source(r, ru)
    for i, li in enumerate(root.all("#s-radar .feed li"), 1):
        r = f"coming[1]/radar[{i}]"
        add(r + "/title", li.one(".v").text)
        read.append(li.one(".k").text)
        text, _, st = li.one(".k").text.rpartition(" · ")
        add(r + "/text", text)
        add(r + "/status", st)
        source(r, li)
    for i, li in enumerate(root.all("#s-changes .feed li"), 1):
        r = f"notes[1]/change[{i}]"
        read.append(li.one(".k").text)
        when, _, st = li.one(".k").text.rpartition(" · ")
        add(r + "/when", when)
        add(r + "/status", st)
        add(r + "/text", li.one(".v").text)
        source(r, li)
    for i, a in enumerate(root.all("#s-after article.as"), 1):
        r = f"notes[1]/aftershow[{i}]"
        add(r + "/title", a.one("h3").text)
        add(r + "/state", a.one(".st").text)
        dd = a.all("dl.kv dd")
        for name, cell in zip(("when", "where", "next"), dd):
            add(f"{r}/{name}", cell.text)
        add(r + "/note", a.one("p.note").text)
        for st in pills(a):
            add(r + "/status", st)
    for i, li in enumerate(root.all("#s-history .hist li"), 1):
        r = f"notes[1]/hist[{i}]"
        add(r + "/date", li.one(".hd").text)
        hn = li.one(".hn")
        a = hn.one("a")
        if a is not None:
            link(r + "/name", a)
        else:
            add(r + "/name", hn.text)
        add(r + "/what", li.one(".hs").text)
    for i, sp in enumerate(root.one("#s-src .legend").children("span"), 1):
        r = f"about[1]/legend[{i}]"
        for st in pills(sp):
            add(r + "/status", st)
        add(r + "/means", sp.text_of(skip=not_pill))
    for i, a in enumerate(root.all("#s-src .src a"), 1):
        link(f"about[1]/source[{i}]/src", a)
    for a in root.all("#covered a"):
        out.append(("about[1]/show@", a.get("href")))
    for p in root.all("footer p.fine"):
        b = p.children("b")
        if b and b[0].text.startswith("What's listed"):
            add("about[1]/rule", p.text_of(skip=lambda x: x.tag == "b"))
    return out


# ---------------------------------------------------------------------------------------------------------- audits
def _words(node, skip):
    for k in node.kids:
        if isinstance(k, str):
            t = " ".join(k.split())
            if t:
                yield t, node
        elif k.tag in dom.UNSEEN or k.hidden or skip(k):
            continue
        else:
            yield from _words(k, skip)


# Words that are labels on v1's page, not facts: headings, buttons, and the fixed lines v1 wrote into every row.
V1_LABEL_PARTS = lambda k: (k.tag in ("summary", "h2", "dt") or k.get("id") in ("cal", "s-extras") or "badge" in k.classes or "vh" in k.classes
                            or "seg" in k.classes or "wkc" in k.classes)
V1_LABELS = {"·", "WWHL", "Watch What Happens Live", "Watch What Happens Live · guests not announced yet", "Online only · BravoTV.com + YouTube"}
V1_LABEL_RX = re.compile(r"^On Peacock the morning after .+$")


def unread(html, facts_list=None):
    """Words v1's <main> shows that the v1 reader did not read and that are not a known label."""
    root = html if isinstance(html, dom.Node) else dom.parse(html)
    got = facts_list if facts_list is not None else v1(root)
    blob = "\n".join(" ".join(x.split()) for x in got.read)
    main = root.one("main")
    if main is None:
        return ["v1's page has no <main>"]
    out = []
    for t, node in _words(main, V1_LABEL_PARTS):
        if t in V1_LABELS or V1_LABEL_RX.match(t) or t in blob:
            continue
        out.append(f"main shows {t[:80]!r} (in <{node.tag} class=\"{' '.join(node.classes)}\">) and no reader reads it")
    return out


# Words that are labels on v2's page, not facts.
def _v2_label(k):
    if k.get("data-fact") is not None:
        return True                                   # a tagged fact: the comparison has it
    if k.tag == "summary" or k.get("id") in ("s-extras", "pastB", "calSt") or {"badge", "seg", "cal", "lede"} & set(k.classes):
        return True
    if k.tag == "h2" and "sec" in k.classes:          # a section's heading. A day's name is an <h2> too, and every word in it must be tagged
        return True
    if k.tag == "p" and "full" in k.classes:          # "Watch What Happens Live with Andy Cohen" in a WWHL row (an episode's full name is tagged)
        return True
    if k.tag == "b" and k.parent is not None and "lu-day" in k.parent.classes:   # a lineup day's name; the record's key carries it
        return True
    return False


V2_LABELS = {"·", "When", "Where", "Next", "WWHL", "late night", "online", "Online only · BravoTV.com + YouTube",
             "What this page covers, and where every fact comes from."}
V2_LABEL_RX = re.compile(r"^On Peacock the morning after .+$")


def untagged(html):
    """Words v2's <main> shows outside any tagged fact that are not a known label."""
    root = html if isinstance(html, dom.Node) else dom.parse(html)
    main = root.one("main")
    if main is None:
        return ["v2's page has no <main>"]
    out = []
    for t, node in _words(main, _v2_label):
        if t in V2_LABELS or V2_LABEL_RX.match(t):
            continue
        out.append(f"v2 shows {t[:80]!r} (in <{node.tag} class=\"{' '.join(node.classes)}\">) with no data-fact tag, so nothing compares it with main")
    return out


def links(html):
    """Every address the page links to (not the jumps inside the page), as a set."""
    root = html if isinstance(html, dom.Node) else dom.parse(html)
    return {a.get("href") for a in root.all("a[href]") if a.get("href") and not a.get("href").startswith("#")}


V2_ONLY_LINKS = {"/": "v2's bar and footer link home; v1's brand link jumped to the top of the same page"}


def differences(a, b, a_name="main", b_name="v2"):
    """Facts one side states and the other does not. Order inside a record does not matter; how many times does."""
    from collections import Counter
    ca, cb = Counter(a), Counter(b)
    out = [f"only {a_name} says {p} = {v!r}" for (p, v), n in sorted((ca - cb).items()) for _ in range(n)]
    out += [f"only {b_name} says {p} = {v!r}" for (p, v), n in sorted((cb - ca).items()) for _ in range(n)]
    return out


def compare_pages(main_html, v2_html):
    """Everything that differs between main's homepage and v2's, as a list of sentences. Empty = the same facts."""
    A, B = dom.parse(main_html), dom.parse(v2_html)
    try:
        fa = v1(A)
    except (AttributeError, IndexError, KeyError, TypeError, ValueError) as e:
        # a part of main's page the reader expects is not there: a failure to report, never a crash and never a pass
        return [f"main's page could not be read ({type(e).__name__}: {e}): a part the v1 reader expects is missing, so nothing was compared"]
    fb = v2(B)
    if len(fa) < 40 or len(fb) < 40:
        return [f"too few facts were read to compare anything (main {len(fa)}, v2 {len(fb)}): a reader has lost the page"]
    out = differences(fa, fb)
    out += unread(A, fa)
    out += untagged(B)
    la, lb = links(A), links(B)
    out += [f"main links to {u} and v2 does not" for u in sorted(la - lb)]
    out += [f"v2 links to {u} and main does not (a link v2 adds must be listed in V2_ONLY_LINKS with its reason)" for u in sorted(lb - la - set(V2_ONLY_LINKS))]
    return out


# ------------------------------------------------------------------------------------------------------- the head
# What a search engine, a share card or a phone's Home Screen reads is in <head>, not on the page. v2's must say what
# main's says, tag for tag, except for these three, which the new look changes on purpose (PLAN 2.7.7, DESIGN.md):
HEAD_BY_DESIGN = {
    "link stylesheet": "v2's styles are a shared file; v1's were inside the page",
    "meta color-scheme": "v2 follows the device's light or dark theme; v1 was dark only",
    "meta theme-color": "one colour per theme, each the page's own background",
}


def head(html):
    """The <head> as {kind: [values]}: the title, every <meta> by its name or property, every <link> by its rel, the
    JSON-LD blocks (parsed, so spacing does not count), and the page's language."""
    root = html if isinstance(html, dom.Node) else dom.parse(html)
    every = lambda tag: [n for n in root.walk(False) if n.tag == tag]
    inner = lambda n: "".join(k for k in n.kids if isinstance(k, str))
    out = {"title": [" ".join(inner(n).split()) for n in every("title")], "html lang": [n.get("lang") for n in every("html")]}
    for n in every("meta"):
        key = n.get("name") or n.get("property") or n.get("http-equiv") or ("charset" if n.get("charset") else "?")
        out.setdefault("meta " + key, []).append(n.get("content", n.get("charset")))
    for n in every("link"):
        out.setdefault("link " + (n.get("rel") or "?"), []).append(n.get("href"))
    for n in every("script"):
        if (n.get("type") or "").lower() == "application/ld+json":
            try:
                out.setdefault("json-ld", []).append(json.dumps(json.loads(inner(n)), sort_keys=True, ensure_ascii=False))
            except ValueError:
                out.setdefault("json-ld", []).append("not valid JSON: " + inner(n)[:80])
    return out


def head_differences(main_html, v2_html):
    a, b = head(main_html), head(v2_html)
    if not a["title"] or not b["title"]:
        return ["the page's <head> could not be read (no title found)"]
    out = []
    for kind in sorted(set(a) | set(b)):
        if kind in HEAD_BY_DESIGN or a.get(kind) == b.get(kind):
            continue
        if kind not in b:
            out.append(f"head: main has <{kind}> {a[kind]} and v2 has none")
        elif kind not in a:
            out.append(f"head: v2 adds <{kind}> {b[kind]}, which main does not have (a tag v2 adds on purpose goes in HEAD_BY_DESIGN with its reason)")
        else:
            out.append(f"head: <{kind}> differs: main {a[kind]}, v2 {b[kind]}")
    return out


def homepage(path, main_bytes, v2_bytes):
    """The manifest's "homepage" reader: main's baked page against v2's built page (the Bravo view at the build's
    moment), and the two pages' <head> tag for tag."""
    a, b = main_bytes.decode("utf-8", "replace"), v2_bytes.decode("utf-8", "replace")
    return compare_pages(a, b) + head_differences(a, b)


READERS = {"homepage": homepage}


if __name__ == "__main__":
    text = open(sys.argv[2], encoding="utf-8").read()
    for p, v in (v2 if sys.argv[1] == "v2" else v1)(text):
        print(f"{p} = {v}")
