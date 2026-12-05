"""The reading rules of the visual pages live once, in shared/rules/: every page skill points to each rule file, the
shared authoring guide points to them, and both the session and every subagent get a one-line pointer, never the text."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

from test_skills import as_shell_path

PLUGIN = Path(__file__).resolve().parent.parent / "plugins" / "suwagent"
RULES = PLUGIN / "shared" / "rules"
RULE_FILES = ("light-text.md", "linear-page.md", "show-it.md", "details-on-request.md")
PAGE_SKILLS = ("pr-proof", "visual-spec", "visual-plan", "visual-recap", "visual-guardrails", "agent-review")
POINTER = "Before writing any visual page, read the rule files in"


class PageRules(unittest.TestCase):
    def test_each_rule_file_is_small(self):
        for name in RULE_FILES:
            with self.subTest(rule=name):
                lines = (RULES / name).read_text(encoding="utf-8").splitlines()
                self.assertLessEqual(len(lines), 40, f"{name} has {len(lines)} lines: a rule file is a few plain rules")

    def test_every_page_skill_names_every_rule_file(self):
        for skill in PAGE_SKILLS:
            text = (PLUGIN / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
            for name in RULE_FILES:
                with self.subTest(skill=skill, rule=name):
                    self.assertIn("${CLAUDE_PLUGIN_ROOT}/shared/rules/" + name, text)

    def test_the_quality_bar_of_authoring_points_to_the_rule_files(self):
        text = (PLUGIN / "shared" / "authoring.md").read_text(encoding="utf-8")
        bar = text[text.index("## Quality bar"):text.index("## Boards")]
        for name in RULE_FILES:
            self.assertIn("rules/" + name, bar)

    def test_the_session_gets_a_pointer_to_the_rules_and_not_their_text(self):
        env = {"PATH": "/usr/bin:/bin", "CLAUDE_PLUGIN_OPTION_SUGGEST_VISUAL_DOCS": "false"}
        out = subprocess.run(["sh", str(PLUGIN / "scripts" / "session-context.sh")], capture_output=True, text=True,
                             encoding="utf-8", env=env, check=True).stdout
        line = next((l for l in out.splitlines() if POINTER in l), "")
        self.assertIn(as_shell_path(RULES) + "/", line)
        self.assertNotIn("bold lead", out)

    def test_every_subagent_gets_a_pointer_to_the_rules_and_not_their_text(self):
        out = subprocess.run([sys.executable, str(PLUGIN / "scripts" / "subagent-context.py")], capture_output=True,
                             text=True, encoding="utf-8", check=True).stdout
        context = json.loads(out)["hookSpecificOutput"]["additionalContext"]
        line = next((l for l in context.splitlines() if POINTER in l), "")
        folder = re.search(r"(/\S+/shared/rules)/", line)
        self.assertTrue(folder and Path(folder[1]).is_dir(), line)
        self.assertNotIn("bold lead", context)


if __name__ == "__main__":
    unittest.main()
