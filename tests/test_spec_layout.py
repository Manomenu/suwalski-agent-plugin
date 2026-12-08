"""A spec in the three-part layout (why, pictures, criteria grouped by situation with a bold lead, what is left out)
passes `check` with no warning, and `ids` and `criteria` read the grouped criteria; an older spec still passes."""
import git_env  # noqa: F401  (drops a hook's GIT_DIR before any test runs git)
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

VDOC = Path(__file__).resolve().parent.parent / "plugins" / "suwagent" / "scripts" / "vdoc.py"
SKILL = VDOC.parent.parent / "skills" / "visual-spec" / "SKILL.md"

NEW_LAYOUT = """<header class="doc-head"><span class="doc-kind">Spec</span><h1>Export</h1></header>
<section data-role="goal"><h2>Cel i stałe</h2><p><b>Cel:</b> analityk ma dane w Excelu.</p>
<ul class="leads"><li><b>Excel czyta średniki.</b> Polskie ustawienia.<span class="note">pomiar</span></li></ul></section>
<section data-role="scenarios"><h2>Jak to wygląda</h2>
<div class="flow"><div><h4>Eksport</h4><ul><li>klik w przycisk</li></ul></div></div></section>
<section data-role="acceptance"><h2>Co obiecujemy</h2>
<h3>Gdy eksportujesz</h3>
<ul class="checks">
<li><b>Eksport widzi tylko analityk.</b> Przycisk jest widoczny dla roli analyst.</li>
<li><b>Plik otwiera się w Excelu.</b> CSV ma BOM i średniki.</li>
</ul>
<h3>Gdy plik jest za duży</h3>
<ul class="checks">
<li><b>Duży plik idzie mailem.</b> Ponad 100 000 wierszy: komunikat zamiast pobrania.</li>
</ul></section>
<section data-role="decisions"><h2>Czego nie obiecujemy i dlaczego</h2><p>Bez eksportu do XLSX: CSV wystarcza.</p></section>"""

OLD_LAYOUT = """<header class="doc-head"><span class="doc-kind">Spec</span><h1>Export</h1></header>
<section data-role="tldr"><h2>TL;DR</h2><p>Eksport do CSV.</p></section>
<section data-role="behaviour"><h2>Zachowanie</h2><p>Reguły.</p></section>
<section data-role="acceptance"><h2>Kryteria</h2>
<ul class="checks"><li>Przycisk jest widoczny dla roli analyst.</li></ul></section>
<section data-role="risks"><h2>Ryzyka</h2><p>Brak.</p></section>"""


def vdoc(*args, cwd):
    return subprocess.run([sys.executable, str(VDOC), *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")


class SpecLayout(unittest.TestCase):
    def page(self, body):
        root = Path(tempfile.mkdtemp(prefix="vdoc-spec-"))
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        created = vdoc("new", "spec", "export-csv", "--title", "Export", "--date", "2026-12-03", cwd=root)
        self.assertEqual(0, created.returncode, created.stderr)
        page = root / "docs" / "visual" / "spec" / "2026-12-03-export-csv.html"
        text = page.read_text(encoding="utf-8")
        start, end = text.index("<!-- CONTENT START -->"), text.index("<!-- CONTENT END -->")
        page.write_text(f"{text[:start]}<!-- CONTENT START -->\n{body}\n{text[end:]}", encoding="utf-8")
        return root, page

    def numbered(self, body):
        root, page = self.page(body)
        ids = vdoc("ids", str(page), cwd=root)
        self.assertEqual(0, ids.returncode, ids.stdout + ids.stderr)
        return root, page, vdoc("check", str(page), cwd=root)

    def test_the_three_part_layout_passes_check_without_a_warning(self):
        _, _, checked = self.numbered(NEW_LAYOUT)
        self.assertEqual(0, checked.returncode, checked.stdout + checked.stderr)
        self.assertNotIn("WARN", checked.stdout)

    def test_grouped_criteria_get_their_ids_in_page_order_and_a_picture_item_gets_none(self):
        _, page, _ = self.numbered(NEW_LAYOUT)
        text = page.read_text(encoding="utf-8")
        self.assertEqual(["AC-export-csv-1", "AC-export-csv-2", "AC-export-csv-3"], re.findall(r"AC-export-csv-\d+", text))
        self.assertIn("<li>klik w przycisk</li>", text)
        self.assertIn("<code>AC-export-csv-3</code> <b>Duży plik idzie mailem.</b>", text)

    def test_criteria_lists_every_grouped_criterion(self):
        root, _, _ = self.numbered(NEW_LAYOUT)
        (root / "criteria.json").write_text(json.dumps({"specs": "docs/visual/spec", "kinds": []}), encoding="utf-8")
        listed = vdoc("criteria", "--root", str(root), cwd=root)
        for n in (1, 2, 3):
            self.assertIn(f"AC-export-csv-{n}", listed.stdout + listed.stderr)

    def test_an_older_spec_still_passes_check(self):
        _, _, checked = self.numbered(OLD_LAYOUT)
        self.assertEqual(0, checked.returncode, checked.stdout + checked.stderr)

    def test_the_skill_describes_the_parts_in_order_and_keeps_promises_in_criteria(self):
        skill = SKILL.read_text(encoding="utf-8")
        order = [skill.index(f"`{role}`, titled") for role in ("goal", "approach", "scenarios", "acceptance", "decisions", "questions")]
        self.assertEqual(sorted(order), order)
        for phrase in ("A promise lives only in a criterion", "Group the criteria by\n   situation", "then its bold lead\n   and one sentence as `shared/rules/light-text.md` says",
                       "nothing inside it carries\n   a `data-role`", "An older spec with other sections still passes `check`"):
            self.assertIn(phrase, skill)


if __name__ == "__main__":
    unittest.main()
