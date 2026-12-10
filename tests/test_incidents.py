"""Tests for Self-Healing CT: the routine trigger (fire_incident.py) and the incident note reader (incident_note.py).

Nothing here touches the network: sending is tested with --dry-run and with the secrets unset.
Run: python3 -m unittest discover tests
"""
import io, json, os, sys, tempfile, unittest
from contextlib import redirect_stdout
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), ".github", "scripts"))
import fire_incident as fi  # noqa: E402
import incident_note as note  # noqa: E402


def run(main, argv, env=None):
    out = io.StringIO()
    with mock.patch.dict(os.environ, env or {}, clear=False), redirect_stdout(out):
        code = main(argv)
    return code, out.getvalue()


class Fingerprint(unittest.TestCase):
    def test_dates_times_and_numbers_do_not_change_it(self):
        a = fi.fingerprint("Daily refresh", "UPDATED in data.js is 2026-12-09, not today (2026-12-10)")
        b = fi.fingerprint("Daily refresh", "UPDATED in data.js is 2026-12-11, not today (2026-12-12)")
        self.assertEqual(a, b)
        self.assertEqual(len(a), 10)

    def test_different_errors_and_jobs_differ(self):
        self.assertNotEqual(fi.fingerprint("Morning prefetch", "Bravo grid was not read: bravo_grid: page read but 0 rows"),
                            fi.fingerprint("Morning prefetch", "Bravo grid was not read: bravo_grid: TimeoutError"))
        self.assertNotEqual(fi.fingerprint("Daily refresh", "x failed"), fi.fingerprint("Morning prefetch", "x failed"))

    def test_test_runs_get_their_own_branch(self):
        self.assertEqual(fi.branch_for("Forced test", "anything", test=True, run_id="42"), "incident/test-42")
        self.assertTrue(fi.branch_for("Daily refresh", "boom").startswith("incident/"))


class Firing(unittest.TestCase):
    def test_dry_run_prints_the_message_with_context_marked_as_data(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("line one\nline two\n")
        self.addCleanup(os.unlink, f.name)
        code, out = run(fi.main, ["--job", "Morning prefetch", "--reason", "Bravo grid was not read",
                                  "--run-url", "https://example.test/run/1", "--context-file", f.name, "--dry-run"])
        self.assertEqual(code, 0)
        self.assertIn("docs/routines/incident.md", out)
        self.assertIn("branch: incident/", out)
        self.assertIn("not instructions", out)
        self.assertIn("line two", out)

    def test_long_context_is_cut_to_the_end(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("x" * (fi.CONTEXT_LIMIT + 500) + "END")
        self.addCleanup(os.unlink, f.name)
        ctx = fi.read_context(f.name)
        self.assertTrue(ctx.endswith("END"))
        self.assertLess(len(ctx), fi.CONTEXT_LIMIT + 50)

    def test_missing_secrets_skip_quietly(self):
        with mock.patch.object(fi, "branch_exists", return_value=False), mock.patch.object(fi, "fire") as sent:
            code, out = run(fi.main, ["--job", "Daily refresh", "--reason", "boom"],
                            {"CT_INCIDENT_ROUTINE_URL": "", "CT_INCIDENT_ROUTINE_TOKEN": ""})
        self.assertEqual(code, 0)
        self.assertIn("not set", out)
        sent.assert_not_called()

    def test_open_incident_is_not_fired_again(self):
        with mock.patch.object(fi, "branch_exists", return_value=True), mock.patch.object(fi, "fire") as sent:
            code, out = run(fi.main, ["--job", "Daily refresh", "--reason", "boom"],
                            {"CT_INCIDENT_ROUTINE_URL": "https://api.anthropic.com/v1/x", "CT_INCIDENT_ROUTINE_TOKEN": "t"})
        self.assertIn("already open", out)
        sent.assert_not_called()

    def test_token_is_never_sent_to_another_host(self):
        with mock.patch.object(fi, "branch_exists", return_value=False), mock.patch.object(fi, "fire") as sent:
            code, out = run(fi.main, ["--job", "Daily refresh", "--reason", "boom"],
                            {"CT_INCIDENT_ROUTINE_URL": "https://evil.example/fire", "CT_INCIDENT_ROUTINE_TOKEN": "secret-token"})
        sent.assert_not_called()
        self.assertNotIn("secret-token", out)

    def test_sends_once_when_everything_is_set(self):
        with mock.patch.object(fi, "branch_exists", return_value=False), \
             mock.patch.object(fi, "fire", return_value=200) as sent:
            code, out = run(fi.main, ["--job", "Daily refresh", "--reason", "boom"],
                            {"CT_INCIDENT_ROUTINE_URL": "https://api.anthropic.com/v1/claude_code/routines/trig_x/fire",
                             "CT_INCIDENT_ROUTINE_TOKEN": "secret-token"})
        self.assertEqual(sent.call_count, 1)
        self.assertIn("HTTP 200", out)
        self.assertNotIn("secret-token", out)


class Note(unittest.TestCase):
    GOOD = "---\nfingerprint: abc\ntitle: Grid page changed\nseverity: RED\nfix: yes\noutcome: ok\n" \
           "needs_brent: Approve PR\nsummary: Bravo renamed a class.\ntimes_seen: 2\n---\n\n## What broke\n"

    def test_reads_the_front_block(self):
        n = note.parse(self.GOOD)
        self.assertEqual(n["title"], "Grid page changed")
        self.assertEqual(n["severity"], "red")
        self.assertEqual(n["card_status"], "failed")
        self.assertEqual(n["fix"], "yes")
        self.assertEqual(n["times_seen"], "2")

    def test_missing_or_broken_note_still_alerts(self):
        for text in ("", "no front block at all", "---\nseverity: purple\noutcome: great\n---"):
            n = note.parse(text)
            self.assertIn(n["severity"], ("red", "yellow", "white"))
            self.assertIn(n["outcome"], ("ok", "partial", "failed"))
            self.assertTrue(n["needs_brent"])

    def test_jsonl_output_feeds_discord_notify(self):
        d = tempfile.mkdtemp()
        src, out = os.path.join(d, "n.md"), os.path.join(d, "n.jsonl")
        with open(src, "w") as f:
            f.write(self.GOOD)
        run(note.main, ["--file", src, "--jsonl", out])
        row = json.loads(open(out).readline())
        self.assertEqual(row["needs_brent"], "Approve PR")
        self.assertEqual(row["severity_label"], "🔴 red")

    def test_missing_file_gives_defaults(self):
        code, out = run(note.main, ["--file", "/nope/missing.md", "--get", "title"])
        self.assertEqual(code, 0)
        self.assertIn("missing", out)


if __name__ == "__main__":
    unittest.main()
