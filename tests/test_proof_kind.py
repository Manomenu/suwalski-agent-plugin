"""vdoc.py knows the proof kind: `new proof` creates the page in docs/visual/proof/, `check` needs verdict, remaining, result, action, situation and task in that order, and lists its media. No page kind has a table of contents."""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

VDOC = Path(__file__).resolve().parent.parent / "plugins" / "suwagent" / "scripts" / "vdoc.py"
TEMPLATE = VDOC.parent.parent / "shared" / "template.html"


def vdoc(*args, cwd):
    return subprocess.run([sys.executable, str(VDOC), *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")


VERDICT = '<section data-role="verdict"><h2>V</h2><p class="lead">x</p><ul class="marks"><li class="mark holds">gate 1/1</li></ul></section>\n'
REMAINING = '<section data-role="remaining"><h2>R</h2><p>Nic.</p></section>\n'
ACTION = '<section data-role="action"><h2>A</h2><p>x</p></section>\n'
BACKGROUND = ('<section data-role="situation"><details><summary>S</summary><p>x</p></details></section>\n'
              '<section data-role="task"><details><summary>T</summary><p>x</p></details></section>')


def result(inner="<p>Before and after.</p>"):
    return f'<section data-role="result"><h2>Result</h2>{inner}</section>\n'


class ProofKind(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="vdoc-proof-"))
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        created = vdoc("new", "proof", "export-csv", "--title", "Export CSV proof", "--date", "2026-10-25", cwd=self.root)
        self.assertEqual(0, created.returncode, created.stderr)
        self.page = self.root / "docs" / "visual" / "proof" / "2026-10-25-export-csv.html"

    def fill(self, body):
        text = self.page.read_text(encoding="utf-8")
        self.page.write_text(text.replace("<!-- CONTENT START -->\n\n<!-- CONTENT END -->",
                                          f"<!-- CONTENT START -->\n{body}\n<!-- CONTENT END -->"), encoding="utf-8")

    def test_new_proof_page_lands_in_its_folder(self):
        self.assertIn('data-kind="proof"', self.page.read_text(encoding="utf-8"))

    def test_check_accepts_a_calm_page(self):
        self.fill(VERDICT + REMAINING + result() + ACTION + BACKGROUND)
        checked = vdoc("check", str(self.page), cwd=self.root)
        self.assertEqual(0, checked.returncode, checked.stdout + checked.stderr)
        self.assertNotIn("WARN", checked.stdout)

    def test_check_fails_without_the_required_sections(self):
        self.fill('<section data-role="scenario"><h2>Scenario</h2><p>x</p></section>')
        checked = vdoc("check", str(self.page), cwd=self.root)
        self.assertNotEqual(0, checked.returncode)
        for role in ("verdict", "remaining", "result", "action", "situation", "task"):
            self.assertIn(f'data-role="{role}"', checked.stdout)

    def test_check_fails_when_result_comes_before_the_verdict(self):
        self.fill(result() + VERDICT + REMAINING + ACTION + BACKGROUND)
        checked = vdoc("check", str(self.page), cwd=self.root)
        self.assertNotEqual(0, checked.returncode)
        self.assertIn("verdict", checked.stdout)

    def test_check_fails_when_remaining_is_not_second(self):
        self.fill(VERDICT + result() + REMAINING + ACTION + BACKGROUND)
        self.assertNotEqual(0, vdoc("check", str(self.page), cwd=self.root).returncode)

    def test_check_fails_when_action_comes_before_the_result(self):
        self.fill(VERDICT + REMAINING + ACTION + result() + BACKGROUND)
        checked = vdoc("check", str(self.page), cwd=self.root)
        self.assertNotEqual(0, checked.returncode)
        self.assertIn('"result"', checked.stdout)

    def test_check_fails_when_the_background_comes_before_the_action(self):
        self.fill(VERDICT + REMAINING + result() + BACKGROUND + "\n" + ACTION)
        self.assertNotEqual(0, vdoc("check", str(self.page), cwd=self.root).returncode)

    def test_check_warns_when_situation_or_task_is_not_in_details(self):
        self.fill(VERDICT + REMAINING + result() + ACTION +
                  '<section data-role="situation"><h2>S</h2><p>x</p></section>\n'
                  '<section data-role="task"><details><summary>T</summary><p>x</p></details></section>')
        checked = vdoc("check", str(self.page), cwd=self.root)
        self.assertEqual(0, checked.returncode, checked.stdout)
        self.assertIn('WARN  <section data-role="situation"> should sit inside a <details>', checked.stdout)
        self.assertNotIn('WARN  <section data-role="task">', checked.stdout)

    def test_an_older_page_refreshed_and_reordered_passes_check(self):
        old = ('<section data-role="situation"><h2>S</h2><p>x</p></section>\n<section data-role="task"><h2>T</h2><p>x</p></section>\n'
               '<section data-role="action"><h2>A</h2><p>x</p></section>\n' + result() + REMAINING)
        self.fill(old)
        self.assertEqual(0, vdoc("refresh", str(self.page), cwd=self.root).returncode)
        self.assertNotEqual(0, vdoc("check", str(self.page), cwd=self.root).returncode)
        text = self.page.read_text(encoding="utf-8")
        body = re.search(r"<!-- CONTENT START -->(.*?)<!-- CONTENT END -->", text, re.S)
        self.page.write_text(text.replace(body[1], "\n" + VERDICT + REMAINING + result() + ACTION + BACKGROUND + "\n"), encoding="utf-8")
        checked = vdoc("check", str(self.page), cwd=self.root)
        self.assertEqual(0, checked.returncode, checked.stdout)

    def test_check_lists_media_under_img_and_media(self):
        (self.page.parent / "media").mkdir()
        (self.page.parent / "media" / "after.mp4").write_bytes(b"x")
        self.fill(VERDICT + REMAINING + result('<div class="media-pair"><figure class="media after">'
                  '<video controls preload="metadata" src="media/after.mp4"></video><figcaption>Po</figcaption>'
                  '</figure></div>') + ACTION + BACKGROUND)
        checked = vdoc("check", str(self.page), cwd=self.root)
        self.assertEqual(0, checked.returncode, checked.stdout)
        self.assertIn("media/after.mp4", checked.stdout)

    def test_check_rejects_a_missing_or_misplaced_video(self):
        self.fill(VERDICT + REMAINING + result('<video src="media/none.mp4"></video>') + ACTION +
                  '<section data-role="situation"><details><summary>S</summary><video src="clip.mp4"></video></details></section>\n'
                  '<section data-role="task"><details><summary>T</summary><p>x</p></details></section>')
        checked = vdoc("check", str(self.page), cwd=self.root)
        self.assertNotEqual(0, checked.returncode)
        self.assertIn("clip.mp4", checked.stdout)
        self.assertIn("media/none.mp4", checked.stdout)

    def test_links_name_a_proof_sibling(self):
        sibling = self.root / "docs" / "visual" / "recap"
        created = vdoc("new", "recap", "export-csv", "--title", "Export", "--date", "2026-10-25", cwd=self.root)
        self.assertEqual(0, created.returncode, created.stderr)
        linked = vdoc("links", str(sibling / "2026-10-25-export-csv.html"), cwd=self.root)
        self.assertIn("nav proof", linked.stdout)
        self.assertIn("PR proof", linked.stdout)

    def test_template_has_the_media_pair_block_and_its_labels(self):
        text = TEMPLATE.read_text(encoding="utf-8")
        for needle in (".media-pair", ".media-toggle", 'before: "Przed"', 'after: "Po"', 'before: "Before"', 'after: "After"'):
            self.assertIn(needle, text)

    def test_proof_page_is_calm_in_its_own_kind_only(self):
        css = TEMPLATE.read_text(encoding="utf-8")
        for needle in ('[data-kind="proof"] .layout { max-width: 808px; }',
                       '[data-kind="proof"] main > section { background: none; border: 0; border-radius: 0; box-shadow: none;',
                       '[data-kind="proof"] .doc-head { background: none; border: 0;'):
            self.assertIn(needle, css)
        rules = [line for line in css.splitlines() if "proof" in line and "{" in line]
        self.assertTrue(all(line.lstrip().startswith(('[data-kind="proof"]', "/*")) for line in rules), rules)
        self.assertNotRegex("\n".join(l for l in css.splitlines() if l.startswith('[data-kind="proof"]')), r"#[0-9a-fA-F]{3,8}\b|rgb\(")
        self.assertIn('proof = root.dataset.kind === "proof"', css)
        self.assertIn("board || proof) return", css)

    def test_a_new_proof_page_has_no_table_of_contents(self):
        text = self.page.read_text(encoding="utf-8")
        self.assertNotIn('class="toc"', text)
        self.assertNotIn(".toc", text)


class NoTableOfContents(unittest.TestCase):
    """The side table of contents is gone from the template and from every kind made from it."""

    def test_no_kind_renders_a_table_of_contents(self):
        root = Path(tempfile.mkdtemp(prefix="vdoc-toc-"))
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        for kind in ("spec", "plan", "recap", "guardrails", "review", "proof", "board"):
            with self.subTest(kind=kind):
                self.assertEqual(0, vdoc("new", kind, "demo", "--title", "Demo", "--date", "2026-10-25", cwd=root).returncode)
                made = next((root / "docs" / "visual" / kind).glob("*.html")).read_text(encoding="utf-8")
                self.assertIn(f'data-kind="{kind}"', made)
                for needle in ('class="toc"', ".toc", "table of contents", "S.contents", "Spis treści"):
                    self.assertNotIn(needle, made)
                self.assertIn(".layout { max-width: 970px;", made)

    def test_refresh_removes_the_table_of_contents_from_an_older_page(self):
        root = Path(tempfile.mkdtemp(prefix="vdoc-toc-"))
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        vdoc("new", "spec", "demo", "--title", "Demo", "--date", "2026-10-25", cwd=root)
        page = next((root / "docs" / "visual" / "spec").glob("*.html"))
        text = page.read_text(encoding="utf-8").replace('<main>', '<nav class="toc" aria-label="Contents"></nav>\n<main>', 1)
        page.write_text(text + "", encoding="utf-8")
        self.assertIn('class="toc"', page.read_text(encoding="utf-8"))
        self.assertEqual(0, vdoc("refresh", str(page), cwd=root).returncode)
        self.assertNotIn('class="toc"', page.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
