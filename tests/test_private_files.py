"""Tests that a private file stays private at every address Netlify serves it at (netlify.toml).

Netlify serves x.html at /x too, and dir/index.html at /dir/. A rule that only blocks "/x.html" leaves the raw file
open at "/x": until Dec 9, 2026 that was true of /template, /widget.tpl and /developers.tpl on the live site.

Each rule test starts from good rules, breaks one thing, and proves the check names the address left open.
Run: python3 -m unittest discover tests
"""
import os, re, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SKIP = {".git", "node_modules", "__pycache__", ".netlify"}  # never part of the published site


def redirects(toml):
    """Every [[redirects]] rule in a netlify.toml, as a dict of its keys (values as written, without quotes)."""
    tables = re.split(r"^\s*(?=\[)", toml, flags=re.M)
    return [dict(re.findall(r'^\s*(\w+)\s*=\s*"?([^"\n]*?)"?\s*$', t, re.M))
            for t in tables if t.startswith("[[redirects]]")]


def blocks(toml):
    """The addresses that answer 404 whatever file exists there: status 404 and force (without force the file wins)."""
    return [r["from"] for r in redirects(toml) if r.get("status") == "404" and r.get("force") == "true"]


def blocked(path, froms):
    """Does a block rule cover this address? Netlify ignores a trailing slash, and "/dir/*" also covers "/dir"."""
    path = path.rstrip("/") or "/"
    for f in froms:
        if f.endswith("/*"):
            if path == f[:-2] or path.startswith(f[:-1]):
                return True
        elif path == (f.rstrip("/") or "/"):
            return True
    return False


def short_address(path):
    """The second address Netlify serves an HTML file at: /x for /x.html, /dir/ for /dir/index.html. None for other files."""
    for ext in (".html", ".htm"):
        if path.endswith(ext):
            short = path[:-len(ext)]
            return short[:-len("index")] if short.endswith("/index") else short
    return None


def left_open(paths, froms):
    """Short addresses that would still serve a file whose own address is blocked."""
    out = []
    for p in sorted(set(paths)):
        s = short_address(p)
        if s and blocked(p, froms) and not blocked(s, froms):
            out.append(s)
    return out


def rule(path, force=True):
    return '[[redirects]]\n  from = "%s"\n  to = "/404.html"\n  status = 404\n%s' % (path, "  force = true\n" if force else "")


GOOD = rule("/template.html") + rule("/template") + rule("/extras/src/*") + rule("/build.py")
FILES = ["/template.html", "/extras/src/hub.html", "/extras/src/index.html", "/build.py", "/about.html", "/index.html"]


class Rules(unittest.TestCase):
    def test_good_rules_leave_nothing_open(self):
        self.assertEqual(left_open(FILES, blocks(GOOD)), [])

    def test_blocking_only_the_html_address_leaves_the_short_one_open(self):
        self.assertEqual(left_open(FILES, blocks(GOOD.replace(rule("/template"), ""))), ["/template"])

    def test_a_404_rule_without_force_does_not_count(self):
        # the file exists, so without force Netlify serves it and never reaches the rule
        toml = GOOD.replace(rule("/template"), rule("/template", force=False))
        self.assertEqual(left_open(FILES, blocks(toml)), ["/template"])

    def test_a_folder_rule_covers_the_short_addresses_inside_it(self):
        froms = blocks(GOOD)
        for path in ("/extras/src/hub", "/extras/src/", "/extras/src"):
            self.assertTrue(blocked(path, froms), path)

    def test_a_blocked_index_page_needs_its_folder_address_blocked(self):
        toml = rule("/drafts/index.html")
        self.assertEqual(left_open(["/drafts/index.html"], blocks(toml)), ["/drafts/"])
        self.assertEqual(left_open(["/drafts/index.html"], blocks(toml + rule("/drafts/"))), [])

    def test_a_trailing_slash_makes_no_difference(self):
        self.assertTrue(blocked("/template/", blocks(GOOD)))

    def test_public_pages_and_non_html_files_are_not_flagged(self):
        self.assertEqual(left_open(["/about.html", "/index.html", "/build.py", "/data.js"], blocks(GOOD)), [])

    def test_other_redirects_are_not_blocks(self):
        toml = GOOD + '[[redirects]]\n  from = "/old"\n  to = "/new/"\n  status = 301\n'
        self.assertEqual(len(redirects(toml)), 5)
        self.assertNotIn("/old", blocks(toml))


class ThisRepo(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(ROOT, "netlify.toml"), encoding="utf-8") as f:
            self.toml = f.read()

    def test_every_redirect_rule_is_read(self):
        rules = redirects(self.toml)
        self.assertEqual(len(rules), len(re.findall(r"^\s*\[\[redirects\]\]", self.toml, re.M)))
        for r in rules:
            self.assertTrue(r.get("from") and r.get("to"), r)
        self.assertIn("/template.html", blocks(self.toml))

    def test_blocked_html_files_are_blocked_at_their_short_address_too(self):
        froms = blocks(self.toml)
        files = []
        for d, dirs, names in os.walk(ROOT):
            dirs[:] = [x for x in dirs if x not in SKIP]
            files += ["/" + os.path.relpath(os.path.join(d, n), ROOT).replace(os.sep, "/") for n in names]
        # the rules themselves count too, so a rule for a template that isn't in this checkout is still held to it
        opened = left_open(files + [f for f in froms if f.startswith("/") and "*" not in f], froms)
        self.assertEqual(opened, [], "netlify.toml blocks these files at their .html address, but Netlify also serves "
                         "them at the short address, which is still open. Add a [[redirects]] 404 rule (force = true) "
                         "for each: " + ", ".join(opened))


if __name__ == "__main__":
    unittest.main()
