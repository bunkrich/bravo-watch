"""The output rules new in v2 (N01 to N20), each shown failing on purpose (PLAN 5.4, Phase 1).

The starting point is a copy of this repo's own built files, which pass every rule. Each test breaks ONE thing and
requires the rule to say so. Files a test invents are named TEST FIXTURE or use example.com, and never leave the
temporary folder. It also writes .parity/proof-new-rules.md, the table that goes in the pull request.
"""
import contextlib
import gzip
import json
import os
import random
import re
import shutil
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.checks import day_one, netlify_rules as nr, output  # noqa: E402

sys.path.insert(0, os.path.join(ROOT, "tests", "fixtures"))
import record_uids as uids  # noqa: E402  (also brings in the parity helpers)

SKIP = {".git", "node_modules", "__pycache__", ".netlify", "prefetch", ".github", "tests", ".parity", ".screenshots"}
PROOF = {}
IN_PHASE_1 = ["N01", "N02", "N03", "N04", "N09", "N10", "N11", "N12", "N14", "N16", "N18", "N19", "N20"]


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def filler(n):
    r = random.Random(1)
    return "<!-- TEST FIXTURE " + "".join(r.choice("0123456789abcdef") for _ in range(n)) + " -->"


def without_rule(toml, address):
    """netlify.toml with the redirect rule for one address taken out."""
    out, n = re.subn(r'\[\[redirects\]\]\n  from = "%s"\n(?:  .*\n)+' % re.escape(address), "", toml)
    assert n == 1, f"expected one rule for {address}, found {n}"
    return out


def without_header(toml, path, key):
    out, n = re.subn(r'\[\[headers\]\]\n  for = "%s"\n  \[headers\.values\]\n(?:    .*\n)*?    %s = .*\n' % (re.escape(path), re.escape(key)),
                     lambda m: m.group(0).rsplit("\n", 2)[0] + "\n", toml)
    assert n >= 1, f"no {key} header found for {path}"
    return out


def tearDownModule():
    if [r for r in IN_PHASE_1 if not [k for k in PROOF if k.split()[0] == r]]:
        return   # only write the table from a full, passing run
    os.makedirs(os.path.join(ROOT, ".parity"), exist_ok=True)
    cell = lambda x: str(x).replace("|", "¦")
    rows = [f"| {k} | {cell(PROOF[k][0])} | `{cell(PROOF[k][1])}` |" for r in IN_PHASE_1 for k in sorted(PROOF) if k.split()[0] == r]
    with open(os.path.join(ROOT, ".parity", "proof-new-rules.md"), "w", encoding="utf-8") as f:
        f.write("# New v2 rules, each failing on purpose\n\n| Rule | What was broken on purpose | What the check said |\n|---|---|---|\n" + "\n".join(rows) + "\n")


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="ct-rules-")
        cls.site = os.path.join(cls.tmp, "site")
        shutil.copytree(ROOT, cls.site, ignore=lambda d, names: [n for n in names if n in SKIP or n.endswith(".tmp")])

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def p(self, name):
        return os.path.join(self.site, name)

    @contextlib.contextmanager
    def changed(self, name, change):
        """Change one file (change=None removes it; a file that isn't there yet is created), then put things back."""
        full = self.p(name)
        before = read(full) if os.path.exists(full) else None
        if change is None:
            os.remove(full)
        else:
            after = change(before if before is not None else "")
            self.assertNotEqual(before, after, f"the change did not alter {name}")
            write(full, after)
        try:
            yield
        finally:
            if before is None:
                os.remove(full)
                d = os.path.dirname(full)
                while d != self.site and not os.listdir(d):
                    os.rmdir(d)
                    d = os.path.dirname(d)
            else:
                write(full, before)

    def says(self, rule, what, problems, want, row=None):
        """problems must hold a message that is exactly `want` (or matches it, if it is a pattern).
        row: the proof table's name for this case, when a rule has more than one ("N20 air times")."""
        hit = [m for m in problems if (want.search(m) if hasattr(want, "search") else m == want)]
        self.assertTrue(hit, f"{rule} did not say it. It said: {problems}")
        self.assertTrue(all(m.startswith(rule + " ") for m in hit), hit)
        PROOF.setdefault(row or rule, (what, hit[0][:260]))


class Starting(Base):
    def test_the_repo_as_built_passes_every_rule(self):
        self.assertEqual(output.run(self.site, ROOT), [])

    def test_every_phase_1_rule_is_in_the_run(self):
        src = read(os.path.join(ROOT, "src", "checks", "output.py"))
        for fn in ("sizes", "titles", "private_files_blocked", "js_syntax", "feed_formats", "calendar_ids", "sitemap",
                   "v1_addresses_kept", "stage_guard", "noindex", "own_hosts_only", "no_cookies", "contrast"):
            self.assertRegex(src.split("def run(build, root=None):")[1], r"\b%s\b" % fn, f"{fn} is not called by run()")

    def test_validate_py_runs_them_inside_the_build(self):
        self.assertIn("output.run(stage, root)", read(os.path.join(ROOT, "validate.py")))


class N01Sizes(Base):
    def over(self, name, n=40_000):
        return self.changed(name, lambda s: s.replace("</body>", filler(n) + "</body>", 1))

    def test_a_root_page_over_12000(self):
        with self.over("rhop.html"):
            self.says("N01", "a show page grew past 12,000 bytes compressed", output.apply_day_one(output.sizes(self.site) + output.titles(self.site)),
                      re.compile(r"^N01 rhop\.html: \d\d,\d{3} bytes compressed, over the 12,000 page budget$"))

    def test_pages_in_other_folders_count_too(self):
        for name in ("extras/watch/index.html", "beta/slc-receipts/index.html"):
            with self.subTest(name=name), self.over(name):
                found = [f for f in output.sizes(self.site) if f[1] == name]
                self.assertEqual(len(found), 1, "v1's check only looked at the root folder; N01 walks every folder")
                self.assertRegex(found[0][4], r"^N01 %s: \d\d,\d{3} bytes compressed, over the 12,000 page budget$" % re.escape(name))

    def test_the_homepage_counts_its_shared_css_and_js(self):
        home = len(gzip.compress(read(self.p("index.html")).encode("utf-8"), 9))
        self.assertLess(home, 42_000)
        link = lambda s: s.replace("</head>", '<link rel="stylesheet" href="/assets/site.css"><script src="/assets/site.js" defer></script></head>', 1)
        with self.changed("index.html", link), self.changed("assets/site.css", lambda s: "/* " + filler(14_000) + " */"), \
                self.changed("assets/site.js", lambda s: "/* " + filler(2_000) + " */"):
            found = [f for f in output.sizes(self.site) if f[1] == "index.html"]
            self.assertEqual(len(found), 1, "the page alone fits; with its shared files it must not")
            self.assertRegex(found[0][4], r"^N01 index\.html: the homepage is \d\d,\d{3} bytes compressed with its shared files "
                                          r"\(assets/site\.css [\d,]+, assets/site\.js [\d,]+\), over its 42,000 budget$")
            self.assertGreater(found[0][2], 42_000)

    def test_an_extras_data_file_over_its_budget(self):
        def pad(s):
            d = json.loads(s)
            d["TEST FIXTURE"] = filler(12_000)
            return json.dumps(d)
        with self.changed("extras/data/trips.json", pad):
            found = [f[4] for f in output.sizes(self.site) if f[1] == "extras/data/trips.json"]
            self.assertEqual(len(found), 1)
            self.assertRegex(found[0], r"^N01 extras/data/trips\.json: \d\d,\d{3} bytes compressed, over its 16,000 budget$")

    def test_mockups_and_blocked_files_are_not_pages(self):
        names = {f[1] for f in output.sizes(self.site)}
        self.assertFalse([n for n in names if n.startswith("v2-design/")], "mockups are review pages, deleted at cutover")
        self.assertNotIn("template.html", names, "a blocked build template is not a page anyone downloads")


class N02Titles(Base):
    def title(self, name, text):
        return self.changed(name, lambda s: re.sub(r"<title>.*?</title>", f"<title>{text}</title>", s, count=1, flags=re.S))

    def test_a_63_character_title(self):
        long = "TEST FIXTURE title that is exactly sixty-three characters long!"
        self.assertEqual(len(long), 63)
        with self.title("about.html", long):
            self.says("N02", "a page title is 63 characters", [f[4] for f in output.titles(self.site)],
                      f'N02 about.html: the title is 63 characters, over 62 ("{long}")')

    def test_an_entity_counts_as_the_one_character_a_reader_sees(self):
        seen = "TEST FIXTURE title, exactly sixty-two characters, Q & A style."
        self.assertEqual(len(seen), 62)
        with self.title("about.html", seen.replace("&", "&amp;")):
            self.assertEqual([f for f in output.titles(self.site) if f[1] == "about.html"], [])

    def test_a_page_with_no_title(self):
        with self.changed("about.html", lambda s: re.sub(r"<title>.*?</title>", "", s, count=1, flags=re.S)):
            self.assertIn("N02 about.html: the page has no title", [f[4] for f in output.titles(self.site)])


class DayOneList(Base):
    """R-11: the dated list of pages that were already over when the checks were switched on."""

    def findings(self):
        return output.sizes(self.site) + output.titles(self.site)

    def test_every_listed_page_really_fails_today_and_names_its_fix(self):
        found = {(f[0], f[1]): f[2] for f in self.findings()}
        for rule, name, measured, limit, phase, what in day_one.KNOWN:
            self.assertEqual(found.get((rule, name)), measured, f"{rule} {name}: the list says {measured}")
            self.assertGreater(measured, limit)
            self.assertRegex(phase, r"^Phase \d")
            self.assertTrue(what)
        self.assertRegex(day_one.MEASURED, r"^\d{4}-\d\d-\d\d$")
        self.assertEqual(output.apply_day_one(self.findings()), [])

    def test_a_listed_page_may_not_get_worse(self):
        with self.changed("extras/trips/index.html", lambda s: s.replace("</body>", filler(2_000) + "</body>", 1)):
            said = output.apply_day_one(self.findings())
            self.assertEqual(len(said), 1)
            listed = next(k[2] for k in day_one.KNOWN if k[:2] == ("N01", "extras/trips/index.html"))   # the number on the list
            self.assertRegex(said[0], rf"^N01 extras/trips/index\.html: it is on the day-one list at {listed:,} \(measured {day_one.MEASURED}\) and is now \d\d,\d{{3}}\. A listed page may not get worse \(R-11\)$")

    def test_a_listed_page_that_passes_again_must_come_off_the_list(self):
        with self.changed("extras/index.html", lambda s: re.sub(r"<title>.*?</title>", "<title>Clubhouse Extras</title>", s, count=1, flags=re.S)):
            self.assertEqual(output.apply_day_one(self.findings()),
                             ["N02 extras/index.html: it is on the day-one list (src/checks/day_one.py) but passes now. Take it off the list, so the list only shrinks"])

    def test_the_list_must_be_empty_before_the_site_goes_live(self):
        said = output.apply_day_one(self.findings(), live=True)
        self.assertEqual(said, [f"R-11 the day-one list still has {len(day_one.KNOWN)} entries; it must be empty before the site goes live (src/stage.json)"])

    def test_a_page_that_is_not_listed_gets_no_allowance(self):
        with self.changed("about.html", lambda s: s.replace("</body>", filler(40_000) + "</body>", 1)):
            self.assertEqual(len(output.apply_day_one(self.findings())), 1)


class N03PrivateFiles(Base):
    def test_a_new_private_file_with_no_rule(self):
        with self.changed("secrets.py", lambda s: "# TEST FIXTURE, not real\n"):
            self.says("N03", "a new script was added to the site's root with no 404 rule", output.private_files_blocked(self.site),
                      "N03 secrets.py: it is not on the public list, but /secrets.py is not blocked by a 404 rule in netlify.toml")

    def test_the_gap_v1_has_today_a_template_open_at_its_short_address(self):
        with self.changed("netlify.toml", lambda s: without_rule(s, "/template")):
            self.assertEqual(output.private_files_blocked(self.site),
                             ["N03 template.html: it is not on the public list, but /template is not blocked by a 404 rule in netlify.toml"])

    def test_v2s_sources_need_their_rule(self):
        with self.changed("netlify.toml", lambda s: without_rule(s, "/src/*")):
            said = output.private_files_blocked(self.site)
            self.assertIn("N03 src/checks/output.py: it is not on the public list, but /src/checks/output.py is not blocked by a 404 rule in netlify.toml", said)
            self.assertTrue(all(m.startswith("N03 src/") for m in said), said)

    def test_a_private_page_in_a_folder_is_checked_at_both_its_addresses(self):
        with self.changed("notes/draft.html", lambda s: "<!doctype html><title>TEST FIXTURE</title>"):
            self.assertEqual(output.private_files_blocked(self.site),
                             ["N03 notes/draft.html: it is not on the public list, but /notes/draft and /notes/draft.html are not blocked by a 404 rule in netlify.toml"])

    def test_the_repo_adds_the_folders_a_staged_build_leaves_out(self):
        self.assertFalse(os.path.exists(self.p("tests")), "the build's staged copy has no tests/ folder")
        with self.changed("netlify.toml", lambda s: without_rule(s, "/tests/*")):
            self.assertEqual(output.private_files_blocked(self.site), [], "the build alone cannot see tests/")
            said = output.private_files_blocked(self.site, ROOT)
            self.assertIn("N03 tests/test_bundle.py: it is not on the public list, but /tests/test_bundle.py is not blocked by a 404 rule in netlify.toml", said)

    def test_the_site_must_be_served_from_the_folder_that_leaves_private_files_out(self):
        """D-22 item 3, the capital-letter gap. A 404 rule matches by exact letter case, so the rules are only a second
        lock: the first is that the private files are never published (main's public_folder.py, PR #82)."""
        self.assertEqual(output.published_folder(self.site), [])
        with self.changed("netlify.toml", lambda s: s.replace('publish = "_public"', 'publish = "."')):
            said = output.private_files_blocked(self.site)
            self.says("N03", "netlify.toml was set to publish the repo's own folder again, as it did before Dec 9", said,
                      re.compile(r'^N03 netlify\.toml: \[build\] publish must be "_public", not "\."'), row="N03 capital letters")
            self.assertEqual(len(said), 1)
        with self.changed("netlify.toml", lambda s: s.replace('command = "python3 public_folder.py"', 'command = ""')):
            self.assertRegex(output.published_folder(self.site)[0], r'^N03 netlify\.toml: \[build\] command must be "python3 public_folder\.py", not ""')
        with self.changed("public_folder.py", None):
            self.assertEqual(output.published_folder(self.site), ["N03 public_folder.py is missing: it makes _public/, the only folder Netlify may serve"])

    def test_the_published_folder_holds_only_files_that_are_public_by_design(self):
        """The real script, run on this repo: what it would publish is on the public list, and a private file written
        with capital letters stays out (the address that got through on the live site was /Build.py)."""
        import public_folder as pf
        froms = pf.blocks(read(os.path.join(ROOT, "netlify.toml")))
        would = pf.public_files(self.site, froms)
        self.assertIn("index.html", would)
        self.assertEqual([f for f in would if not output.public_by_design(f)], [])
        with self.changed("Build.PY", lambda s: "# TEST FIXTURE\n"), self.changed("SRC/Notes.md", lambda s: "TEST FIXTURE\n"):
            would = pf.public_files(self.site, froms)
            self.assertEqual([f for f in would if f.lower() in ("build.py", "src/notes.md")], [])

    def test_a_local_copy_of_the_published_folder_is_not_checked_twice(self):
        with self.changed("_public/index.html", lambda s: "<!doctype html><title>TEST FIXTURE</title>"):
            self.assertNotIn("_public/index.html", output.site_files(self.site))

    def test_dotfiles_and_netlify_toml_are_never_served(self):
        for name in (".gitignore", "netlify.toml", ".github/workflows/x.yml"):
            self.assertTrue(nr.never_served(name))
        self.assertFalse(nr.never_served("data.js"))

    def test_the_public_list_does_not_let_a_template_through(self):
        for name in ("template.html", "widget.tpl.html", "developers.tpl.html", "sw.tpl.js", "build.py", "checked.json", "src/stage.json", "v2-design/src/make.py"):
            self.assertFalse(output.public_by_design(name), name)
        for name in ("index.html", "rhop.html", "schedule.json", "weekly-rhop.md", "extras/watch/christmas/index.html", "extras/data/world.json",
                     "f96a2476a2e3ad8e9d79ae4c5d028d2c.txt", "v2-design/home.html", "assets/site.css", "beta/slc-receipts/index.html"):
            self.assertTrue(output.public_by_design(name), name)


class N04JavaScript(Base):
    def test_a_syntax_error_in_a_js_file(self):
        with self.changed("sw.js", lambda s: s + "\nfunction (\n"):
            self.says("N04", "sw.js was given a syntax error", output.js_syntax(self.site),
                      re.compile(r"^N04 sw\.js: JavaScript syntax error: .+ \(line \d+\)$"))

    def test_a_syntax_error_in_an_inline_script(self):
        with self.changed("about.html", lambda s: s.replace("</body>", "<script>const TEST_FIXTURE = ;</script></body>", 1)):
            said = output.js_syntax(self.site)
            self.assertEqual(len(said), 1)
            self.assertRegex(said[0], r"^N04 about\.html inline script \d+: JavaScript syntax error: Unexpected token ';'")

    def test_a_plain_script_using_import(self):
        with self.changed("about.html", lambda s: s.replace("</body>", '<script>import x from "/assets/x.js";</script></body>', 1)):
            said = output.js_syntax(self.site)
            self.assertEqual(len(said), 1)
            self.assertRegex(said[0], r"^N04 about\.html inline script \d+: a plain script uses import or export, which only works in a module")

    def test_a_plain_script_using_export(self):
        with self.changed("extras/ui/extras.js", lambda s: s + "\nexport const TEST_FIXTURE = 1;\n"):
            said = output.js_syntax(self.site)
            self.assertEqual(len(said), 1)
            self.assertRegex(said[0], r"^N04 extras/ui/extras\.js: a plain script uses import or export")

    def test_a_module_script_may_import_and_still_gets_its_syntax_checked(self):
        with self.changed("about.html", lambda s: s.replace("</body>", '<script type="module">import x from "/assets/x.js"; export const y = 1;</script></body>', 1)):
            self.assertEqual(output.js_syntax(self.site), [])
        with self.changed("about.html", lambda s: s.replace("</body>", '<script type="module">import x from ;</script></body>', 1)):
            self.assertEqual(len(output.js_syntax(self.site)), 1)

    def test_data_blocks_are_not_javascript_and_the_widget_may_await(self):
        kinds = {i["name"]: i["kind"] for i in output.scripts(self.site)}
        self.assertEqual(kinds["widget.js"], "async-body")
        self.assertIn("await", read(self.p("widget.js")))
        self.assertIn("application/ld+json", read(self.p("index.html")))
        self.assertEqual(output.js_syntax(self.site), [])
        with self.changed("widget.js", lambda s: s + "\nlet = ;\n"):
            self.assertEqual(len(output.js_syntax(self.site)), 1)

    def test_v2s_own_build_code_is_checked(self):
        self.assertIn("src/checks/data_rules.js", [i["name"] for i in output.scripts(self.site)])


class N09FeedFormats(Base):
    def row(self, change):
        def edit(s):
            sj = json.loads(s)
            day = next(d for d in sj["days"] if d["bravo"])
            change(day["bravo"][0])
            return json.dumps(sj)
        return self.changed("schedule.json", edit)

    def first(self):
        sj = json.loads(read(self.p("schedule.json")))
        day = next(d for d in sj["days"] if d["bravo"])
        return day["date"], day["bravo"][0]

    def test_a_short_colour(self):
        d, r = self.first()
        with self.row(lambda x: x.update(color="#f0a")):
            self.says("N09", "a show colour in schedule.json was shortened to #f0a", output.feed_formats(self.site),
                      f'N09 schedule.json {d} bravo {r["show"]}: colour "#f0a" must be a six-digit #RRGGBB colour')

    def test_a_colour_that_is_not_the_shows_bright_one(self):
        with self.row(lambda x: x.update(color="#101010")):
            self.assertTrue(any("is not the show's bright colour in data.js" in m for m in output.feed_formats(self.site)))

    def test_a_time_written_the_wrong_way(self):
        d, r = self.first()
        with self.row(lambda x: x.update(time="9:00 p.m.")):
            self.assertIn(f'N09 schedule.json {d} bravo {r["show"]}: time "9:00 p.m." must read like "9:00 PM", or "Wed 3:30 AM" after midnight',
                          output.feed_formats(self.site))

    def test_a_title_that_lost_its_shape(self):
        with self.row(lambda x: x.update(title="Good Vibes Only (S16E13)")):
            self.assertTrue(any('must keep the "S16 E12 · Title" shape' in m for m in output.feed_formats(self.site)))

    def test_a_missing_field(self):
        with self.row(lambda x: x.pop("start")):
            self.assertTrue(any("lost its field(s) start" in m for m in output.feed_formats(self.site)))

    def test_an_after_midnight_airing_must_carry_its_weekday(self):
        def edit(s):
            sj = json.loads(s)
            for day in sj["days"]:
                for x in day["bravo"]:
                    if x.get("start", "")[:10] > day["date"]:
                        x["time"] = x["time"].split(" ", 1)[1]
                        return json.dumps(sj)
            self.skipTest("no after-midnight airing in this week's schedule")
        with self.changed("schedule.json", edit):
            self.assertTrue(any("it airs after midnight, so its time must carry the weekday" in m for m in output.feed_formats(self.site)))


class N10CalendarIds(Base):
    """A calendar app follows an event by its ID, so v2 must make exactly the IDs v1 makes (PLAN 2.2 item 2)."""

    def calendar_for(self, day, break_rule=False):
        """The event IDs this working tree's code makes from one fixture day's data."""
        work = tempfile.mkdtemp(prefix="ct-cal-", dir=self.tmp)
        site = os.path.join(work, "site")
        shutil.copytree(self.site, site)
        uids.parity.apply_fixture(os.path.join(uids.HERE, day), site)
        if break_rule:
            rule = 'uid = f"{slug(show)}-{key}@clubhousetonight.com"'
            code = read(os.path.join(site, "calfeed.py"))
            self.assertEqual(code.count(rule), 1, "calfeed.py's ID rule has moved; point this test at it")
            write(os.path.join(site, "calfeed.py"), code.replace(rule, 'uid = f"{slug(show)}_{key}@clubhousetonight.com"'))
        return uids.make_calendar(site, uids.moment(day))

    def test_a_changed_id_rule_is_caught(self):
        v1, _ = uids.recorded("day-dec08")
        said = output.calendar_ids_match(v1, self.calendar_for("day-dec08", break_rule=True), "day-dec08")
        self.says("N10", "the ID rule in calfeed.py was changed by one character (a hyphen became an underscore)", said,
                  re.compile(r"^N10 calendar\.ics \(day-dec08\): 26 event ID\(s\) v1 makes are gone: below-deck-s13e10@"))
        self.assertRegex(said[1], r"^N10 calendar\.ics \(day-dec08\): 26 event ID\(s\) v1 never made: below-deck_s13e10@")
        self.assertEqual(len(said), 2)   # the other 17 IDs (WWHL nights, premieres) come from rules this change did not touch

    def test_the_event_ids_equal_v1s_on_every_fixture_day(self):
        days = uids.days()
        self.assertGreaterEqual(len(days), 3)
        for day in days:
            with self.subTest(day=day):
                v1, notes = uids.recorded(day)
                self.assertGreater(len(v1), 30)
                self.assertRegex(" ".join(notes), r"from main at [0-9a-f]{7}", "the list must say which commit of main made it")
                made = self.calendar_for(day)
                self.assertEqual(output.calendar_ids_match(v1, made, day), [])
                self.assertEqual(made, v1, "same IDs, in the same order")

    def test_the_recorded_days_cover_a_double_episode_and_an_untimed_premiere(self):
        v1, _ = uids.recorded("day-dec08")
        self.assertIn("wife-swap-rh-edition-s2e1@clubhousetonight.com", v1)   # "S2 E1–2": one event, named for its first episode
        self.assertNotIn("wife-swap-rh-edition-s2e2@clubhousetonight.com", v1)
        self.assertIn("rhonj-20270119@clubhousetonight.com", v1)              # a premiere with a date and no time yet

    def test_one_id_more_or_less_is_named(self):
        v1 = ["a@x", "b@x", "c@x"]
        self.assertEqual(output.calendar_ids_match(v1, ["a@x", "b@x"], "t"), ["N10 calendar.ics (t): 1 event ID(s) v1 makes are gone: c@x"])
        self.assertEqual(output.calendar_ids_match(v1, v1 + ["d@x"], "t"), ["N10 calendar.ics (t): 1 event ID(s) v1 never made: d@x"])
        self.assertEqual(output.calendar_ids_match(v1, v1 + ["a@x"], "t"), ["N10 calendar.ics (t): an event ID is listed twice"])
        self.assertEqual(output.calendar_ids_match(v1, list(reversed(v1)), "t"), [])

    def test_an_event_id_listed_twice(self):
        first = re.search(r"^UID:(.+)$", read(self.p("calendar.ics")), re.M).group(1).strip()
        with self.changed("calendar.ics", lambda s: s.replace("END:VCALENDAR", f"BEGIN:VEVENT\nUID:{first}\nEND:VEVENT\nEND:VCALENDAR")):
            self.says("N10", "one calendar event ID appears twice", output.calendar_ids(self.site),
                      f"N10 calendar.ics lists the event ID {first} twice, so subscribers would see a duplicate")


class N11Sitemap(Base):
    def test_a_page_missing_from_the_sitemap(self):
        with self.changed("sitemap.xml", lambda s: s.replace("<url><loc>https://clubhousetonight.com/about</loc></url>", "")):
            self.says("N11", "the About page was taken out of sitemap.xml", output.sitemap(self.site),
                      "N11 about.html: a public page that is not in sitemap.xml (expected https://clubhousetonight.com/about)")

    def test_a_new_page_that_nobody_added(self):
        with self.changed("extras/new/index.html", lambda s: "<!doctype html><title>TEST FIXTURE</title>"):
            self.assertEqual(output.sitemap(self.site), ["N11 extras/new/index.html: a public page that is not in sitemap.xml (expected https://clubhousetonight.com/extras/new/)"])

    def test_the_sitemap_lists_a_page_that_is_noindex(self):
        with self.changed("sitemap.xml", lambda s: s.replace("</urlset>", "<url><loc>https://clubhousetonight.com/me</loc></url></urlset>")):
            self.assertEqual(output.sitemap(self.site), ["N11 sitemap.xml lists https://clubhousetonight.com/me, which is not a public, indexable page of this build"])

    def test_the_sitemap_lists_a_page_that_does_not_exist_or_lists_one_twice(self):
        with self.changed("sitemap.xml", lambda s: s.replace("</urlset>", "<url><loc>https://clubhousetonight.com/gone</loc></url><url><loc>https://clubhousetonight.com/about</loc></url></urlset>")):
            self.assertEqual(output.sitemap(self.site), ["N11 sitemap.xml lists https://clubhousetonight.com/about twice",
                                                         "N11 sitemap.xml lists https://clubhousetonight.com/gone, which is not a public, indexable page of this build"])

    def test_the_five_extras_pages_are_already_listed(self):
        """The plan expected these on the day-one list. main's build already lists them, so nothing needs an allowance."""
        listed = read(self.p("sitemap.xml"))
        for u in ("/extras/", "/extras/watch/", "/extras/watch/christmas/", "/extras/trips/", "/extras/episodes/rhobh/season-1/"):
            self.assertIn(f"<loc>https://clubhousetonight.com{u}</loc>", listed)
        self.assertFalse([k for k in day_one.KNOWN if k[0] == "N11"])


class N12OldAddresses(Base):
    def test_a_v1_address_that_stopped_answering(self):
        with self.changed("about.html", None):
            self.says("N12", "the About page was deleted with no redirect", output.v1_addresses_kept(self.site),
                      "N12 /about: v1 served this address (src/checks/v1_addresses.txt); this build neither serves it nor sends it on with a 301")

    def test_a_301_keeps_the_old_address_alive(self):
        rule = '\n[[redirects]]\n  from = "/about"\n  to = "/"\n  status = 301\n'
        with self.changed("about.html", None), self.changed("netlify.toml", lambda s: s + rule):
            self.assertEqual(output.v1_addresses_kept(self.site), [])

    def test_blocking_a_v1_address_counts_as_losing_it(self):
        rule = '\n[[redirects]]\n  from = "/schedule.json"\n  to = "/404.html"\n  status = 404\n  force = true\n'
        with self.changed("netlify.toml", lambda s: s + rule):
            self.assertEqual(output.v1_addresses_kept(self.site),
                             ["N12 /schedule.json: v1 served this address (src/checks/v1_addresses.txt); this build neither serves it nor sends it on with a 301"])

    def test_the_recorded_list_holds_the_addresses_people_use(self):
        listed = output._v1_list()
        for u in ("/", "/about", "/widget", "/developers", "/me", "/schedule.json", "/history.json", "/calendar.ics", "/tonight.txt", "/weekly.md",
                  "/extras/", "/extras/trips/", "/holiday-schedule", "/sw.js", "/widget.js"):
            self.assertIn(u, listed)
        for leaked in output.CLOSED_ON_PURPOSE:
            self.assertNotIn(leaked, listed)


class N14Stage(Base):
    def stage(self, value):
        return self.changed("src/stage.json", lambda s: json.dumps({"stage": value}))

    def no_guard(self):
        return self.changed("netlify.toml", lambda s: re.sub(r'\n    X-Robots-Tag = "noindex, nofollow"', "", s, count=1))

    def test_a_preview_without_its_noindex_header(self):
        with self.no_guard():
            self.says("N14", "the preview's noindex header was removed while the site is still marked preview", output.stage_guard(self.site),
                      "N14 this build is marked preview (src/stage.json), but netlify.toml no longer sends X-Robots-Tag: noindex on /*, so search engines could index the preview")

    def test_live_with_the_header_still_on_or_the_mockups_still_there(self):
        with self.stage("live"):
            self.assertEqual(output.stage_guard(self.site), [
                "N14 this build is marked live (src/stage.json), but netlify.toml still sends X-Robots-Tag: noindex on /*, which would take the site out of search",
                "N14 this build is marked live (src/stage.json), but the /v2-design/ mockups are still here; the cutover deletes them"])

    def test_live_passes_only_when_all_three_moved_together(self):
        moved = self.p("v2-design") + ".moved"
        with self.stage("live"), self.no_guard():
            os.rename(self.p("v2-design"), moved)
            try:
                self.assertEqual(output.stage_guard(self.site), [])
            finally:
                os.rename(moved, self.p("v2-design"))

    def test_an_unknown_stage_or_a_missing_marker(self):
        with self.stage("beta"):
            self.assertEqual(output.stage_guard(self.site), ['N14 src/stage.json: stage must be "preview" or "live", not \'beta\''])
        with self.changed("src/stage.json", None):
            self.assertRegex(output.stage_guard(self.site)[0], r"^N14 src/stage\.json is missing or unreadable")

    def test_today_it_is_a_preview(self):
        self.assertEqual(output.stage(ROOT), "preview")


class N16Noindex(Base):
    def test_the_me_page_without_its_robots_tag(self):
        with self.changed("me.html", lambda s: s.replace('<meta name="robots" content="noindex, nofollow">', "")):
            self.says("N16", "the /me page lost its noindex tag", output.noindex(self.site),
                      'N16 me.html: it must carry <meta name="robots" content="noindex">; this page is not meant for search results')

    def test_a_feed_that_lost_its_header_even_while_the_preview_guard_is_on(self):
        with self.changed("netlify.toml", lambda s: without_header(s, "/*.json", "X-Robots-Tag")):
            said = output.noindex(self.site)
            self.assertIn("N16 /schedule.json: the feed lost its X-Robots-Tag: noindex header in netlify.toml (the pages are what should rank, not the raw feeds)", said)
            self.assertIn("N16 /history.json: the feed lost its X-Robots-Tag: noindex header in netlify.toml (the pages are what should rank, not the raw feeds)", said)
            self.assertEqual(len(said), 2)

    def test_the_404_and_beta_pages_are_held_too(self):
        for name in ("404.html", "beta/slc-receipts/index.html"):
            with self.subTest(name=name), self.changed(name, lambda s: re.sub(r'<meta name="robots"[^>]*>', "", s)):
                self.assertEqual(output.noindex(self.site), [f'N16 {name}: it must carry <meta name="robots" content="noindex">; this page is not meant for search results'])


class N18OwnHostsOnly(Base):
    def add(self, name, text):
        return self.changed(name, lambda s: s.replace("</body>", text + "</body>", 1) if "</body>" in s else s + "\n" + text + "\n")

    def test_a_script_from_another_host(self):
        with self.add("about.html", '<script src="https://cdn.example.com/lib.js"></script>'):
            self.says("N18", "a page was given a script from another host", output.own_hosts_only(self.site),
                      "N18 about.html: loads https://cdn.example.com/lib.js from cdn.example.com; pages may load only from this site and the two analytics hosts")

    def test_every_other_way_of_loading_something(self):
        cases = [
            ("about.html", '<img src="//img.example.com/a.png" alt="">', "img.example.com"),
            ("about.html", '<link rel="stylesheet" href="https://fonts.example.com/css">', "fonts.example.com"),
            ("about.html", '<link rel="preconnect" href="https://pre.example.com">', "pre.example.com"),
            ("about.html", '<img srcset="/a.png 1x, https://set.example.com/b.png 2x" alt="">', "set.example.com"),
            ("about.html", '<iframe src="https://frame.example.com/"></iframe>', "frame.example.com"),
            ("extras/ui/extras.css", '.x{background:url(https://bg.example.com/x.png)}', "bg.example.com"),
            ("extras/ui/extras.css", '@import "https://import.example.com/x.css";', "import.example.com"),
            ("sw.js", 'fetch("https://api.example.com/x");', "api.example.com"),
            ("sw.js", 'const TEST_FIXTURE = document.createElement("script"); TEST_FIXTURE.src = "https://tag.example.com/t.js";', "tag.example.com"),
            ("sw.js", 'navigator.sendBeacon("https://beacon.example.com/b", "x");', "beacon.example.com"),
            ("sw.js", 'new WebSocket("wss://ws.example.com/s");', "ws.example.com"),
        ]
        for name, text, host in cases:
            with self.subTest(host=host), self.add(name, text):
                said = output.own_hosts_only(self.site)
                self.assertEqual(len(said), 1, said)
                self.assertRegex(said[0], r"^N18 %s: loads .+ from %s; pages may load only" % (re.escape(name), re.escape(host)))

    def test_links_to_other_sites_are_not_loads(self):
        with self.add("about.html", '<a href="https://www.bravotv.com/schedule">Bravo</a><link rel="canonical" href="https://example.com/x">'):
            self.assertEqual(output.own_hosts_only(self.site), [])

    def test_the_two_analytics_hosts_and_the_sites_own_address_are_allowed(self):
        home = read(self.p("index.html"))
        self.assertIn("https://static.cloudflareinsights.com/beacon.min.js", home)
        self.assertIn("https://cloud.umami.is/script.js", home)
        self.assertEqual(output.own_hosts_only(self.site), [])
        self.assertEqual(output.ANALYTICS_HOSTS, {"static.cloudflareinsights.com", "cloud.umami.is"})


class N19Cookies(Base):
    def test_a_script_that_sets_a_cookie(self):
        with self.changed("sw.js", lambda s: s + '\ndocument.cookie = "TEST_FIXTURE=1";\n'):
            self.says("N19", "a script was given a line that sets a cookie", output.no_cookies(self.site),
                      "N19 sw.js: it reads or sets a cookie; this site uses none (no cookies, no cookie banner)")

    def test_a_header_that_sets_a_cookie(self):
        block = '\n[[headers]]\n  for = "/about"\n  [headers.values]\n    Set-Cookie = "TEST_FIXTURE=1"\n'
        with self.changed("netlify.toml", lambda s: s + block):
            self.assertEqual(output.no_cookies(self.site), ["N19 netlify.toml: the header block for /about sets a cookie; this site uses none"])

    def test_a_function_that_sends_a_cookie(self):
        with self.changed("netlify/functions/test-fixture.js", lambda s: 'exports.handler = async () => ({ statusCode: 200, headers: { "Set-Cookie": "a=1" } });\n'):
            self.assertEqual(output.no_cookies(self.site), ["N19 netlify/functions/test-fixture.js: a function sends a Set-Cookie header; this site uses no cookies"])

    def test_saying_no_cookies_in_plain_words_is_fine(self):
        self.assertIn("No cookies", read(self.p("about.html")))
        self.assertEqual(output.no_cookies(self.site), [])


class N20Contrast(Base):
    """Every colour pair passes WCAG AA in both themes, worked out from src/ui/tokens.css and the show colours in data.js."""
    T = "src/ui/tokens.css"

    def token(self, name, value, dark=False):
        """A change that gives one token a new value: the light one, or the dark one."""
        def change(css):
            hits = list(re.finditer(r"--%s:([^;]+);" % re.escape(name), css))
            self.assertGreater(len(hits), 1 if dark else 0, f"--{name} has no {'dark' if dark else 'light'} value to change")
            m = hits[1 if dark else 0]
            return css[:m.start(1)] + value + css[m.end(1):]
        return change

    def test_every_pair_passes_today(self):
        self.assertEqual(output.contrast(self.site), [])
        light, dark, hol_l, hol_d = output.tokens(self.site)
        shows = output.show_colours(self.site)
        rows = output.contrast_pairs(light, dark, shows, hol_l, hol_d)
        self.assertGreaterEqual(len(rows), 32)
        self.assertGreaterEqual(len(shows), 15)
        for group, least in (("time", 2), ("peacock", 5)):
            self.assertGreaterEqual(len([r for r in rows if r["group"] == group]), least)
        self.assertEqual(len(output.tile_pairs(shows, light["badge-ink"])), len(shows))

    def test_an_air_time_colour_too_dim_in_dark(self):
        with self.changed(self.T, self.token("time", "#6a5a8c", dark=True)):
            said = output.contrast(self.site)
            self.says("N20", "the air-time colour in dark was made a dim violet (#6a5a8c)", said,
                      re.compile(r"^N20 contrast: Air time on a day card is [0-3]\.\d\d to 1 in dark \(WCAG AA needs 4\.5\)$"), row="N20 air times")
            self.assertTrue(all(" in dark " in m and "Air time" in m for m in said), said)   # light is untouched, and only air times moved

    def test_an_air_time_colour_too_pale_in_light(self):
        with self.changed(self.T, self.token("time", "#9d93bd")):
            said = output.contrast(self.site)
            self.assertTrue(said and all(re.match(r"N20 contrast: Air time on .* in light ", m) for m in said), said)

    def test_a_show_badge_colour_too_dark_for_its_letters(self):
        swap = lambda s: s.replace('"#ff2d55"', '"#8a1030"', 1)   # TEST FIXTURE colour, not a real show colour
        self.assertIn('"#ff2d55"', read(self.p("data.js")))
        with self.changed("data.js", swap):
            said = output.contrast(self.site)
            self.says("N20", "one show's bright colour was made a dark red (#8a1030, a test colour)", said,
                      "N20 contrast: the NY show tile's dark letters on #8a1030 are 1.97 to 1 (WCAG AA needs 4.5)", row="N20 show badges")
            # a show's colour also lights its own page, so the same change dims text there, and the check says that too
            self.assertIn("N20 contrast: Fine print on the page is 4.37 to 1 in light (WCAG AA needs 4.5)", said)

    def test_a_peacock_button_with_pale_letters(self):
        with self.changed(self.T, self.token("on-gold", "#a07a00")):
            said = output.contrast(self.site)
            self.says("N20", "the letters on the gold Watch on Peacock button were made a pale gold (#a07a00)", said,
                      "N20 contrast: Peacock: Watch on Peacock and the Peacock switch, gold start is 3.01 to 1 in light (WCAG AA needs 4.5)",
                      row="N20 Peacock buttons")
            self.assertEqual(len(said), 4, said)   # both ends of the gold gradient, in both themes (the token is the same in both)
            self.assertTrue(all("Watch on Peacock and the Peacock switch" in m for m in said), said)

    def test_the_tinted_peacock_action_in_a_list(self):
        with self.changed(self.T, self.token("gold-text", "#b98a1e")):
            said = output.contrast(self.site)
            self.assertTrue(any(m.startswith("N20 contrast: Peacock: Watch in a list (tinted gold) is ") and " in light " in m for m in said), said)
            self.assertFalse(any(" in dark " in m for m in said), "the dark value is a different token value and was not touched")

    def test_any_other_pair_is_held_too(self):
        with self.changed(self.T, self.token("mute", "#8a80a8")):
            said = output.contrast(self.site)
            self.assertTrue(any(m.startswith("N20 contrast: Second-line text on the page is ") for m in said), said)

    def test_large_text_only_needs_3_to_1(self):
        light, dark, hol_l, hol_d = output.tokens(self.site)
        rows = {r["what"]: r for r in output.contrast_pairs(light, dark, output.show_colours(self.site), hol_l, hol_d)}
        word = rows["Gradient headline word, pink end (large text)"]
        self.assertEqual(word["need"], 3.0)
        self.assertLess(word["light"], 4.5, "this pair is the reason the large-text bar exists; if it now clears 4.5, pick another")
        self.assertGreaterEqual(word["light"], 3.0)

    def test_the_glow_behind_a_see_through_card_is_counted(self):
        """Text can pass on the plain page and fail over the brightest part of the glow. The lowest ratio is the one judged."""
        self.assertEqual(output.contrast(self.site), [])
        with self.changed(self.T, self.token("w2", "85%")):          # the cyan light at 85% strength instead of 20%
            said = output.contrast(self.site)
            self.assertTrue(any(m.startswith("N20 contrast: Fine print on the page is ") and " in light " in m for m in said), said)

    def test_a_new_show_colour_joins_the_glow_and_the_tiles(self):
        light, dark, hol_l, hol_d = output.tokens(self.site)
        shows = output.show_colours(self.site)
        before = {r["what"]: r for r in output.contrast_pairs(light, dark, shows, hol_l, hol_d)}
        after = {r["what"]: r for r in output.contrast_pairs(light, dark, shows + [("TST", "#101010", "#000000")], hol_l, hol_d)}
        self.assertLess(after["Fine print on the page"]["light"], before["Fine print on the page"]["light"])
        self.assertLess(output.tile_pairs([("TST", "#101010", "#000000")], light["badge-ink"])[0]["ratio"], 1.2)

    def test_no_tokens_file_is_a_failure_not_a_pass(self):
        with self.changed(self.T, None):
            self.assertEqual(output.contrast(self.site), ["N20 src/ui/tokens.css is missing, so the contrast of the design tokens cannot be checked"])

    def test_a_token_that_went_missing(self):
        with self.changed(self.T, lambda s: s.replace("--pkc:#2a1d4d; ", "", 1).replace("--pkc:#ddd3f5; ", "", 1)):
            self.assertEqual(output.contrast(self.site), ["N20 src/ui/tokens.css has no --pkc token, and the contrast check needs it"])

    def test_a_token_that_is_not_a_plain_colour(self):
        with self.changed(self.T, self.token("time", "var(--ink)")):
            self.assertEqual(output.contrast(self.site), ["N20 src/ui/tokens.css: not a plain colour: var(--ink)"])

    def test_no_dark_block(self):
        with self.changed(self.T, lambda s: s.replace(":root{", ":rootless{", 2).replace(":rootless{", ":root{", 1)):
            self.assertEqual(output.contrast(self.site), ["N20 src/ui/tokens.css needs a light :root block and a dark one"])

    def test_the_numbers_match_the_script_the_approved_mockups_used(self):
        """The maths was ported from v2-design/src/contrast.js to Python. Same colours in, same ratios out."""
        js = os.path.join(ROOT, "v2-design", "src", "contrast.js")
        if not os.path.exists(js):
            self.skipTest("the Phase D mockups are gone (they are deleted at cutover)")
        import subprocess
        light, dark, hol_l, hol_d = output.tokens(self.site)
        shows = [list(x) for x in output.show_colours(self.site)]
        prog = ("const CT=require(%s);let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{const [L,D,S]=JSON.parse(s);"
                "console.log(JSON.stringify({rows:CT.check(L,D,S),tiles:CT.tiles(S,L['badge-ink'])}))})") % json.dumps(js)
        r = subprocess.run(["node", "-e", prog], input=json.dumps([light, dark, shows]), capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        theirs = json.loads(r.stdout)
        banner = [x for x in theirs["rows"] if x["what"].startswith("Christmas banner")]
        self.assertEqual(len(banner), 1, "the one row the tokens cannot answer yet (its two colours live in the Extras stylesheet)")
        rows = [x for x in theirs["rows"] if x not in banner]
        mine = output.contrast_pairs(light, dark, [tuple(x) for x in shows], hol_l, hol_d, more_glows=["#00a7a0"])
        self.assertEqual(len(mine), len(rows))
        for a, b in zip(mine, rows):
            self.assertEqual(a["need"], b["need"], a["what"])
            self.assertAlmostEqual(a["light"], b["l"], places=9, msg=a["what"])
            self.assertAlmostEqual(a["dark"], b["d"], places=9, msg=a["what"])
        tiles = output.tile_pairs([tuple(x) for x in shows], light["badge-ink"])
        self.assertEqual([t["code"] for t in tiles], [t["code"] for t in theirs["tiles"]])
        for a, b in zip(tiles, theirs["tiles"]):
            self.assertAlmostEqual(a["ratio"], b["r"], places=9, msg=a["code"])


class NetlifyRules(unittest.TestCase):
    def test_the_small_reader_reads_netlify_toml_exactly_as_tomllib_does(self):
        try:
            import tomllib
        except ImportError:
            self.skipTest("this Python has no tomllib to compare with")
        text = read(os.path.join(ROOT, "netlify.toml"))
        self.assertEqual(nr.mini_toml(text), tomllib.loads(text))
        self.assertGreater(len(nr.mini_toml(text)["redirects"]), 40)

    def test_the_checks_work_on_a_python_without_tomllib(self):
        with mock.patch.object(nr, "tomllib", None):
            cfg = nr.load(ROOT)
        self.assertTrue(nr.blocked(cfg, "/build.py"))

    def test_a_line_the_small_reader_cannot_read_is_an_error_not_a_guess(self):
        with self.assertRaises(ValueError):
            nr.mini_toml('[[redirects]]\n  from = ["/a", "/b"]\n')

    def test_addresses_and_rules(self):
        cfg = nr.load(ROOT)
        self.assertEqual(nr.addresses("index.html"), ["/", "/index.html"])
        self.assertEqual(nr.addresses("about.html"), ["/about", "/about.html"])
        self.assertEqual(nr.addresses("extras/watch/index.html"), ["/extras/watch/", "/extras/watch/index.html", "/extras/watch"])
        self.assertEqual(nr.addresses("schedule.json"), ["/schedule.json"])
        self.assertTrue(nr.blocked(cfg, "/src/checks/output.py"))
        self.assertTrue(nr.blocked(cfg, "/template"))
        self.assertTrue(nr.blocked(cfg, "/template.html"))
        self.assertFalse(nr.blocked(cfg, "/schedule.json"))
        self.assertEqual(nr.moved(cfg, "/real-housewives-christmas-episodes"), "/extras/watch/christmas/")
        self.assertIn("noindex", nr.headers_for(cfg, "/schedule.json")["x-robots-tag"])
        self.assertEqual(nr.headers_for(cfg, "/calendar.ics")["content-type"], "text/calendar; charset=utf-8")


if __name__ == "__main__":
    unittest.main()
