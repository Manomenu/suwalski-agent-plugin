"""The recap is the hand-off of work that is not one pull request: `new recap` lays out its skeleton (done, decided,
remaining, in that order, with an optional links part between done and decided), `check` holds that order, the
skeleton's comments point only at block files that exist, and an older recap still passes."""
import git_env  # noqa: F401  (drops a hook's GIT_DIR before any test runs git)
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

VDOC = Path(__file__).resolve().parent.parent / "plugins" / "suwagent" / "scripts" / "vdoc.py"
SHARED = VDOC.parent.parent / "shared"
SKELETON = SHARED / "kinds" / "recap.html"
BLOCKS = SHARED / "blocks"
SKILL = VDOC.parent.parent / "skills" / "visual-recap" / "SKILL.md"
ROLE_RE = re.compile(r'<section\b[^>]*data-role="([\w-]+)"')


def vdoc(*args, cwd):
    return subprocess.run([sys.executable, str(VDOC), *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")


def sec(role, inner="<p>Nic.</p>"):
    return f'<section data-role="{role}"><h2>H</h2>{inner}</section>\n'


HEADER = '<header class="doc-head"><span class="doc-kind">Recap</span><h1>T</h1><ul class="marks"><li class="mark holds">2 z 2 scalone</li></ul></header>\n'
DONE, LINKS, DECIDED, REMAINING = sec("done", "<ul class=\"leads\"><li><b>A.</b> B.</li></ul>"), sec("links"), sec("decided"), sec("remaining")


class RecapKind(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="vdoc-recap-"))
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        created = vdoc("new", "recap", "night-run", "--title", "Nocny przebieg", "--date", "2026-12-04", cwd=self.root)
        self.assertEqual(0, created.returncode, created.stderr)
        self.page = self.root / "docs" / "visual" / "recap" / "2026-12-04-night-run.html"

    def check(self, body):
        text = self.page.read_text(encoding="utf-8")
        self.page.write_text(re.sub(r"<!-- CONTENT START -->.*?<!-- CONTENT END -->",
                                    lambda m: f"<!-- CONTENT START -->\n{body}\n<!-- CONTENT END -->", text, flags=re.S), encoding="utf-8")
        return vdoc("check", str(self.page), cwd=self.root)

    def test_new_recap_lays_out_the_three_parts_in_order(self):
        text = self.page.read_text(encoding="utf-8")
        content = re.search(r"<!-- CONTENT START -->(.*?)<!-- CONTENT END -->", text, re.S)[1]
        self.assertEqual(["done", "decided", "remaining"], ROLE_RE.findall(content))
        self.assertIn('<span class="doc-kind">Recap</span>', content)
        self.assertIn('<ul class="marks">', content)
        self.assertIn("2026-12-04", content)
        done = re.search(r'data-role="done".*?</section>', content, re.S)[0]
        self.assertIn('<div class="media-pair">', done, "every done item has its before/after slot laid out")
        self.assertIn("blocks/before-after.md", done)

    def test_check_accepts_the_new_skeleton(self):
        checked = vdoc("check", str(self.page), cwd=self.root)
        self.assertEqual(0, checked.returncode, checked.stdout + checked.stderr)
        self.assertNotIn("WARN", checked.stdout)

    def test_check_accepts_links_between_done_and_decided(self):
        checked = self.check(HEADER + DONE + LINKS + DECIDED + REMAINING)
        self.assertEqual(0, checked.returncode, checked.stdout)
        self.assertNotIn("WARN", checked.stdout)

    def test_check_rejects_a_wrong_order(self):
        checked = self.check(HEADER + DECIDED + DONE + REMAINING)
        self.assertNotEqual(0, checked.returncode)
        self.assertIn("ERROR a recap page's sections come in this order: done, links (optional), decided, remaining"
                      " (found: decided, done, remaining)", checked.stdout)
        self.assertNotEqual(0, self.check(HEADER + DONE + DECIDED + LINKS + REMAINING).returncode)

    def test_check_rejects_a_missing_part(self):
        checked = self.check(HEADER + DONE + REMAINING)
        self.assertNotEqual(0, checked.returncode)
        self.assertIn('a recap page needs <section data-role="decided">', checked.stdout)

    def test_an_older_recap_and_a_deviations_only_recap_still_pass(self):
        old = sec("tldr") + sec("how") + sec("acceptance") + sec("review")
        deviations = sec("tldr") + sec("deviations") + sec("questions")
        for body in (old, deviations):
            with self.subTest(body=body[:40]):
                checked = self.check(body)
                self.assertEqual(0, checked.returncode, checked.stdout + checked.stderr)

    def test_a_board_gets_no_skeleton(self):
        vdoc("new", "board", "readme", "--title", "README", cwd=self.root)
        board = (self.root / "docs" / "visual" / "board" / "readme.html").read_text(encoding="utf-8")
        self.assertIn("<!-- CONTENT START -->\n\n<!-- CONTENT END -->", board)


class RecapSkeletonAndBlocks(unittest.TestCase):
    def test_the_skeleton_comments_name_only_block_files_that_exist(self):
        comments = " ".join(re.findall(r"<!--(.*?)-->", SKELETON.read_text(encoding="utf-8"), re.S))
        named = set(re.findall(r"blocks/([\w-]+\.md)", comments))
        self.assertGreaterEqual(len(named), 5, named)
        for name in named:
            self.assertTrue((BLOCKS / name).is_file(), f"the skeleton names blocks/{name}, which does not exist")
        self.assertIn("any other block of shared/blocks/", comments)

    def test_each_block_file_is_small_and_has_a_snippet(self):
        files = sorted(BLOCKS.glob("*.md"))
        self.assertTrue(files)
        for path in files:
            with self.subTest(block=path.name):
                text = path.read_text(encoding="utf-8")
                self.assertLessEqual(len(text.splitlines()), 32, path.name)
                self.assertIn("```html", text)

    def test_before_after_is_described_in_one_place(self):
        holders = [p.name for p in SHARED.rglob("*.md") if '<div class="media-pair">\n  <figure class="media before">\n    <video' in p.read_text(encoding="utf-8")]
        self.assertEqual(["before-after.md"], holders)

    def test_the_skill_points_to_the_rules_and_the_skeleton_and_names_the_parts_in_order(self):
        skill = SKILL.read_text(encoding="utf-8")
        for name in ("light-text.md", "linear-page.md", "show-it.md", "details-on-request.md"):
            self.assertIn("${CLAUDE_PLUGIN_ROOT}/shared/rules/" + name, skill)
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/shared/kinds/recap.html", skill)
        order = [skill.index(f"`{role}`") for role in ("done", "links", "decided", "remaining")]
        self.assertEqual(sorted(order), order)
        for stale in ("`tldr`: what now exists", "`how`", "`acceptance`", "Where to look carefully", "classDiagram"):
            self.assertNotIn(stale, skill)


if __name__ == "__main__":
    unittest.main()
