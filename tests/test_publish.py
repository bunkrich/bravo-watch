"""Tests for build.py's publish step: a good build must leave alone every name it never copies (SKIP).

build.py builds in a throwaway copy of the working tree, checks it, then publishes: new and changed files are
copied back, and files the build no longer makes are deleted. SKIP names (.git, node_modules, tests ...) never go
into the copy, so the delete step has to leave them alone too, whether they are folders or files.
In a normal clone .git is a folder. In a git worktree (git worktree add) and in a submodule it is a FILE.
Before the fix a good build deleted that file, and the worktree stopped being a git checkout.

Each test runs build.py's real publish code on a tiny pretend site in a temp folder. Two things are stood in for:
the staged build itself (it adds one page, changes one and removes one) and validate.bundle (it finds nothing).
That keeps these tests off the real clock: a real build stops when data.js isn't dated today.
Run: python3 -m unittest discover tests
"""
import os, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

GIT_FILE = "gitdir: /somewhere/else/.git/worktrees/site\n"   # what `git worktree add` writes
SUBMODULE_GIT_FILE = "gitdir: ../../.git/modules/lib\n"       # what a submodule checkout holds
SITE = {                                                      # TEST FIXTURE files, not real pages
    ".git": GIT_FILE,
    "vendor/lib/.git": SUBMODULE_GIT_FILE,
    "index.html": "TEST FIXTURE: yesterday's page\n",
    "gone.html": "TEST FIXTURE: the page of a show that ended\n",
    "keep.txt": "TEST FIXTURE: a file the build never touches\n",
    "node_modules/pkg/index.js": "// TEST FIXTURE: a skipped folder\n",
    "tests/test_x.py": "# TEST FIXTURE: a skipped folder\n",
}
NEW_PAGE = "TEST FIXTURE: a new show's page\n"
TODAYS_PAGE = "TEST FIXTURE: today's page\n"

# Runs build.py the way `python3 build.py` does, with the two stand-ins in place.
# If build.py ever starts its staged build another way, the stand-in no longer matches, the real build runs on the
# pretend site and stops, and every test here fails with that output.
DRIVER = r'''
import os, runpy, subprocess, sys, types
real_run = subprocess.run
def run(cmd, **kw):
    if list(cmd)[1:] != ["build.py"] or (kw.get("env") or {}).get("CT_STAGE") != "1":
        return real_run(cmd, **kw)
    stage = kw["cwd"]                       # the staged build: one new page, one changed, one removed
    with open(os.path.join(stage, "new.html"), "w") as f: f.write(sys.argv[1])
    with open(os.path.join(stage, "index.html"), "w") as f: f.write(sys.argv[2])
    os.remove(os.path.join(stage, "gone.html"))
    return subprocess.CompletedProcess(cmd, 0)
subprocess.run = run
validate = types.ModuleType("validate")
validate.bundle = lambda stage, root: []
sys.modules["validate"] = validate
runpy.run_path("build.py", run_name="__main__")
'''


class Publish(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ct-publish-")
        self.site = os.path.join(self.tmp, "site")
        for name, text in SITE.items():
            full = os.path.join(self.site, name)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as f:
                f.write(text)
        shutil.copy(os.path.join(ROOT, "build.py"), self.site)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def build(self):
        """One good build of the pretend site. It must run to the end and publish."""
        env = {k: v for k, v in os.environ.items() if k not in ("CT_STAGE", "CT_ROOT")}
        r = subprocess.run([sys.executable, "-c", DRIVER, NEW_PAGE, TODAYS_PAGE], cwd=self.site, capture_output=True, text=True, env=env)
        out = r.stdout + r.stderr
        self.assertEqual(r.returncode, 0, out)
        self.assertIn("published the checked build", out)

    def read(self, name):
        """The file's text, or None when it is not there."""
        try:
            with open(os.path.join(self.site, name), encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            return None

    def test_a_worktrees_git_file_survives_a_good_build(self):
        self.build()
        self.assertEqual(self.read(".git"), GIT_FILE, "the build deleted or changed the worktree's .git file")

    def test_a_submodules_git_file_survives_too(self):
        self.build()
        self.assertEqual(self.read("vendor/lib/.git"), SUBMODULE_GIT_FILE, "the build deleted or changed a .git file in a subfolder")

    def test_control_the_publish_still_copies_and_deletes(self):
        """The control: 'the .git file is still there' only means something if the build still removes old pages."""
        self.build()
        self.assertEqual(self.read("new.html"), NEW_PAGE, "a new page was not copied back")
        self.assertEqual(self.read("index.html"), TODAYS_PAGE, "a changed page was not copied back")
        self.assertIsNone(self.read("gone.html"), "a page the build no longer makes was left behind")
        for name in ("keep.txt", "node_modules/pkg/index.js", "tests/test_x.py"):
            self.assertEqual(self.read(name), SITE[name], name + " should be untouched")


if __name__ == "__main__":
    unittest.main()
