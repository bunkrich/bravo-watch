"""The shared design files under src/ui/ (Phase 1, scope item 5): the approved tokens, a base stylesheet and a small script.

What these tests hold:
- every colour written in DESIGN.md's token table is the value in src/ui/tokens.css, in light and in dark
- the tokens are the approved Phase D mockups' tokens, unchanged (while the mockups still exist)
- no page uses the files yet, and nobody can open them on the site
- the stylesheets and the script are well formed
"""
import glob
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.checks import netlify_rules as nr, output  # noqa: E402

UI = os.path.join(ROOT, "src", "ui")
HEXC = re.compile(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def table_rows():
    """DESIGN.md section 2 as [(token names, light cell, dark cell)]."""
    text = read(os.path.join(ROOT, "DESIGN.md"))
    part = text[text.index("## 2. Tokens"):text.index("**Show colours.**")]
    rows = []
    for line in part.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 4 and cells[0].startswith("`--"):
            names = []
            for n in re.findall(r"`--([\w/-]+)`", cells[0]):
                if n == "mesh1/2/3":
                    names += ["mesh1", "mesh2", "mesh3"]
                else:
                    names.append(n)
            rows.append((names, cells[1], cells[2]))
    return rows


def pieces(cell):
    """A table cell split into one piece per token: "`#a`, `#b` → `#c`" gives three."""
    return [p.strip() for p in re.split(r"→|/| on |,", cell.replace("cubic-bezier(.2,.8,.2,1)", "curve"))]


class Tokens(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.light, cls.dark, cls.hol_light, cls.hol_dark = output.tokens(ROOT)

    def test_the_design_rulebook_and_the_tokens_agree(self):
        rows = table_rows()
        self.assertGreaterEqual(len(rows), 24, "DESIGN.md's token table could not be read")
        checked = 0
        for names, light_cell, dark_cell in rows:
            for theme, cell, have in (("light", light_cell, self.light), ("dark", dark_cell, self.dark)):
                if cell.startswith("same"):
                    for n in names:
                        with self.subTest(token=n, theme=theme):
                            self.assertEqual(self.dark[n], self.light[n], f"DESIGN.md says --{n} is the same in dark")
                            checked += 1
                    continue
                parts = pieces(cell)
                if len(parts) != len(names):
                    continue   # a cell written in words ("violet 11% / 22%"): nothing exact to compare
                for n, part in zip(names, parts):
                    want = HEXC.search(part)
                    if want:
                        with self.subTest(token=n, theme=theme):
                            self.assertEqual(have[n].lower(), want.group(0).lower(), f"DESIGN.md gives --{n} as {want.group(0)} in {theme}")
                            checked += 1
        self.assertGreaterEqual(checked, 50, "too few values were compared; the table's layout may have changed")

    def test_the_few_tokens_the_table_gives_in_words(self):
        self.assertEqual(self.light["card"], "rgba(255,255,255,.74)")       # "white 74%"
        self.assertEqual(self.dark["card"], "rgba(26,20,54,.56)")
        self.assertEqual(self.light["r"], "22px")
        self.assertEqual(self.light["ease"], "cubic-bezier(.2,.8,.2,1)")
        self.assertEqual(self.light["edge"], "max(16px,4vw)")

    def test_they_are_the_approved_mockups_tokens_unchanged(self):
        mock = os.path.join(ROOT, "v2-design", "ui.css")
        if not os.path.exists(mock):
            self.skipTest("the Phase D mockups are gone (they are deleted at cutover)")
        css = re.sub(r"/\*.*?\*/", "", read(mock), flags=re.S)
        want = css[css.index(":root{"):css.index("*{box-sizing")]
        mine = re.sub(r"/\*.*?\*/", "", read(os.path.join(UI, "tokens.css")), flags=re.S)
        squash = lambda s: re.sub(r"\s+", " ", s).strip()
        self.assertEqual(squash(mine), squash(want))

    def test_no_light_dark_function(self):
        for f in glob.glob(os.path.join(UI, "*.css")):
            self.assertNotIn("light-dark(", re.sub(r"/\*.*?\*/", "", read(f), flags=re.S), f"{os.path.basename(f)}: light-dark() needs Safari 17.5+ (DESIGN.md section 2)")

    def test_every_token_a_stylesheet_uses_is_defined(self):
        known = set(self.light) | {"c1", "c2", "mx", "my", "barH"}   # the last five are set per component or by the script
        for f in glob.glob(os.path.join(UI, "*.css")):
            used = set(re.findall(r"var\(--([\w-]+)", read(f)))
            self.assertFalse(used - known, f"{os.path.basename(f)} uses a token that tokens.css does not define")

    def test_dark_changes_only_tokens_light_has(self):
        css = re.sub(r"/\*.*?\*/", "", read(os.path.join(UI, "tokens.css")), flags=re.S)
        dark_only = re.findall(r":root\{([^}]*)\}", css)[1]
        for name in re.findall(r"--([\w-]+):", dark_only):
            self.assertIn(name, self.light)


class WellFormed(unittest.TestCase):
    def test_braces_balance_in_each_stylesheet(self):
        for f in glob.glob(os.path.join(UI, "*.css")):
            css = re.sub(r"/\*.*?\*/", "", read(f), flags=re.S)
            self.assertEqual(css.count("{"), css.count("}"), os.path.basename(f))
            self.assertGreater(css.count("{"), 3)

    def test_the_script_parses_and_talks_to_nobody(self):
        js = os.path.join(UI, "site.js")
        r = subprocess.run(["node", "--check", js], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        code = read(js)
        for banned in ("fetch(", "XMLHttpRequest", "document.cookie", "localStorage", "import(", "eval("):
            self.assertNotIn(banned, code)

    def test_a_broken_script_would_be_caught(self):
        r = subprocess.run(["node", "--check", "-"], input=read(os.path.join(UI, "site.js")).replace("})();", "}();", 1) + "\n(", capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)

    def test_the_two_reduce_rules_come_last(self):
        css = re.sub(r"/\*.*?\*/", "", read(os.path.join(UI, "base.css")), flags=re.S).strip().splitlines()
        css = [line for line in css if line.strip()]
        self.assertTrue(css[-2].startswith("@media (prefers-reduced-motion:reduce)"))
        self.assertTrue(css[-1].startswith("@media (prefers-reduced-transparency:reduce)"))


class NotUsedYet(unittest.TestCase):
    """Phase 1 changes nothing a visitor sees: no page loads these files, and the site does not serve them."""

    def test_no_public_page_or_script_mentions_them(self):
        cfg = nr.load(ROOT)
        for path in output.public_files(ROOT, cfg):
            if path.endswith((".html", ".js", ".css")) and not path.startswith("v2-design/"):
                text = read(os.path.join(ROOT, path))
                self.assertNotIn("src/ui", text, path)
                self.assertNotIn("/assets/", text, path)

    def test_the_site_does_not_serve_them(self):
        cfg = nr.load(ROOT)
        for name in sorted(os.listdir(UI)):
            self.assertTrue(nr.blocked(cfg, f"/src/ui/{name}"), f"/src/ui/{name} must answer 404")

    def test_nothing_was_built_into_a_public_folder(self):
        self.assertFalse(os.path.exists(os.path.join(ROOT, "assets")), "assets/ is where Phase 2 puts the built CSS and JS; Phase 1 builds none")


if __name__ == "__main__":
    unittest.main()
