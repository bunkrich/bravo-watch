"""The five Extras pages v2 builds (PLAN section 8, Phase 4A): the hub, the Iconic page, the Christmas guide, the
RHOBH Season 1 episode guide and Trip Atlas.

Everything is held against one real v2 build of the Dec 8 fixture day at 3:00 PM ET (never today's data):

1. As built. The five pages are v2's, each under 12,000 bytes with a title of 62 characters or fewer, with the share
   tags every public page has; the day-one list of known failures is empty; the sitemap holds their addresses; the
   theme switch and light-dark() are gone; the episode guide holds every episode in its HTML.
2. The rules. N13 (the worker saves Extras when it is visited), N08 (Peacock buttons and folds), N20 (the franchise
   colours), N01, N02 and N06 are each made to fail on purpose, and the message is checked by pattern.
3. The builder. It stops on a franchise with no colours and on a build ID that is not one.
4. The browser. Trip Atlas is opened in headless Chrome: a stop that is not confirmed gets no pin until
   "+ Unverified", the three doubtful pins named in the plan are not drawn, and the pins, the list and the sheet work
   from the keyboard (the walk-through in docs/v2/BUILD-LOG.md, step by step). The episode guide opens the fold an
   address names. Umami is never loaded: a stand-in collects the calls, and every host name answers from this machine.

That v2's pages say what main's say is parity's job (tests/parity/run.py: facts.EXTRAS and check_extras_views).
The browser tests need headless Chrome; without one they are skipped (the CI workflow has one).
"""
import contextlib
import gzip
import html as html_lib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.path.insert(0, os.path.join(ROOT, "tests", "parity"))

import run as parity  # noqa: E402
from parity import draw  # noqa: E402
from src.build import extras  # noqa: E402
from src.checks import day_one, dom, output  # noqa: E402
from src.data import loader  # noqa: E402

DAY = os.path.join(ROOT, "tests", "fixtures", "day-dec08")
NOW = "2026-12-08T15:00:00-05:00"
HAVE_CHROME = draw.browser() is not None
HUB, ICONIC, XMAS, EPISODES, TRIPS = extras.PAGES
DOUBTFUL = ["rhoa-6-061", "rhony-9-041", "rhony-6-032"]   # PLAN Phase 4: the three doubtful pins
TITLES = {HUB: "Clubhouse Extras: Real Housewives Watch Guide, Trip Map & More",
          ICONIC: None, XMAS: None,
          EPISODES: "RHOBH Season 1 Episode Guide: Every Episode, Places, Fun Facts", TRIPS: None}
PROOF = []
S = {}


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def setUpModule():
    """One v2 build of the fixture day, from this working tree, with the clock frozen."""
    S["tmp"] = tempfile.mkdtemp(prefix="ct-extras-")
    site = os.path.join(S["tmp"], "site")
    parity.clone("HEAD", site)
    parity.overlay_working_tree(site)
    parity.apply_fixture(DAY, site)
    parity.commit_copy(site)
    b = parity.run_build(site, NOW, "v2")
    if not b["ok"]:
        raise RuntimeError("the fixture day did not build:\n" + b["out"][-1500:])
    S["site"] = site


def tearDownModule():
    shutil.rmtree(S.get("tmp", ""), ignore_errors=True)
    if len(PROOF) < 10:
        return   # only write the table from a full run
    os.makedirs(os.path.join(ROOT, ".parity"), exist_ok=True)
    cell = lambda x: str(x).replace("|", "¦")
    with open(os.path.join(ROOT, ".parity", "proof-extras-pages.md"), "w", encoding="utf-8") as f:
        f.write("# The Extras pages v2 builds: each rule failing on purpose (Phase 4A)\n\n"
                "The Dec 8 fixture day at 3:00 PM ET. Made by tests/test_extras_pages.py.\n\n| Rule | What was broken on purpose | What the check said |\n|---|---|---|\n"
                + "\n".join(f"| {r} | {cell(w)} | `{cell(s)}` |" for r, w, s in PROOF) + "\n")


class Site(unittest.TestCase):
    @property
    def site(self):
        return S["site"]

    def page(self, name):
        return read(os.path.join(self.site, name))

    @contextlib.contextmanager
    def changed(self, name, change):
        """Change one file of the built site, then put it back."""
        full = os.path.join(self.site, name)
        before = read(full)
        after = change(before)
        self.assertNotEqual(before, after, f"the change did not alter {name}")
        write(full, after)
        try:
            yield
        finally:
            write(full, before)

    def swap(self, old, new, count=1):
        def change(s):
            self.assertGreaterEqual(s.count(old), 1, f"the file does not hold {old!r}")
            return s.replace(old, new, count)
        return change

    def says(self, rule, what, problems, want):
        hit = [m for m in problems if re.search(want, m)]
        self.assertTrue(hit, f"{rule} did not say it. It said: {problems}")
        self.assertTrue(all(m.startswith(rule + " ") for m in hit), hit)
        PROOF.append((rule, what, hit[0][:260]))


# ------------------------------------------------------------------------------------------------------ as built
class AsBuilt(Site):
    def test_the_five_pages_are_v2s(self):
        self.assertEqual(output.EXTRAS, extras.PAGES, "the checks and the builder name the same five pages")
        self.assertEqual(output.EXTRAS_ONLY, ["assets/" + f for f in extras.ASSETS])
        mine = output.migrated(self.site)
        for f in extras.PAGES:
            self.assertIn(f, mine)
            self.assertTrue(os.path.isfile(os.path.join(self.site, f)), f)
            self.assertNotIn(f, dict(output.show_pages(self.site)), f"{f} is not a show's schedule")
            self.assertNotIn(f, output.UNLISTED, f"{f} is a public page")
            self.assertRegex(self.page(f), r'<html lang="en" data-build="[0-9a-f]{12}">')

    def test_every_rule_passes_to_begin_with(self):
        for rule in (output.share_tags, output.analytics, output.events, output.nosnippet, output.sw_handover, output.contrast,
                     output.json_ld, output.noindex, output.own_hosts_only, output.no_cookies, output.js_syntax):
            self.assertEqual(rule(self.site), [], rule.__name__)

    def test_the_day_one_list_is_empty_and_nothing_needs_it(self):
        """R-11: the list of failures known on day one was five rows, all for these pages. It is empty, and the size
        and title checks pass for every page in every folder without it."""
        self.assertEqual(day_one.KNOWN, [])
        self.assertEqual([m[-1] for m in output.sizes(self.site)], [])
        self.assertEqual([m[-1] for m in output.titles(self.site)], [])
        self.assertEqual(output.apply_day_one(output.sizes(self.site) + output.titles(self.site), live=True), [], "nothing left to clear before going live")

    def test_each_page_is_under_12000_bytes_with_a_title_of_62_characters_or_fewer(self):
        for f in extras.PAGES:
            raw = self.page(f).encode("utf-8")
            self.assertLessEqual(len(gzip.compress(raw, 9)), output.PAGE_BUDGET, f)
            title = html_lib.unescape(re.search(r"<title>(.*?)</title>", raw.decode()).group(1))
            self.assertLessEqual(len(title), output.TITLE_MAX, f"{f}: {title}")
            if TITLES[f]:
                self.assertEqual(title, TITLES[f])
        self.assertRegex(html_lib.unescape(re.search(r"<title>(.*?)</title>", self.page(XMAS)).group(1)),
                         r"^Real Housewives Christmas Episodes: \d+ to Watch, Plus All \d+$")
        for f, cap in output.DATA_BUDGET.items():   # the two data files load after first paint and have budgets of their own
            self.assertLessEqual(len(gzip.compress(self.page(f).encode("utf-8"), 9)), cap, f)

    def test_the_sitemap_holds_their_addresses(self):
        sm = self.page("sitemap.xml")
        for u in ("/extras/", "/extras/iconic/", "/extras/watch/christmas/", "/extras/episodes/rhobh/season-1/", "/extras/trips/"):
            self.assertIn(f"<loc>https://clubhousetonight.com{u}</loc>", sm)

    def test_they_sit_on_the_shared_system(self):
        """The shared bar with Tonight and Extras, the shared footer, the shared stylesheet and script; the Extras
        stylesheet on top; no theme switch (D-11); no light-dark(); nothing of v1's Extras look."""
        css = read(os.path.join(self.site, "assets", "extras.css"))
        self.assertNotIn("light-dark(", css)
        self.assertNotIn("prefers-color-scheme:light", css.replace(" ", ""), "the light theme is the default; only dark is a media query")
        for f in extras.PAGES:
            page = self.page(f)
            root = dom.parse(page)
            build = re.search(r'data-build="([0-9a-f]{12})"', page).group(1)
            for need in (f'href="/assets/site.css?v={build}"', f'href="/assets/extras.css?v={build}"', f'src="/assets/site.js?v={build}"'):
                self.assertIn(need, page, f)
            for gone in ("themebtn", "/extras/ui/", "light-dark(", 'class="xnav"', 'class="xfoot"', "v1 prototype"):
                self.assertNotIn(gone, page, f"{f} still carries v1's {gone}")
            areas = [(a.text, a.get("aria-current")) for a in root.walk(False) if a.tag == "a" and a.parent.tag == "nav" and "area" in a.parent.classes]
            self.assertEqual([x[0] for x in areas], ["Tonight", "Extras"], f)
            self.assertIn(("Extras", "page"), areas, f"{f}: the bar's switch does not mark Extras")
            marked = [a.get("href") for a in root.walk(False) if a.tag == "a" and a.get("aria-current") == "page" and a.inside("nav") is not None and a.get("href", "").startswith("/extras/")]
            self.assertIn("/" + f[:-len("index.html")], marked, f"{f}: the Extras menu does not mark the page it is on")
            self.assertEqual(len([n for n in root.walk(False) if n.tag == "footer"]), 1, f)
            self.assertEqual(len([n for n in root.walk(False) if n.tag == "h1"]), 1, f)
        self.assertIn(f'src="/assets/trips.js?v={build}" defer', self.page(TRIPS))
        for f in (HUB, ICONIC, XMAS, EPISODES):
            self.assertNotIn("/assets/trips.js", self.page(f), f"{f} has no map and must not load its script")

    def test_no_name_or_tool_credit_in_the_footer(self):
        for f in extras.PAGES:
            foot = re.search(r"<footer\b.*?</footer>", self.page(f), re.S).group(0)
            for word in ("Brent", "vibe", "Claude", "AI-"):
                self.assertNotIn(word, foot, f)
            self.assertIn("ffiliated with Bravo", foot, f)

    def test_v1s_sources_are_gone_and_make_py_is_still_the_entry_point(self):
        for f in ("hub", "iconic", "christmas", "cards", "trips"):
            self.assertFalse(os.path.exists(os.path.join(self.site, "extras", "src", f + ".html")), f)
        for f in ("watch.html", "_franchise.html"):   # Phase 4B's
            self.assertTrue(os.path.isfile(os.path.join(self.site, "extras", "src", f)), f)
        env = {**os.environ, "EXTRAS_TODAY": "2026-12-08"}
        env.pop("CT_BUILD", None)
        r = subprocess.run([sys.executable, "extras/make.py", "--check"], cwd=self.site, env=env, capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)   # on its own it takes the build ID from version.txt
        self.assertIn("up to date", r.stdout)

    def test_make_py_alone_needs_a_build_id(self):
        with self.changed("version.txt", lambda s: "not-a-build"):
            env = {**os.environ, "EXTRAS_TODAY": "2026-12-08"}
            env.pop("CT_BUILD", None)
            r = subprocess.run([sys.executable, "extras/make.py", "--check"], cwd=self.site, env=env, capture_output=True, text=True, timeout=120)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("version.txt holds no build ID", r.stdout + r.stderr)

    def test_the_franchise_colours_are_the_schedules_where_the_schedule_has_the_show(self):
        """One look per job: a show wears the same two colours on a schedule page and on an Extras page."""
        mine = {k: v for k, v in json.loads(read(os.path.join(ROOT, extras_shows()))).items() if not k.startswith("_")}
        by_code = {}
        for row in loader.data(self.site)["SHOWS"].values():
            by_code.setdefault(row[0], set()).add((row[1], row[2]))
        shared = [k for k, v in mine.items() if v[0] in by_code]
        self.assertGreaterEqual(len(shared), 3, "the fixture day's schedule carries several Real Housewives shows")
        for k in shared:
            self.assertIn((mine[k][1], mine[k][2]), by_code[mine[k][0]], f"{k}: Extras draws {mine[k][0]} in other colours than the schedule")
        self.assertEqual(len({v[0] for v in mine.values()}), len(mine), "each franchise has its own tile code")

    def test_the_episode_guide_holds_every_episode_in_its_html(self):
        """PLAN Phase 4: the cards are rendered at build, not only by JavaScript."""
        data = json.loads(read(os.path.join(ROOT, "src", "pages", "extras", "rhobh-s01.json")))
        root = dom.parse(self.page(EPISODES))
        folds = [n for n in root.walk(False) if n.tag == "details" and re.fullmatch(r"e\d+", n.get("id") or "")]
        self.assertEqual([n.get("id") for n in folds], ["e%d" % e["e"] for e in data["episodes"]])
        self.assertEqual(len(folds), 17)
        for n, e in zip(folds, data["episodes"]):
            text = n.text
            for need in [e["title"], e["logline"], e["drama"]] + [x["text"] for x in e["facts"]] + [x["name"] for x in e["locations"]] + e["cast"]:
                self.assertIn(" ".join(need.split()), text, f"episode {e['e']}")
            self.assertEqual(n.get("data-track"), "section_open")
        bars = [b for b in root.walk(False) if b.tag == "span" and b.get("role") == "img" and re.fullmatch(r"Episode \d+: [\d.]+ million viewers", b.get("aria-label") or "")]
        self.assertEqual(len(bars), 17, "the chart: one bar an episode, each with its number in words")
        self.assertEqual([a for a in root.walk(False) if a.tag == "a" and re.fullmatch(r"#e\d+", a.get("href") or "")], [],
                         "a bar is not a link: 17 on a phone are too narrow to tap (Lighthouse's target-size audit)")
        heads = [n.tag for n in root.walk(False) if n.tag in ("h1", "h2", "h3", "h4", "h5")]
        self.assertEqual(heads[0], "h1")
        self.assertFalse([b for a, b in zip(heads, heads[1:]) if int(b[1]) > int(a[1]) + 1], "no heading level is skipped")
        self.assertNotIn('id="data"', self.page(EPISODES), "the data is not shipped to the browser a second time")
        scripts = [s for s in re.findall(r"<script\b[^>]*>(.*?)</script>", self.page(EPISODES), re.S) if s.strip() and "@context" not in s]
        self.assertLess(sum(len(s) for s in scripts), 900, "the page's own script only opens the fold an address names")

    def test_no_page_skips_a_heading_level_and_a_peacock_button_s_name_starts_with_its_words(self):
        """Two things Lighthouse found on Dec 11, held here so they stay fixed: a heading two levels below the one
        before it, and a button whose spoken name did not hold the words printed on it (WCAG 2.5.3)."""
        for name in output.EXTRAS:
            root = dom.parse(self.page(name))
            heads = [n.tag for n in root.walk(False) if n.tag in ("h1", "h2", "h3", "h4", "h5")]
            self.assertEqual(heads.count("h1"), 1, name)
            self.assertFalse([(a, b) for a, b in zip(["h0"] + heads, heads) if int(b[1]) > int(a[1]) + 1], f"{name}: a heading level is skipped")
            for a in root.walk(False):
                if a.tag == "a" and "pk" in (a.get("class") or "").split() and a.get("aria-label"):
                    words = re.sub(r"[^a-z ]", "", a.text.lower()).strip()
                    self.assertIn(words, a.get("aria-label").lower(), f"{name}: the button says '{words}' but is named '{a.get('aria-label')}'")
        self.assertNotIn('role="tooltip"', self.page(TRIPS), "the pointer label repeats what each pin and row already says; an empty tooltip has no name")

    def test_the_christmas_page_is_main_s_content_on_the_shared_look(self):
        sys.path.insert(0, os.path.join(ROOT, "scripts", "extras"))
        import bundle
        import datetime
        x = bundle.christmas(bundle.load_all(), datetime.date(2026, 12, 8))
        page, root = self.page(XMAS), dom.parse(self.page(XMAS))
        self.assertIn('<body class="holiday"', page.replace("  ", " "))
        picks = [n for n in root.walk(False) if n.tag == "article" and "pick" in n.classes]
        self.assertEqual(len(picks), len(x["picks"]))
        buttons = [a for a in root.walk(False) if a.tag == "a" and "pk" in a.classes]
        self.assertEqual(len(buttons), len([p for p in x["picks"] if p.get("watch")]), "a Peacock button only where main's rule allows one that day")
        for a in buttons:
            self.assertEqual(a.get("data-track"), "peacock")
            self.assertIn("peacocktv.com", a.get("href"))
            self.assertTrue(a.get("aria-label"), "a list of buttons that all say Watch on Peacock: each says which episode")
        self.assertEqual(len([n for n in root.walk(False) if n.tag == "li" and n.inside("ol") is not None and "rank" in n.inside("ol").classes]), x["count"])
        ld = [json.loads(s) for s in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)]
        self.assertTrue([b for b in ld if b.get("@type") == "FAQPage"], "the Quick answers keep their FAQPage block")

    def test_trip_atlas_ships_a_shell_and_its_script_moved_out(self):
        page = self.page(TRIPS)
        inline = [s for s in re.findall(r"<script\b(?![^>]*\bsrc=)[^>]*>(.*?)</script>", page, re.S) if s.strip()]
        self.assertEqual(len(inline), 1, "one inline block: the franchise colours, as JSON")
        colours = json.loads(inline[0])
        self.assertEqual(sorted(colours), sorted(["RHOBH", "RHONY", "RHOA", "RHOSLC", "RHOP", "RHOC", "RHOM", "RHONJ", "RHOD", "RHUGT"]))
        self.assertLess(len(gzip.compress(page.encode(), 9)), 4500, "it was 12,633 bytes with its script inside")
        data = json.loads(self.page("extras/data/trips.json"))
        sure = [t for t in data["trips"] if t["status"] == "confirmed"]
        shown = sum(1 for t in sure for s in t["stops"] if s["status"] == "confirmed")
        hidden = sum(1 for t in sure for s in t["stops"] if s["status"] != "confirmed")
        self.assertIn(f'id="nS">{shown}<', page, "the tile is right before the script runs")
        self.assertIn(f'id="nH">{hidden} unverified pins hidden<', page)
        self.assertIn(f'id="nT">{len(sure)}<', page)

    def test_the_three_doubtful_pins_are_marked_unverified_in_the_data(self):
        """PLAN Phase 4 and R-12, with the status fields trips.json already had: no new field."""
        data = json.loads(self.page("extras/data/trips.json"))
        by = {t["id"]: t for t in data["trips"]}
        for tid in DOUBTFUL:
            self.assertEqual(by[tid]["status"], "confirmed", f"{tid}: the trip happened; only where its pin sits is in doubt")
            self.assertEqual([s["status"] for s in by[tid]["stops"]], ["unconfirmed"], tid)
        self.assertEqual(by["rhoc-6-080"]["status"], "title-only", "the one doubtful trip is hidden by default as a whole")
        self.assertEqual(set(by[DOUBTFUL[0]]["stops"][0]), {"name", "type", "lat", "lng", "precision", "status"} & set(by[DOUBTFUL[0]]["stops"][0]))


def extras_shows():
    return output.EXTRAS_SHOWS


# ------------------------------------------------------------------------------------------- each rule can fail
class EachRuleCanFail(Site):
    def build_id(self):
        return self.page("version.txt").strip()

    def test_n13_an_extras_page_the_worker_does_not_save_when_visited(self):
        with self.changed("sw.js", self.swap('"/extras/trips/"', '"/extras/nope/"')):
            got = output.sw_handover(self.site)
        self.says("N13", "the worker's saved-when-visited list loses /extras/trips/", got, r"extras/trips/index\.html is an Extras page v2 builds, but the worker does not save it")
        self.says("N13", "the worker's saved-when-visited list names a page v2 does not build", got, r"saves /extras/nope/ when it is visited, but it is not an Extras page v2 builds")

    def test_n13_an_extras_file_the_worker_does_not_know(self):
        b = self.build_id()
        with self.changed("sw.js", self.swap(f'"/assets/trips.js?v={b}"', f'"/assets/site.js?v={b}"')):
            got = output.sw_handover(self.site)
        self.says("N13", "Trip Atlas's script is not on the worker's saved-when-asked list", got, r"extras/trips/index\.html loads /assets/trips\.js\?v=[0-9a-f]{12}, which the worker does not save")
        self.says("N13", "a shared file is put on the saved-when-asked list", got, r"/assets/site\.js\?v=[0-9a-f]{12} is on the worker's saved-when-asked list, but it is not one of the files only Extras pages load")

    def test_n13_a_schedule_page_that_loads_an_extras_file(self):
        b = self.build_id()
        with self.changed("wwhl.html", self.swap("</head>", f'<link rel="stylesheet" href="/assets/extras.css?v={b}"></head>')):
            got = output.sw_handover(self.site)
        self.says("N13", "/wwhl loads the Extras stylesheet, which is not saved at install", got, r"wwhl\.html loads /assets/extras\.css\?v=[0-9a-f]{12}, an Extras file the worker only saves once someone asks for it")

    def test_n13_the_extras_files_are_not_saved_at_install(self):
        built = self.page("sw.js")
        shared = json.loads(re.search(r"const SHARED=(\[.*?\]);", built).group(1))
        self.assertEqual([u for u in shared if "extras" in u or "trips" in u], [], "nobody downloads Trip Atlas to read tonight's schedule")
        self.assertEqual(len(shared), 4)

    def test_n08_a_peacock_button_that_reports_nothing(self):
        with self.changed(XMAS, self.swap(' data-track="peacock"', "")):
            got = output.events(self.site)
        self.says("N08", "a Watch on Peacock button on the Christmas page loses data-track", got, r"extras/watch/christmas/index\.html: the Peacock button to https://www\.peacocktv\.com/\S+ does not report the event peacock")

    def test_n08_a_plain_link_to_peacock(self):
        with self.changed(XMAS, self.swap(' data-track="source"', "")):
            got = output.events(self.site)
        if not got:   # the first source link on the page was not a Peacock one: take the tag off every source link
            with self.changed(XMAS, lambda s: s.replace(' data-track="source"', "")):
                got = output.events(self.site)
        self.says("N08", "a source link to Peacock on the Christmas page loses data-track", got, r"goes to Peacock but reports neither peacock \(a button\) nor source")

    def test_n08_a_fold_that_cannot_say_which_one_it_is(self):
        with self.changed(EPISODES, self.swap('id="e9" data-track="section_open"', 'data-track="section_open"')):
            got = output.events(self.site)
        self.says("N08", "an episode's fold loses its id", got, r"extras/episodes/rhobh/season-1/index\.html: a section that reports section_open has no id")

    def test_n08_an_event_name_nobody_reads(self):
        with self.changed(HUB, self.swap("<main", '<main data-track="extras_open"')):
            got = output.events(self.site)
        self.says("N08", "the hub names an event that is not one of the 19", got, r'extras/index\.html: data-track="extras_open" is not one of the site\'s 19 event names')

    def test_n20_a_franchise_colour_too_dark_for_its_tile(self):
        with self.changed(extras_shows(), self.swap('"#e0a8ff"', '"#5a2a7a"')):
            got = output.contrast(self.site)
        self.says("N20", "Beverly Hills's bright colour is made dark", got, r"contrast: .*(BH show tile|lowest show)")

    def test_n20_a_colour_that_is_not_one(self):
        with self.changed(extras_shows(), self.swap('"#e0a8ff"', '"purple"')):
            got = output.contrast(self.site)
        self.says("N20", "a franchise colour is a word, not #rrggbb", got, r"shows\.json: rhobh must be \[code, bright colour, deep colour\]")

    def test_n20_the_colours_file_is_gone(self):
        full = os.path.join(self.site, extras_shows())
        os.rename(full, full + ".away")
        try:
            got = output.contrast(self.site)
        finally:
            os.rename(full + ".away", full)
        self.says("N20", "src/pages/extras/shows.json is missing", got, r"shows\.json is missing, so the contrast of the Extras franchise colours cannot be checked")

    def test_n01_a_page_over_its_budget_is_no_longer_excused(self):
        import random
        rnd = random.Random(4)
        junk = "<!--" + "".join(rnd.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(900)) + "-->"
        with self.changed(EPISODES, self.swap("</main>", junk + "</main>")):
            got = output.apply_day_one(output.sizes(self.site))
        self.says("N01", "the episode guide grows past 12,000 bytes; the day-one list no longer lets it through", got, r"extras/episodes/rhobh/season-1/index\.html: 12,\d{3} bytes compressed, over the 12,000 page budget")

    def test_n02_a_title_over_62_characters_is_no_longer_excused(self):
        with self.changed(HUB, self.swap("<title>Clubhouse Extras:", "<title>Clubhouse Extras, all of them:")):
            got = output.apply_day_one(output.titles(self.site))
        self.says("N02", "the hub's title grows past 62 characters", got, r"extras/index\.html: the title is 7\d characters, over 62")

    def test_n06_an_extras_page_without_its_share_picture(self):
        with self.changed(TRIPS, lambda s: re.sub(r'<meta property="og:image" [^>]*>', "", s, count=1)):
            got = output.share_tags(self.site)
        self.says("N06", "Trip Atlas loses og:image", got, r"extras/trips/index\.html: og:image must be 'https://clubhousetonight\.com/og\.jpg\?v=3'")

    def test_n06_an_extras_page_with_the_wrong_canonical(self):
        with self.changed(ICONIC, self.swap('<link rel="canonical" href="https://clubhousetonight.com/extras/iconic/"', '<link rel="canonical" href="https://clubhousetonight.com/extras/"')):
            got = output.share_tags(self.site)
        self.says("N06", "the Iconic page's canonical points at the hub", got, r"extras/iconic/index\.html: the canonical address must be https://clubhousetonight\.com/extras/iconic/")

    def test_n22_an_extras_page_whose_footer_can_be_quoted(self):
        with self.changed(HUB, self.swap('<footer class="foot" data-nosnippet>', '<footer class="foot">')):
            got = output.nosnippet(self.site)
        self.says("N22", "the hub's footer loses data-nosnippet", got, r"extras/index\.html: the footer lost data-nosnippet")


# ----------------------------------------------------------------------------------------------------- the builder
class Builder(unittest.TestCase):
    def run_node(self, code):
        return subprocess.run(["node", "-e", code, os.path.join(ROOT, "src", "build", "extras.js")], capture_output=True, text=True, timeout=60)

    def test_it_stops_on_a_build_id_that_is_not_one(self):
        r = subprocess.run(["node", os.path.join(ROOT, "src", "build", "extras.js")], input=json.dumps({"build": "today", "models": {}}), capture_output=True, text=True, timeout=60)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("build", r.stderr.lower())

    def test_python_reports_a_page_that_could_not_be_drawn(self):
        with self.assertRaises(RuntimeError) as cm:
            extras.pages("not-a-build-id", __import__("datetime").date(2026, 12, 8))
        self.assertIn("Extras", str(cm.exception))

    def test_every_franchise_on_a_page_has_colours(self):
        shows = {k: v for k, v in json.loads(read(os.path.join(ROOT, output.EXTRAS_SHOWS))).items() if not k.startswith("_")}
        sys.path.insert(0, os.path.join(ROOT, "scripts", "extras"))
        import bundle
        used = {t["franchise"].lower() for t in bundle.trips_legacy(bundle.load_all())["trips"]} | {"rhobh"}
        self.assertEqual(sorted(used - set(shows)), [], "a franchise with trips has no colours; the builder stops on it")

    def test_the_built_pages_are_the_builder_s_output(self):
        """Nothing hand-edited: the five committed pages are what the builder makes for the committed build ID, today."""
        env = {k: v for k, v in os.environ.items() if k not in ("CT_BUILD", "EXTRAS_TODAY", "CT_NOW")}
        r = subprocess.run([sys.executable, os.path.join(ROOT, "extras", "make.py"), "--check"], cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


# ----------------------------------------------------------------------------------------------------- the browser
UMAMI = 'window.umami={track:function(n,p){got.push([n,p===undefined?null:p])}};'
VISITS = {}
TRIP_HELP = r"""
  function pins(){return [].slice.call(d.querySelectorAll("#pins circle[data-id]"))}
  function key(el,k){el.dispatchEvent(new KeyboardEvent("keydown",{key:k,bubbles:true,cancelable:true}))}
  function act(){var a=d.activeElement;return !a||a===d.body?"body":a.matches("#pins circle")?"pin:"+a.getAttribute("data-id")+":"+a.getAttribute("data-t"):a.matches("button.trip")?"trip:"+a.getAttribute("data-id"):a.id?"#"+a.id:a.closest("#sheet")?"sheet:"+a.tagName.toLowerCase()+":"+a.textContent.trim().slice(0,40):a.tagName.toLowerCase()+"."+a.className}
  function state(){var ps=pins();return JSON.stringify({pins:ps.map(function(p){return p.getAttribute("data-id")}),un:d.querySelectorAll("#pins circle.un").length,
    tab0:ps.filter(function(p){return p.getAttribute("tabindex")==="0"}).length,tabOther:ps.filter(function(p){return p.getAttribute("tabindex")!=="0"&&p.getAttribute("tabindex")!=="-1"}).length,
    roles:ps.filter(function(p){return p.getAttribute("role")==="button"&&p.getAttribute("aria-label")}).length,
    focus:act(),nT:q("#nT").textContent,nS:q("#nS").textContent,nH:q("#nH").textContent,listed:d.querySelectorAll("#list button.trip").length,
    ids:[].map.call(d.querySelectorAll("#list button.trip"),function(b){return b.getAttribute("data-id")}),
    more:q("#moreP").hidden?null:q("#more").textContent,sheet:q("#sheet").textContent.trim().slice(0,400),current:(d.querySelector('button.trip[aria-current="true"]')||{getAttribute:function(){return null}}).getAttribute("data-id"),
    legend:q("#legend").textContent,hash:location.hash,view:q("#map").getAttribute("viewBox"),sel:d.querySelectorAll("#pins circle.sel").length,
    source:[].map.call(d.querySelectorAll("#sheet a[href^=http]"),function(a){return a.getAttribute("data-track")}),live:q("#sheet").getAttribute("aria-live"),
    year:d.querySelectorAll("#cols [tabindex], #cols a, #cols button").length,table:!!d.querySelector("#yrTable")})}
"""


def visit(page, plan, before="", start="/", real=True):
    """One visit to one built Extras page, with the stand-in for Umami. Returns {step name: step}.
    real=True runs the page on the real clock (the map moves frame by frame, and Chrome draws no frame on its
    fast-forward clock); the page is then read while it is still loading. real=False fast-forwards a page that has
    finished loading, which is what the episode guide's focus needs: Chrome goes to the address's target when the
    load ends."""
    key = (page, plan, before, start, real)
    if key not in VISITS:
        how = dict(real=60, taps=draw.steps(plan, before=UMAMI + "\n  " + before, wait=700, real=True)) if real else \
            dict(budget=12000, taps=draw.steps(plan, before=UMAMI + "\n  " + before))
        got = draw.draw_extras(S["site"], page, NOW, start=start, flags=("--window-size=1280,2000",), **how)
        VISITS[key] = {s["name"]: s for s in got["steps"]}
    return VISITS[key]


TRIP_PLAN = r"""[
  ["as it opens", function(){}, state],
  ["focus on the map's pin", function(){d.querySelector('#pins circle[tabindex="0"]').focus()}, state],
  ["ArrowRight", function(){key(d.activeElement,"ArrowRight")}, state],
  ["ArrowRight again", function(){key(d.activeElement,"ArrowRight")}, state],
  ["ArrowLeft", function(){key(d.activeElement,"ArrowLeft")}, state],
  ["End", function(){key(d.activeElement,"End")}, state],
  ["Home", function(){key(d.activeElement,"Home")}, state],
  ["Enter on a pin", function(){key(d.activeElement,"Enter")}, state],
  ["Escape", function(){key(d.activeElement,"Escape")}, state],
  ["Space on a pin", function(){key(d.activeElement," ")}, state],
  ["Escape again", function(){key(d.activeElement,"Escape")}, state],
  ["plus", function(){key(d.activeElement,"+")}, state],
  ["zero", function(){key(d.activeElement,"0")}, state],
  ["a trip opened from the list", function(){var b=q('#list button.trip');b.focus();b.click()}, state],
  ["Next in the sheet", function(){var b=[].filter.call(d.querySelectorAll("#sheet button"),function(x){return /Next/.test(x.textContent)})[0];b.focus();b.click()}, state],
  ["Escape from the sheet", function(){key(d.activeElement,"Escape")}, state],
  ["Show all", function(){var b=q("#more");b.focus();b.click()}, state],
  ["a doubtful trip opened from the list", function(){var b=q('#list button.trip[data-id="rhony-9-041"]');b.focus();b.click()}, state],
  ["+ Unverified", function(){key(d.activeElement,"Escape");var b=q('.seg [data-s="all"]');b.focus();b.click()}, state],
  ["Confirmed again", function(){var b=q('.seg [data-s="sure"]');b.focus();b.click()}, state]
]"""


@unittest.skipUnless(HAVE_CHROME, "no headless Chrome on this machine")
class TripAtlasInABrowser(Site):
    @classmethod
    def setUpClass(cls):
        cls.v = {k: dict(s, state=json.loads(s["note"])) for k, s in visit(TRIPS, TRIP_PLAN, TRIP_HELP).items()}
        cls.data = json.loads(read(os.path.join(S["site"], "extras", "data", "trips.json")))

    def st(self, name):
        return self.v[name]["state"]

    def test_a_stop_that_is_not_confirmed_gets_no_pin_by_default(self):
        s = self.st("as it opens")
        sure = [t for t in self.data["trips"] if t["status"] == "confirmed"]
        want = sorted(t["id"] for t in sure for x in t["stops"] if x["status"] == "confirmed")
        hidden = sum(1 for t in sure for x in t["stops"] if x["status"] != "confirmed")
        self.assertEqual(sorted(s["pins"]), want)
        self.assertEqual(s["un"], 0, "no dashed pin while Confirmed is picked")
        self.assertGreaterEqual(hidden, 3)
        self.assertEqual((s["nT"], s["nS"], s["nH"]), (str(len(sure)), str(len(want)), f"{hidden} unverified pins hidden"))

    def test_the_three_doubtful_pins_are_hidden_and_their_trips_still_listed(self):
        s = self.st("Show all")
        for tid in DOUBTFUL:
            self.assertNotIn(tid, self.st("as it opens")["pins"], f"{tid}'s pin is drawn by default")
            self.assertIn(tid, s["ids"], f"{tid} happened and stays in the list")
        self.assertNotIn("rhoc-6-080", s["ids"], "the one doubtful trip is title-only: not listed until + Unverified")

    def test_plus_unverified_brings_them_back_marked_and_confirmed_hides_them_again(self):
        a, b, c = self.st("as it opens"), self.st("+ Unverified"), self.st("Confirmed again")
        every = sorted(t["id"] for t in self.data["trips"] for _ in t["stops"])
        self.assertEqual(sorted(b["pins"]), every)
        self.assertEqual(b["un"], len(every) - len(a["pins"]), "every pin that was hidden comes back dashed")
        self.assertEqual(b["nH"], "")
        self.assertIn("Unverified", b["legend"])
        self.assertNotIn("Unverified", a["legend"])
        self.assertEqual((c["pins"], c["nH"]), (a["pins"], a["nH"]))

    def test_a_doubtful_trip_opens_from_the_list_with_no_pin_and_says_so(self):
        s = self.st("a doubtful trip opened from the list")
        self.assertEqual(s["current"], "rhony-9-041")
        self.assertEqual(s["sel"], 0, "it has no pin to mark while Confirmed is picked")
        self.assertIn("Tequila, Jalisco", s["sheet"])
        self.assertIn("Unconfirmed", s["sheet"])
        self.assertEqual(s["hash"], "#rhony-9-041")

    def test_every_pin_is_a_named_button_and_one_is_in_the_tab_order(self):
        for name in ("as it opens", "ArrowRight", "Enter on a pin", "Escape", "+ Unverified", "Confirmed again"):
            s = self.st(name)
            self.assertEqual(s["roles"], len(s["pins"]), f"{name}: every pin has role=button and a name")
            self.assertEqual((s["tab0"], s["tabOther"]), (1, 0), f"{name}: one pin is a Tab stop, the arrows reach the rest")

    def test_the_arrows_home_and_end_move_between_pins(self):
        first = self.st("focus on the map's pin")["focus"]
        self.assertTrue(first.startswith("pin:"), first)
        right, right2, left = self.st("ArrowRight")["focus"], self.st("ArrowRight again")["focus"], self.st("ArrowLeft")["focus"]
        self.assertTrue(right.startswith("pin:") and right != first, right)
        self.assertTrue(right2.startswith("pin:") and right2 != right, right2)
        self.assertTrue(left.startswith("pin:") and left != right2, left)
        end, home = self.st("End")["focus"], self.st("Home")["focus"]
        self.assertTrue(end.startswith("pin:") and home.startswith("pin:") and end != home, (home, end))
        xs = {(t["id"], x["name"]): x["lng"] for t in self.data["trips"] for x in t["stops"]}
        lng = lambda f: xs[(f.split(":")[1], f.split(":", 2)[2])]
        self.assertEqual(lng(home), min(v for (tid, _), v in xs.items() if tid in self.st("Home")["pins"] and (tid, _) in self._shown()), "Home is the pin furthest west")
        self.assertEqual(lng(end), max(v for (tid, _), v in xs.items() if (tid, _) in self._shown()), "End is the pin furthest east")

    def _shown(self):
        sure = [t for t in self.data["trips"] if t["status"] == "confirmed"]
        return {(t["id"], x["name"]) for t in sure for x in t["stops"] if x["status"] == "confirmed"}

    def test_enter_and_space_open_the_trip_and_escape_closes_it_with_the_focus_kept(self):
        before = self.st("Home")
        for opened, closed in (("Enter on a pin", "Escape"), ("Space on a pin", "Escape again")):
            o, c = self.st(opened), self.st(closed)
            tid = before["focus"].split(":")[1]
            self.assertIn(o["current"], (tid, None), f"{opened}: the list marks the open trip (when its row is among those shown)")
            self.assertEqual(o["hash"], "#" + tid, f"{opened}: the address names the open trip")
            self.assertGreaterEqual(o["sel"], 1)
            self.assertEqual(o["focus"], before["focus"], f"{opened}: the focus stays on the pin")
            self.assertNotIn("Pick a pin", o["sheet"])
            self.assertIn("Read the source", o["sheet"])
            self.assertEqual(o["source"], ["source"], "the sheet's source link reports the event source")
            self.assertEqual(o["live"], "polite", "the sheet is announced when it fills")
            self.assertIn("Pick a pin", c["sheet"])
            self.assertEqual((c["current"], c["hash"], c["sel"]), (None, "", 0))
            self.assertEqual(c["focus"], before["focus"], f"{closed}: the focus is back on the same pin, not lost")

    def test_plus_zooms_in_and_zero_shows_the_whole_world_again(self):
        whole = [float(x) for x in self.st("Escape again")["view"].split()]
        zoomed = [float(x) for x in self.st("plus")["view"].split()]
        back = [float(x) for x in self.st("zero")["view"].split()]
        self.assertLess(zoomed[2], whole[2] * 0.8, "the view is narrower after +")
        self.assertAlmostEqual(back[2], whole[2], delta=whole[2] * 0.02)
        self.assertTrue(self.st("plus")["focus"].startswith("pin:"), "zooming does not drop the focus")

    def test_a_trip_opened_from_the_list_moves_the_focus_to_the_sheet_and_escape_brings_it_back(self):
        o, n, c = self.st("a trip opened from the list"), self.st("Next in the sheet"), self.st("Escape from the sheet")
        first = o["ids"][0]
        self.assertEqual(o["current"], first)
        self.assertTrue(o["focus"].startswith("sheet:h3:"), o["focus"])
        self.assertNotEqual(n["current"], first, "Next opens the next trip in the list")
        self.assertEqual(n["current"], o["ids"][1])
        self.assertTrue(n["focus"].startswith("sheet:button:Next"), "the focus stays on Next, so it can be pressed again: " + n["focus"])
        self.assertEqual(c["focus"], "trip:" + n["current"], "Escape puts the focus on the list row of the trip that was open")
        self.assertIn("Pick a pin", c["sheet"])

    def test_the_list_starts_short_and_show_all_moves_the_focus_to_the_first_new_row(self):
        a, s = self.st("as it opens"), self.st("Show all")
        self.assertEqual(a["listed"], 12)
        self.assertEqual(a["more"], f"Show all {a['nT']} trips")
        self.assertEqual(s["listed"], int(a["nT"]))
        self.assertIsNone(s["more"])
        self.assertEqual(s["focus"], "trip:" + s["ids"][12], "the 13th row, the first one that was not there")

    def test_the_legend_names_the_shows_in_view(self):
        legend = self.st("as it opens")["legend"]
        for name in ("Each pin wears its show's colour:", "Beverly Hills", "New York", "Town or region", "Named venue"):
            self.assertIn(name, legend)

    def test_the_year_chart_has_a_table(self):
        self.assertTrue(self.st("as it opens")["table"], "the numbers behind the year chart are in a table a screen reader can read")


EP_HELP = r"""
  function ep(){var open=[].map.call(d.querySelectorAll("details.epc[open]"),function(x){return x.id});var a=d.activeElement;
    return JSON.stringify({open:open,focus:a&&a.tagName==="SUMMARY"?a.parentNode.id:(a&&a!==d.body?a.tagName:"body")})}
"""
EP_PLAN = r"""[
  ["opened at #e9", function(){}, ep],
  ["the address changes to #e3", function(){location.hash="e3"}, ep],
  ["a fold opened by hand", function(){got.length=0;q("#e5 summary").click()}, ep]
]"""


@unittest.skipUnless(HAVE_CHROME, "no headless Chrome on this machine")
class EpisodeGuideInABrowser(Site):
    @classmethod
    def setUpClass(cls):
        cls.v = visit(EPISODES, EP_PLAN, EP_HELP, start="/#e9", real=False)

    def test_an_address_that_names_an_episode_opens_its_fold_and_puts_the_focus_there(self):
        """Links to one episode (the Iconic page's "Episode card" links go to #e9) land on that episode, open."""
        s = json.loads(self.v["opened at #e9"]["note"])
        self.assertEqual(s["open"], ["e9"])
        self.assertEqual(s["focus"], "e9")
        s = json.loads(self.v["the address changes to #e3"]["note"])
        self.assertIn("e3", s["open"])
        self.assertEqual(s["focus"], "e3")

    def test_opening_a_fold_reports_section_open_with_its_id(self):
        step = self.v["a fold opened by hand"]
        self.assertIn("e5", json.loads(step["note"])["open"])
        self.assertIn(["section_open", {"id": "e5"}], [e for e in step["events"] if e[0] != "seen"])


@unittest.skipUnless(HAVE_CHROME, "no headless Chrome on this machine")
class HubInABrowser(Site):
    def test_the_season_banner_shows_in_december_and_the_page_sends_nothing_by_itself(self):
        plan = r"""[["as it opens", function(){}, function(){var b=d.querySelector(".banner");return JSON.stringify({banner:!!b&&!b.hidden&&b.offsetParent!==null,text:b?b.textContent:""})}]]"""
        step = visit(HUB, plan)["as it opens"]
        s = json.loads(step["note"])
        self.assertTrue(s["banner"], "Dec 8 is inside the holiday season")
        self.assertIn("Christmas", s["text"])
        self.assertEqual([e for e in step["events"] if e[0] not in ("seen",)], [])


if __name__ == "__main__":
    unittest.main()
