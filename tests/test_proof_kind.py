"""vdoc.py knows the proof kind: `new proof` creates the page in docs/visual/proof/, `check` needs situation, task, action and result, and lists its media."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

VDOC = Path(__file__).resolve().parent.parent / "plugins" / "suwagent" / "scripts" / "vdoc.py"
TEMPLATE = VDOC.parent.parent / "shared" / "template.html"


def vdoc(*args, cwd):
    return subprocess.run([sys.executable, str(VDOC), *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")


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

    def test_check_accepts_a_star_page(self):
        self.fill('<section data-role="situation"><h2>S</h2><p>x</p></section>\n'
                  '<section data-role="task"><h2>T</h2><p>x</p></section>\n'
                  '<section data-role="action"><h2>A</h2><p>x</p></section>\n'
                  '<section data-role="remaining"><h2>R</h2><p>Nic.</p></section>\n'
                  '<section data-role="result"><h2>Result</h2><p>Before and after.</p></section>')
        checked = vdoc("check", str(self.page), cwd=self.root)
        self.assertEqual(0, checked.returncode, checked.stdout + checked.stderr)
        self.assertNotIn("WARN", checked.stdout)

    def test_check_fails_without_the_star_sections(self):
        self.fill('<section data-role="scenario"><h2>Scenario</h2><p>x</p></section>')
        checked = vdoc("check", str(self.page), cwd=self.root)
        self.assertNotEqual(0, checked.returncode)
        for role in ("situation", "task", "action", "result"):
            self.assertIn(f'data-role="{role}"', checked.stdout)

    def test_check_lists_media_under_img_and_media(self):
        (self.page.parent / "media").mkdir()
        (self.page.parent / "media" / "after.mp4").write_bytes(b"x")
        self.fill('<section data-role="situation"><h2>S</h2><p>x</p></section>\n'
                  '<section data-role="task"><h2>T</h2><p>x</p></section>\n'
                  '<section data-role="action"><h2>A</h2><p>x</p></section>\n'
                  '<section data-role="remaining"><h2>R</h2><p>Nic.</p></section>\n'
                  '<section data-role="result"><h2>Result</h2><div class="media-pair"><figure class="media after">'
                  '<video controls preload="metadata" src="media/after.mp4"></video><figcaption>Po</figcaption>'
                  '</figure></div></section>')
        checked = vdoc("check", str(self.page), cwd=self.root)
        self.assertEqual(0, checked.returncode, checked.stdout)
        self.assertIn("media/after.mp4", checked.stdout)

    def test_check_rejects_a_missing_or_misplaced_video(self):
        self.fill('<section data-role="situation"><h2>S</h2><video src="clip.mp4"></video></section>\n'
                  '<section data-role="task"><h2>T</h2><p>x</p></section>\n'
                  '<section data-role="action"><h2>A</h2><p>x</p></section>\n'
                  '<section data-role="remaining"><h2>R</h2><p>Nic.</p></section>\n'
                  '<section data-role="result"><h2>Result</h2><video src="media/none.mp4"></video></section>')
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


if __name__ == "__main__":
    unittest.main()
