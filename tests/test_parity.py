"""Proof that the parity script can fail (PLAN 6.6). Phase 1 shows each of these on purpose before anything is built on parity.

Each test starts from two real builds that match (main and this working tree, the Dec 8 fixture day at 3:00 PM ET),
breaks one thing in v2's output, and requires parity to name it. The messages are also written to .parity/proof-parity.md
so they can be pasted into a PR.

Needs git, node and a headless Chrome, like the parity script itself. Takes about 20 seconds.
Run: python3 -m unittest discover tests        (or: python3 -m unittest tests/test_parity.py -v)
"""
import json
import os
import re
import shutil
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "parity"))
import run as parity  # noqa: E402

DAY = os.path.join(HERE, "fixtures", "day-dec08")
NOW = "2026-12-08T15:00:00-05:00"
PROOF = []


def setUpModule():
    if parity.browser() is None:
        raise unittest.SkipTest("no headless Chrome here; the parity script itself fails loudly in that case (see NoBrowser)")


class Proofs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="ct-parity-test-")
        cls.rules = parity.load_manifest()
        cls.main, cls.v2, cls.meta = parity.prepare("origin/main", False, cls.tmp)
        cls.case = {"name": "day-dec08 @ 3:00 PM ET", "now": NOW, "data": DAY}
        cls.base = parity.run_case(cls.case, cls.main, cls.v2, cls.rules)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)
        os.makedirs(parity.OUT, exist_ok=True)
        with open(os.path.join(parity.OUT, "proof-parity.md"), "w", encoding="utf-8") as f:
            f.write("| What was broken on purpose | What parity said |\n|---|---|\n")
            for what, said in PROOF:
                f.write(f"| {what} | {said.replace('|', '¦')} |\n")

    def problems(self):
        rows, probs = parity.compare(self.main, self.v2, self.rules)
        for _, more in parity.both_sides_checks(self.main, self.v2):
            probs += more
        return probs

    def tamper(self, path, change):
        """Change one v2 output file, collect what parity says, then put the file back."""
        full = os.path.join(self.v2, path)
        before = parity.read(full).decode("utf-8")
        after = change(before)
        self.assertNotEqual(before, after, f"the tamper did not change {path}")
        parity.write_text(full, after)
        try:
            return self.problems()
        finally:
            parity.write_text(full, before)

    def said(self, what, probs, pattern):
        hit = [p for p in probs if re.search(pattern, p)]
        self.assertTrue(hit, f"parity did not report it. It said: {probs}")
        PROOF.append((what, hit[0][:330]))

    def test_0_the_two_builds_match_to_begin_with(self):
        self.assertEqual(self.base["problems"], [])
        self.assertEqual(self.problems(), [])
        self.assertGreater(len(self.base["rows"]), 150)
        for side in ("main", "v2"):
            self.assertEqual(self.base["frozen"][side]["chrome"], 1, "the frozen clock must reach v1's pre-render exactly once")

    def test_1_a_changed_air_time_fails(self):
        probs = self.tamper("rhony.html", lambda s: s.replace("8:00 PM", "9:00 PM", 1))
        self.said("One air time on a page: 8:00 PM became 9:00 PM in v2's rhony.html", probs, r"^rhony\.html: differs")
        probs = self.tamper("schedule.json", lambda s: s.replace('"time":"8:00 PM"', '"time":"9:00 PM"', 1))
        self.said("One air time in a feed: the same change in v2's schedule.json", probs, r"^schedule\.json: differs")
        self.said("(the same change, seen by the feed-format check)", probs, r"N09 schedule\.json .* disagree")

    def test_2_a_dropped_calendar_event_fails(self):
        probs = self.tamper("calendar.ics", lambda s: re.sub(r"BEGIN:VEVENT.*?END:VEVENT\r?\n", "", s, count=1, flags=re.S))
        self.said("One calendar event removed from v2's calendar.ics", probs, r"calendar\.ics: v2 lost 1 event ID")
        self.said("(the same change, seen by the byte comparison)", probs, r"^calendar\.ics: differs")

    def test_3_a_changed_status_tag_fails(self):
        probs = self.tamper("schedule.json", lambda s: s.replace('"status":"li"', '"status":"ok"', 1))
        self.said('One status tag: a "TV listing" row became "confirmed" in v2\'s schedule.json', probs, r"^schedule\.json: differs")
        probs = self.tamper("history.json", lambda s: s.replace('"ok"', '"li"', 1))
        self.said("One status tag in the archive (v2's history.json)", probs, r"^history\.json: differs")

    def test_4_an_unclassified_file_fails(self):
        stray = os.path.join(self.v2, "mystery.bin")
        parity.write_text(stray, "nobody listed me")
        try:
            probs = self.problems()
        finally:
            os.remove(stray)
        self.said("A file nobody listed (mystery.bin) added to v2", probs, r"^mystery\.bin: in no class")

    def test_5_a_file_that_is_only_in_v2_fails_even_with_a_known_extension(self):
        stray = os.path.join(self.v2, "surprise.html")
        parity.write_text(stray, "<!doctype html>")
        try:
            probs = self.problems()
        finally:
            os.remove(stray)
        self.said("A new page (surprise.html) that the manifest does not list as new", probs, r"^surprise\.html: only v2 has it")

    def test_6_a_page_missing_from_v2_fails(self):
        full = os.path.join(self.v2, "wwhl.html")
        keep = parity.read(full).decode("utf-8")
        os.remove(full)
        try:
            probs = self.problems()
        finally:
            parity.write_text(full, keep)
        self.said("A page (wwhl.html) deleted from v2", probs, r"^wwhl\.html: v2 is missing it")
        self.said("(the same change, seen by the old-address check)", probs, r"N12 /wwhl: main serves this address")

    def test_7_more_than_the_build_id_changing_in_sw_js_fails(self):
        probs = self.tamper("sw.js", lambda s: s.replace('"/about"', '"/about-us"', 1))
        self.said("sw.js may differ only in the build ID: one cached address changed", probs, r"^sw\.js: differs in more than the build ID")

    def test_8_a_line_of_mains_netlify_toml_dropped_fails(self):
        probs = self.tamper("netlify.toml", lambda s: s.replace('  from = "/build.py"\n', "", 1))
        self.said("netlify.toml may only gain lines: one of main's lines removed", probs, r"^netlify\.toml: v2 may only add lines")

    def test_9_main_changing_a_data_rule_fails_until_it_is_ported(self):
        """main keeps its rules in check.js, v2 in src/checks/data_rules.js: a rule changed on main must not be missed."""
        full = os.path.join(self.main, "check.js")
        before = parity.read(full).decode("utf-8")
        self.assertIn(">=7", before)
        parity.write_text(full, before.replace(">=7", ">=6", 1))
        try:
            probs = self.problems()
        finally:
            parity.write_text(full, before)
        self.said("main changed a data rule (RADAR verified within 6 days, not 7) and v2 has not ported it", probs, r"^main's check\.js is no longer .* main changed a rule")

    def test_9b_main_changing_a_bundle_rule_fails_until_it_is_ported(self):
        full = os.path.join(self.main, "validate.py")
        before = parity.read(full).decode("utf-8")
        self.assertIn("12_000", before)
        parity.write_text(full, before.replace("12_000", "14_000", 1))
        try:
            probs = self.problems()
        finally:
            parity.write_text(full, before)
        self.said("main changed a bundle rule (page budget 14,000, not 12,000) and v2 has not ported it", probs, r"^main's validate\.py is no longer .* main changed a rule")

    def test_9c_a_recorded_calendar_id_list_that_main_no_longer_makes_fails(self):
        self.assertEqual(parity.check_recorded_ids(DAY, self.main), [])
        self.assertIn(("recorded calendar IDs still match main (N10)", []), self.base["checks"])
        stale = os.path.join(self.tmp, "stale", "day-dec08")
        os.makedirs(stale)
        listed = parity.read(os.path.join(DAY, "calendar-uids.txt")).decode("utf-8")
        parity.write_text(os.path.join(stale, "calendar-uids.txt"), listed.replace("rhop-s11e8@", "rhop-s11e80@", 1))
        self.said("One ID in a fixture day's recorded calendar list was changed, so it no longer matches what main makes",
                  parity.check_recorded_ids(stale, self.main), r"calendar-uids\.txt no longer matches the calendar main makes .*recorded but no longer made: rhop-s11e80@")
        os.remove(os.path.join(stale, "calendar-uids.txt"))
        self.said("(a fixture day with no recorded list at all)", parity.check_recorded_ids(stale, self.main), r"calendar-uids\.txt is missing")


class NoBrowser(unittest.TestCase):
    def test_no_browser_is_a_failure_not_a_skip(self):
        """Parity with no Chrome on PATH: the homepage step is NOT RUN and the case fails."""
        bindir = tempfile.mkdtemp(prefix="ct-nobrowser-")
        try:
            for tool in ("node", "git", "python3"):
                os.symlink(shutil.which(tool), os.path.join(bindir, tool))
            self.assertIsNone(parity.browser(bindir))
            res = parity.run_case({"name": "no browser", "now": NOW}, "/nonexistent-main", "/nonexistent-v2", [], path=bindir)
            self.assertEqual(res["rows"], [], "nothing may be compared without the pre-render")
            self.assertTrue(any("NOT RUN" in p and "R-07" in p for p in res["problems"]), res["problems"])
            PROOF.append(("No headless Chrome on PATH", res["problems"][0][:330]))
        finally:
            shutil.rmtree(bindir, ignore_errors=True)


class TwoRuns(unittest.TestCase):
    """The same frozen moment, built twice at different real times, must give the same bytes (PLAN 6.6, risk 3)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="ct-parity-test-")
        _, cls.v2, cls.meta = parity.prepare("origin/main", False, cls.tmp)
        parity.apply_fixture(DAY, cls.v2)
        parity.commit_copy(cls.v2)
        cls.sha = parity.sh(["git", "rev-parse", "HEAD"], cwd=cls.v2).stdout.strip()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def build(self, now):
        parity.reset_copy(self.v2, self.sha)
        b = parity.run_build(self.v2, now, "v2")
        self.assertTrue(b["ok"], b["out"][-600:])
        return {p: parity.read(full) for p, full in parity.walk(self.v2).items()}

    def test_same_moment_twice_gives_the_same_bytes(self):
        first = self.build(NOW)
        started = time.time()
        while int(time.time()) == int(started):   # make sure the real clock has moved to another second
            time.sleep(0.05)
        second = self.build(NOW)
        differ = sorted(p for p in set(first) | set(second) if first.get(p) != second.get(p))
        self.assertEqual(differ, [], "these files changed between two builds frozen at the same moment, so a clock was missed")

    def test_a_different_moment_changes_the_output(self):
        """The control: if freezing did nothing, the test above would pass for the wrong reason."""
        a, b = self.build("2026-12-08T05:59:00-05:00"), self.build("2026-12-08T06:00:00-05:00")
        differ = sorted(p for p in a if a[p] != b.get(p))
        for must in ("index.html", "tonight.txt", "schedule.json", "wwhl.html"):
            self.assertIn(must, differ, f"{must} should change when the TV day rolls over at 6:00 AM ET")
        day = lambda files: json.loads(files["schedule.json"])["days"][1]["date"]
        self.assertEqual((day(a), day(b)), ("2026-12-07", "2026-12-08"), "the feeds must follow the frozen clock across 6:00 AM ET")


class ClockCoverage(unittest.TestCase):
    def test_a_time_source_the_freeze_does_not_cover_is_reported(self):
        tmp = tempfile.mkdtemp(prefix="ct-cover-")
        try:
            parity.write_text(os.path.join(tmp, "template.html"), "<script>\nconst t = performance.now();\n</script>")
            parity.write_text(os.path.join(tmp, "build.py"), "import time\nstart = time.monotonic()\n")
            parity.write_text(os.path.join(tmp, "costlog.py"), "import os\nos.path.getmtime('x')  # not build code\n")
            got = parity.clock_coverage(tmp, "v2")
            self.assertEqual(len(got), 2, got)
            self.assertTrue(any("template.html:2" in g and "performance.now" in g for g in got), got)
            self.assertTrue(any("build.py:2" in g and "time.monotonic" in g for g in got), got)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_todays_build_code_uses_nothing_uncovered(self):
        self.assertEqual(parity.clock_coverage(parity.REPO, "v2"), [])


class Manifest(unittest.TestCase):
    def test_every_rule_is_well_formed_and_by_design_names_a_decision(self):
        for r in parity.load_manifest():
            self.assertIn(r["class"], parity.CLASSES)
            if r["class"] == "by-design":
                self.assertTrue(r["decision"] and r["check"] in ("build-id", "additions-only", "source"))

    def test_first_match_wins_and_nothing_is_a_catch_all(self):
        rules = parity.load_manifest()
        self.assertEqual(parity.classify("index.html", rules)["class"], "identical")
        self.assertEqual(parity.classify("index.html", rules).get("mask"), "build-id")
        self.assertEqual(parity.classify("tests/parity/run.py", rules)["class"], "new")
        self.assertEqual(parity.classify("tests/test_reconcile.py", rules)["class"], "identical")
        self.assertEqual(parity.classify("version.txt", rules)["class"], "by-design")
        self.assertIsNone(parity.classify("mystery.bin", rules))
        self.assertIsNone(parity.classify("some/new/folder/page.html", rules))

    def test_a_facts_file_with_no_reader_fails(self):
        rules = [dict(r) for r in parity.load_manifest()]
        rules.insert(0, {"class": "facts", "match": ["rhony.html"], "reader": "show-page", "why": "test", "_res": [parity.glob_re("rhony.html")]})
        tmp = tempfile.mkdtemp(prefix="ct-facts-")
        try:
            for side in ("a", "b"):
                os.makedirs(os.path.join(tmp, side))
                parity.write_text(os.path.join(tmp, side, "rhony.html"), "<p>same</p>")
            _, probs = parity.compare(os.path.join(tmp, "a"), os.path.join(tmp, "b"), rules)
            self.assertTrue(any("no facts reader" in p for p in probs), probs)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
