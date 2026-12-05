"""The guardrails and review page kinds, the visual-guardrails skill, and the TL;DR, tabs, collapsible detail,
elements-and-roles and walkthrough blocks are gone: no skill, context file, agent, shared page file, template or
manifest names them, and `vdoc.py new` refuses the deleted kinds."""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PLUGIN = REPO / "plugins" / "suwagent"
VDOC = PLUGIN / "scripts" / "vdoc.py"
# What an author or agent reads to write a page or to know which pages exist.
SCANNED = [*PLUGIN.glob("skills/*/SKILL.md"), *PLUGIN.glob("hooks/context/*.md"), *PLUGIN.glob("agents/*.md"),
           *PLUGIN.glob("shared/**/*.md"), *PLUGIN.glob("shared/**/*.html"), PLUGIN / "hooks" / "hooks.json",
           PLUGIN / ".claude-plugin" / "plugin.json", REPO / ".claude-plugin" / "marketplace.json"]
DELETED = {
    "the visual-guardrails skill": r"visual-guardrails",
    "the guardrails page kind": r"guardrails? page|guardrail coverage|docs/visual/guardrails|\|guardrails\||\bguardrails, review\b",
    "the TL;DR block": r"TL;DR|\btldr\b",
    "the tabs block": r'class="tabs"|data-tab=|\.tabs\b|tab-bar|^## Tabs',
    "the collapsible detail block": r"Collapsible detail|main details",
    "the review page kind": r"review page|docs/visual/review|\|review\||new review",
    "the old name of the before/after block": r"media-pair\.md",
    "the file map block": r'class="files"|ul\.files|File map',
    "the screenshot with numbered marks": r"shot-legend|shot-img|shot-pair|numbered marks",
    "the steps of the old plan": r"class=\"done-when\"|class=\"touches\"|donewhen",
    "the elements-and-roles block": r"(?i)elements and their roles",
    "the walkthrough block": r"(?i)walkthrough",
}


class DeletedStayDeleted(unittest.TestCase):
    def test_the_guardrails_skill_folder_is_gone(self):
        self.assertFalse((PLUGIN / "skills" / "visual-guardrails").exists())

    def test_nothing_an_author_reads_names_a_deleted_skill_or_block(self):
        for path in SCANNED:
            text = path.read_text(encoding="utf-8")
            for what, pattern in DELETED.items():
                with self.subTest(file=path.relative_to(REPO).as_posix(), deleted=what):
                    found = re.search(pattern, text, re.M)
                    self.assertIsNone(found, f"{path.relative_to(REPO)} still names {what}: {found and found[0]!r}")

    def test_no_page_file_of_the_plugin_writes_a_collapsed_part(self):
        for path in [*PLUGIN.glob("shared/**/*.md"), *PLUGIN.glob("shared/**/*.html")]:
            with self.subTest(file=path.name):
                self.assertNotIn("<details", path.read_text(encoding="utf-8"))

    def test_vdoc_refuses_the_deleted_kinds(self):
        root = Path(tempfile.mkdtemp(prefix="vdoc-deleted-"))
        for kind in ("guardrails", "review"):
            with self.subTest(kind=kind):
                made = subprocess.run([sys.executable, str(VDOC), "new", kind, "demo", "--title", "Demo"], cwd=root,
                                      capture_output=True, text=True, encoding="utf-8")
                self.assertNotEqual(0, made.returncode)
                self.assertFalse((root / "docs" / "visual" / kind).exists())


if __name__ == "__main__":
    unittest.main()
