"""Mermaid diagrams are drawn into the page when it is written (`vdoc.py diagrams`), so the reader's page loads no
diagram library; `check` fails while a diagram is not drawn. The tests that draw need a headless Chrome or Firefox
and network access to the pinned Mermaid; without a browser they are skipped, and say so."""
import git_env  # noqa: F401  (drops a hook's GIT_DIR before any test runs git)
import importlib.util
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

VDOC = Path(__file__).resolve().parent.parent / "plugins" / "suwagent" / "scripts" / "vdoc.py"
TEMPLATE = VDOC.parent.parent / "shared" / "template.html"
spec = importlib.util.spec_from_file_location("vdoc", VDOC)
vdoc_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vdoc_module)


def browser():
    try:
        return vdoc_module.find_browser(None)
    except SystemExit:
        return None


def vdoc(*args, cwd):
    return subprocess.run([sys.executable, str(VDOC), *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")


STATES = """<script type="text/x-mermaid" data-caption="Stany zadania">
stateDiagram-v2
  [*] --> Czeka
  Czeka --> Trwa: worker bierze zadanie
  Trwa --> [*]
</script>"""
PRE = """<pre class="mermaid">
sequenceDiagram
  Analityk->>Aplikacja: Eksportuj CSV
  Aplikacja--&gt;>Analityk: plik
</pre>"""
BROKEN = """<script type="text/x-mermaid">
flowchart LR
  A -->
  this is not mermaid ((
</script>"""


class Diagrams(unittest.TestCase):
    def page(self, diagrams):
        root = Path(tempfile.mkdtemp(prefix="vdoc-dg-"))
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        vdoc("new", "board", "dg", "--title", "Diagramy", cwd=root)
        page = root / "docs" / "visual" / "board" / "dg.html"
        body = f'<section id="one"><h2>Diagram</h2>\n{diagrams}\n</section>'
        text = page.read_text(encoding="utf-8").replace("<!-- CONTENT START -->\n\n", f"<!-- CONTENT START -->\n{body}\n")
        page.write_text(text, encoding="utf-8")
        return root, page

    def test_the_template_loads_no_diagram_library(self):
        template = TEMPLATE.read_text(encoding="utf-8")
        self.assertNotIn("mermaid@", template)
        self.assertNotIn("renderDiagrams", template)

    def test_the_template_shows_a_drawn_diagram_whole_and_lets_the_reader_zoom_and_drag_it(self):
        template = TEMPLATE.read_text(encoding="utf-8")
        for needle in ('figure.diagram[data-mermaid]', '.diagram .dg svg { display: block; max-width: 100%; height: auto;',
                       'setAttribute("viewBox"', '"wheel"', "{ passive: false }", "e.ctrlKey && !e.metaKey", '"dblclick"',
                       '"pointerdown"', "setPointerCapture", "Escape: rest", '"0": rest', "ArrowLeft", "fig.tabIndex = 0",
                       ".diagram.open .dg { height: var(--dg-h);", ".diagram.open .dg svg { width: 100%; height: 100%;",
                       "Math.max(360, innerHeight * .6", "${x} ${y} ${vw} ${vh}", ".diagram.big { position: fixed; inset: 0;",
                       "dgBig:", 'class: "dg-bar"', "fig.prepend(bar)",
                       'class: "dg-zoom"', 'class: "dg-hint"', ".diagram:hover .dg-hint, .diagram:focus-within .dg-hint",
                       "dgHint:", "DG_MAX = 4"):
            self.assertIn(needle, template)
        self.assertNotIn("overflow-x: auto; }\n.diagram .dg svg", template, "a drawn diagram no longer scrolls sideways")
        self.assertNotIn("x + w / 2 / k, cy", template, "the viewBox takes the viewport's proportions, not the diagram's")
        self.assertNotIn("transition", template[template.index("/* drawn into the page"):template.index("/* before/after media:")])

    def test_edge_labels_sit_on_an_opaque_page_coloured_background(self):
        template = TEMPLATE.read_text(encoding="utf-8")
        self.assertIn(".diagram .dg svg .edgeLabel rect, .diagram .dg svg .labelBkg { fill: var(--paper) !important;", template)
        self.assertIn("opacity: 1 !important", template)

    def test_a_drawn_figure_carries_what_the_zoom_script_reads(self):
        figure = vdoc_module.drawn_figure("stateDiagram-v2\n  [*] --> A", "",
                                          {"light": '<svg width="10" height="5" viewBox="0 0 10 5"></svg>',
                                           "dark": '<svg width="10" height="5" viewBox="0 0 10 5"></svg>'})
        self.assertRegex(figure, r'^<figure class="diagram" data-mermaid="[0-9a-f]+">')
        self.assertIn('<div class="dg dg-light"><svg width="10" height="5" viewBox="0 0 10 5">', figure)

    def test_the_rule_says_a_diagram_is_shown_whole_and_zoomed(self):
        rule = (TEMPLATE.parent / "rules" / "show-it.md").read_text(encoding="utf-8")
        self.assertIn("a drawn diagram is shown whole and the reader zooms and drags it", rule)
        block = (TEMPLATE.parent / "blocks" / "diagram.md").read_text(encoding="utf-8")
        self.assertIn("shown whole, fitted to the column", block)
        self.assertNotIn("scrolls sideways", block)

    def test_check_fails_on_a_diagram_not_drawn_and_names_the_command(self):
        root, page = self.page(STATES)
        checked = vdoc("check", str(page), cwd=root)
        self.assertEqual(1, checked.returncode)
        self.assertIn("is not drawn yet: run `vdoc.py diagrams", checked.stdout)

    @unittest.skipUnless(browser(), "no headless Chrome or Firefox installed: drawing diagrams is not tested")
    def test_drawn_diagrams_are_svg_in_the_page_and_drawing_again_changes_nothing(self):
        root, page = self.page(STATES + "\n" + PRE)
        drawn = vdoc("diagrams", str(page), cwd=root)
        self.assertEqual(0, drawn.returncode, drawn.stdout + drawn.stderr)
        text = page.read_text(encoding="utf-8")
        body = re.search(r"<!-- CONTENT START -->(.*?)<!-- CONTENT END -->", text, re.S)[1]
        self.assertEqual(2, body.count('<div class="dg dg-light"><svg'))
        self.assertEqual(2, body.count('<div class="dg dg-dark"><svg'))
        self.assertNotIn("cdn.jsdelivr", text)
        self.assertNotIn('<pre class="mermaid"', body, "a <pre> source is kept as a script inside its figure")
        self.assertIn("Aplikacja-->>Analityk: plik", body)
        self.assertIn("<figcaption>Stany zadania</figcaption>", body)
        self.assertEqual(0, vdoc("check", str(page), cwd=root).returncode)
        again = vdoc("diagrams", str(page), cwd=root)
        self.assertEqual(0, again.returncode)
        self.assertEqual(text, page.read_text(encoding="utf-8"))
        for svg in re.findall(r"<svg\b[^>]*>", body):
            self.assertRegex(svg, r'width="\d+"[\s\S]*height="\d+"[\s\S]*viewBox="', "the zoom reads the size and the viewBox")

    @unittest.skipUnless(browser(), "no headless Chrome or Firefox installed: drawing diagrams is not tested")
    def test_a_broken_diagram_stops_with_mermaids_message_and_writes_nothing(self):
        root, page = self.page(STATES + "\n" + BROKEN)
        before = page.read_text(encoding="utf-8")
        drawn = vdoc("diagrams", str(page), cwd=root)
        self.assertEqual(1, drawn.returncode)
        self.assertRegex(drawn.stdout, r'ERROR Mermaid diagram "flowchart LR": .*(?:Parse error|Expecting|error)')
        self.assertEqual(before, page.read_text(encoding="utf-8"))

    def test_a_drawn_diagram_whose_source_changed_fails_check(self):
        root, page = self.page("")
        code = "stateDiagram-v2\n  [*] --> Czeka"
        figure = vdoc_module.drawn_figure(code, "", {"light": "<svg></svg>", "dark": "<svg></svg>"})
        text = page.read_text(encoding="utf-8").replace("<h2>Diagram</h2>", "<h2>Diagram</h2>\n" + figure.replace("Czeka", "Trwa"))
        page.write_text(text, encoding="utf-8")
        checked = vdoc("check", str(page), cwd=root)
        self.assertIn("changed after it was drawn", checked.stdout)


if __name__ == "__main__":
    unittest.main()
