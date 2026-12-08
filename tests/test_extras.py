"""Clubhouse Extras data layer: schemas, cross-file rules, page generation (stdlib only).

Run: python3 -m unittest tests.test_extras
"""
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "extras"))
sys.path.insert(0, os.path.join(ROOT, "extras"))

import bundle  # noqa: E402
import common  # noqa: E402
import validate  # noqa: E402


class BrokenData(unittest.TestCase):
    """Each test breaks one thing in a copy of data/extras/ and expects the validator to catch it."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.d = os.path.join(self.tmp, "extras")
        shutil.copytree(common.DATA, self.d)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def edit(self, rel, fn):
        p = os.path.join(self.d, rel)
        obj = json.load(open(p, encoding="utf-8"))
        fn(obj)
        open(p, "w", encoding="utf-8").write(json.dumps(obj, ensure_ascii=False, indent=1))

    def errors(self):
        errs, _, _ = validate.validate(self.d)
        return "\n".join(errs)

    def test_real_data_is_clean(self):
        self.assertEqual(self.errors(), "")

    def test_bad_confidence_word(self):
        self.edit("editorial/holiday.json", lambda o: o["episodes"][0].update(confidence="ok"))
        self.assertIn("is not one of", self.errors())

    def test_unknown_source(self):
        self.edit("editorial/holiday.json", lambda o: o["episodes"][3]["sources"].append("made-up-source"))
        self.assertIn("unknown source 'made-up-source'", self.errors())

    def test_missing_required_field(self):
        self.edit("editorial/trips.json", lambda o: o["trips"][0].pop("hook"))
        self.assertIn("missing 'hook'", self.errors())

    def test_unknown_field(self):
        self.edit("seasons.json", lambda o: o["seasons"][0].update(colour="red"))
        self.assertIn("unknown field 'colour'", self.errors())

    def test_rank_gap(self):
        self.edit("editorial/holiday.json", lambda o: o["episodes"][-1].update(playlistRank=99))
        self.assertIn("playlistRank must run", self.errors())

    def test_dangling_episode(self):
        self.edit("editorial/holiday.json", lambda o: o["episodes"][0].update(episodeId="rhonj-s07e40"))
        self.assertIn("not in episodes/*.json", self.errors())

    def test_trip_episode_outside_season(self):
        self.edit("editorial/trips.json", lambda o: o["trips"][0].update(episodeIds=["rhobh-s02e99"]))
        self.assertIn("outside its season", self.errors())

    def test_no_home_pins(self):
        self.edit("editorial/trips.json", lambda o: o["trips"][0]["stops"][0].update(type="home"))
        self.assertIn("is not allowed", self.errors())

    def test_no_venue_at_a_residence(self):
        self.edit("editorial/trips.json", lambda o: o["trips"][0]["stops"][0].update(name="Kyle's house", precision="venue"))
        self.assertIn("looks like a private home", self.errors())

    def test_conflict_needs_both_sources(self):
        def f(o):
            fact = next(x for c in o["episodes"] for x in c["facts"] if x["confidence"] == "conflict")
            fact["sources"] = fact["sources"][:1]
        self.edit("editorial/cards/rhobh-s01.json", f)
        self.assertIn("a conflict needs both sources", self.errors())

    def test_shown_iconic_needs_episode(self):
        self.edit("editorial/iconic.json", lambda o: o["iconic"][-1].update(confidence="confirmed"))
        self.assertIn("needs its episode and a source", self.errors())

    def test_faq_count_must_match(self):
        self.edit("editorial/holiday.json", lambda o: o["faq"][-1].update(a="Holiday episodes turn up in 9 franchises."))
        self.assertIn("FAQ says 9 franchises", self.errors())

    def test_not_json(self):
        open(os.path.join(self.d, "seasons.json"), "w").write("{oops")
        self.assertIn("not valid JSON", self.errors())

    def test_cli_exit_code(self):
        self.edit("editorial/holiday.json", lambda o: o["episodes"][0].update(confidence="ok"))
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "extras", "validate.py"), "--data", self.d, "--quiet"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout)


class Pages(unittest.TestCase):
    def test_built_pages_up_to_date(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "extras", "make.py"), "--check"], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_peacock_rule(self):
        p = {"url": "https://www.peacocktv.com/x", "exact": True, "checked": "2026-12-07"}
        self.assertTrue(bundle.peacock_ok(p, datetime.date(2027, 1, 6)))   # 30 days
        self.assertFalse(bundle.peacock_ok(p, datetime.date(2027, 1, 7)))  # 31 days: hide until rechecked
        self.assertFalse(bundle.peacock_ok(dict(p, exact=False), datetime.date(2026, 12, 8)))
        self.assertFalse(bundle.peacock_ok(None, datetime.date(2026, 12, 8)))

    def test_christmas_counts_follow_data(self):
        data = bundle.load_all()
        x = bundle.christmas(data, datetime.date(2026, 12, 8))
        self.assertEqual(x["count"], 29)
        self.assertEqual(len(x["picks"]), 8)
        self.assertEqual(x["franchises"], 8)
        self.assertEqual([r["playlistRank"] for r in x["picks"]], list(range(1, 9)))
        self.assertTrue(all(r["watch"] for r in x["picks"]))
        self.assertFalse(any(r["watch"] for r in bundle.christmas(data, datetime.date(2027, 2, 1))["picks"]))

    def test_hub_stats_follow_data(self):
        h = bundle.hub(bundle.load_all())
        self.assertEqual((h["episodes"], h["hours"], h["franchises"]), (2222, 1595, 13))
        self.assertEqual((h["trips"], h["trips_confirmed"], h["countries"]), (166, 143, 37))
        self.assertEqual(len(h["iconic"]), 9)
        page = open(os.path.join(ROOT, "extras", "index.html"), encoding="utf-8").read()
        self.assertIn('data-to="2222">2,222<', page)
        self.assertIn("29 episodes · 8 to start with", page)

    def test_unconfirmed_iconic_ideas_stay_hidden(self):
        page = open(os.path.join(ROOT, "extras", "index.html"), encoding="utf-8").read()
        self.assertNotIn("Puppygate", page)
        self.assertNotIn("Scary Island", page.split('<div class="iconic">')[1].split("</div>")[0])

    def test_cards_page_matches_card_data(self):
        """Until Phase 4 rebuilds the card page, its embedded JSON and editorial/cards must agree."""
        raw = open(os.path.join(ROOT, "extras", "src", "cards.html"), encoding="utf-8").read()
        page = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', raw, re.S).group(1))
        cards = json.load(open(os.path.join(common.DATA, "editorial", "cards", "rhobh-s01.json"), encoding="utf-8"))
        eps = {e["id"]: e for e in json.load(open(os.path.join(common.DATA, "episodes", "rhobh.json"), encoding="utf-8"))["episodes"]}
        status = {"cast claim": "cast_claim"}
        self.assertEqual([e["id"] for e in page["episodes"]], [c["episodeId"] for c in cards["episodes"]])
        for pe, c in zip(page["episodes"], cards["episodes"]):
            self.assertEqual(pe["title"], eps[c["episodeId"]]["title"])
            self.assertEqual([(f["text"], status.get(f["status"], f["status"])) for f in pe["facts"]],
                             [(f["text"], f["confidence"]) for f in c["facts"]], pe["id"])

    def test_migration_maps_everything(self):
        for rev in ("65feae5", "8a386fc"):
            if subprocess.run(["git", "cat-file", "-e", rev], cwd=ROOT, capture_output=True).returncode:
                self.skipTest(f"shallow clone: the migration reads the prototype from commit {rev}")
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "extras", "migrate.py"), "--dry-run"],
                           capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("unmapped values: 0", r.stdout)


if __name__ == "__main__":
    unittest.main()
