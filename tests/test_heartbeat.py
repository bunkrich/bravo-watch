"""Tests for the failure-alert decision (.github/heartbeat.py, Track P1, D-01).

Rule under test (PLAN 2.7.16): the alert fires only when the run is missing (UPDATED isn't today), failed,
or manual_help_needed = yes. Never for partial.
Run: python3 -m unittest discover tests
"""
import importlib.util, os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPT = os.path.join(ROOT, ".github", "heartbeat.py")
_spec = importlib.util.spec_from_file_location("heartbeat", SCRIPT)
hb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hb)

OPS_HEAD = ("date,started_et,finished_et,minutes,outcome,web_searches,pages_opened,ledger_rows,episodes_added,episodes_changed,"
            "titles_or_synopses_added,wwhl_nights_added,wwhl_guests_added,peacock_links_added,radar_changes,schedule_changes_logged,"
            "self_corrections,check_errors_fixed,tba_remaining,sources_unreadable,manual_help_needed,heaviest_step,notes,grid_source,"
            "grid_age_hours,diff_items,diff_applied,facts_changed,conflicts_found,conflicts_open,stale_facts,news_checked,news_changes")
WEEK_HEAD = ("date,started_et,finished_et,minutes,outcome,web_searches,pages_opened,rows_checked,daily_errors_found,err_time,err_title,"
             "err_guest,err_missing_row,err_extra_row,err_link,bravo_changes_since_daily,archive_rows_checked,archive_fixes,"
             "peacock_links_added,premieres_added,radar_added,radar_removed,ledger_rows_graded,sources_unreadable,notes")


def ops_row(date="2026-12-08", outcome="ok", help_="no", notes="all good", unreadable=""):
    return f'{date},06:13,06:18,5,{outcome},10,5,1,0,0,0,0,0,0,0,0,0,0,0,{unreadable},{help_},radar,"{notes}",today,0.0,0,0,0,0,0,0,3,0'


def ops(*rows):
    return hb.read_rows("\n".join([OPS_HEAD, *rows]) + "\n")


class Daily(unittest.TestCase):
    T = "2026-12-08"

    def test_ok_today_is_success(self):
        self.assertEqual(hb.decide("daily", ops(ops_row()), self.T, self.T)[0], "success")

    def test_partial_never_alerts(self):
        v, why = hb.decide("daily", ops(ops_row(outcome="partial", unreadable="latenighter;seat42f")), self.T, self.T)
        self.assertEqual(v, "success", why)

    def test_failed_alerts(self):
        v, why = hb.decide("daily", ops(ops_row(outcome="failed")), self.T, self.T)
        self.assertEqual(v, "fail")
        self.assertIn("outcome=failed", why)

    def test_manual_help_alerts_even_when_ok_or_partial(self):
        for outcome in ("ok", "partial"):
            v, why = hb.decide("daily", ops(ops_row(outcome=outcome, help_="yes")), self.T, self.T)
            self.assertEqual(v, "fail", outcome)
            self.assertIn("manual_help_needed=yes", why)

    def test_manual_help_is_read_past_quoted_commas(self):
        # sources_unreadable and notes sit around the column; a comma inside the quoted notes must not shift it
        rows = ops(ops_row(outcome="partial", help_="yes", notes="a, b, c, yes, no"))
        self.assertEqual(rows[-1]["manual_help_needed"], "yes")
        rows = ops(ops_row(outcome="partial", help_="no", notes="needs help, yes, really"))
        self.assertEqual(hb.decide("daily", rows, self.T, self.T)[0], "success")

    def test_updated_not_today_alerts(self):
        v, why = hb.decide("daily", ops(ops_row()), self.T, "2026-12-07")
        self.assertEqual(v, "fail")
        self.assertIn("UPDATED", why)
        self.assertEqual(hb.decide("daily", ops(ops_row()), self.T, "")[0], "fail")
        self.assertEqual(hb.decide("daily", ops(ops_row()), self.T, None)[0], "fail")

    def test_only_the_newest_row_counts(self):
        rows = ops(ops_row(date="2026-12-07", outcome="failed", help_="yes"), ops_row())
        self.assertEqual(hb.decide("daily", rows, self.T, self.T)[0], "success")
        rows = ops(ops_row(date="2026-12-07"), ops_row(outcome="failed"))
        self.assertEqual(hb.decide("daily", rows, self.T, self.T)[0], "fail")

    def test_missed_blank_and_unknown_outcomes_alert(self):
        for outcome in ("missed", "", "OKAY", "success"):
            self.assertEqual(hb.decide("daily", ops(ops_row(outcome=outcome)), self.T, self.T)[0], "fail", outcome)

    def test_outcome_and_help_ignore_case_and_spaces(self):
        rows = ops(ops_row(outcome=" Partial ", help_=" YES "))
        self.assertEqual(hb.decide("daily", rows, self.T, self.T)[0], "fail")
        rows = ops(ops_row(outcome=" OK ", help_=" No "))
        self.assertEqual(hb.decide("daily", rows, self.T, self.T)[0], "success")

    def test_empty_or_header_only_log_alerts(self):
        self.assertEqual(hb.decide("daily", hb.read_rows(""), self.T, self.T)[0], "fail")
        self.assertEqual(hb.decide("daily", hb.read_rows(OPS_HEAD + "\n"), self.T, self.T)[0], "fail")

    def test_old_short_rows_are_padded(self):
        # rows written before the Dec 6 columns existed are shorter than the header
        short = "2026-12-01,06:14,06:21,7,partial,12,0,0,0,0,0,0,0,0,0,0,0,0,0,bravo_schedule,yes,peacock_links,note"
        rows = ops(short)
        self.assertEqual(rows[-1]["manual_help_needed"], "yes")
        self.assertEqual(rows[-1]["news_changes"], "")

    def test_bad_kind(self):
        with self.assertRaises(ValueError):
            hb.decide("hourly", ops(ops_row()), self.T, self.T)


class Weekly(unittest.TestCase):
    def rows(self, outcome):
        return hb.read_rows(f'{WEEK_HEAD}\n2026-12-05,13:37,13:42,5,{outcome},20,18,22,6,3,0,0,3,0,0,0,17,0,0,0,0,0,4,1,"a, b"\n')

    def test_ok_and_partial_are_success(self):
        for o in ("ok", "partial"):
            self.assertEqual(hb.decide("weekly", self.rows(o), "2026-12-05")[0], "success", o)

    def test_failed_alerts(self):
        self.assertEqual(hb.decide("weekly", self.rows("failed"), "2026-12-05")[0], "fail")

    def test_weekly_ignores_updated(self):
        self.assertEqual(hb.decide("weekly", self.rows("ok"), "2026-12-05", "2026-01-01")[0], "success")


class ReadUpdated(unittest.TestCase):
    def test_reads_const(self):
        self.assertEqual(hb.read_updated('// x\nconst UPDATED = "2026-12-08";\nconst LISTED_THROUGH = "2026-12-21";'), "2026-12-08")

    def test_ignores_other_names_and_comments_on_the_line(self):
        self.assertEqual(hb.read_updated('const NOT_UPDATED = "2026-01-01";\nconst UPDATED="2026-12-08"; /* bumped */'), "2026-12-08")

    def test_missing(self):
        self.assertEqual(hb.read_updated("const X = 1;"), "")
        self.assertEqual(hb.read_updated(""), "")

    def test_real_data_js(self):
        with open(os.path.join(ROOT, "data.js"), encoding="utf-8") as f:
            self.assertRegex(hb.read_updated(f.read()), r"^\d{4}-\d{2}-\d{2}$")


class CommandLine(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)

    def test_daily_cli(self):
        with tempfile.TemporaryDirectory() as d:
            log, data = os.path.join(d, "ops.csv"), os.path.join(d, "data.js")
            for path, text in ((log, OPS_HEAD + "\n" + ops_row(outcome="partial") + "\n"), (data, 'const UPDATED = "2026-12-08";\n')):
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
            r = self.run_cli("--kind", "daily", "--log", log, "--data", data, "--today", "2026-12-08")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(r.stdout.startswith("success\t"), r.stdout)
            r = self.run_cli("--kind", "daily", "--log", log, "--data", data, "--today", "2026-12-09")
            self.assertTrue(r.stdout.startswith("fail\t"), r.stdout)

    def test_missing_files_fail_loudly_but_do_not_crash(self):
        r = self.run_cli("--kind", "daily", "--log", "/nonexistent/ops.csv", "--data", "/nonexistent/data.js", "--today", "2026-12-08")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(r.stdout.startswith("fail\t"), r.stdout)

    def test_bad_today_is_an_argument_error(self):
        r = self.run_cli("--kind", "weekly", "--log", "x", "--today", "Dec 8")
        self.assertNotEqual(r.returncode, 0)

    def test_real_logs_parse(self):
        for kind, log in (("daily", "logs/ops-log.csv"), ("weekly", "logs/deep-dive-log.csv")):
            r = self.run_cli("--kind", kind, "--log", os.path.join(ROOT, log), "--data", os.path.join(ROOT, "data.js"), "--today", "2026-12-08")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertRegex(r.stdout, r"^(success|fail)\t")


if __name__ == "__main__":
    unittest.main()
