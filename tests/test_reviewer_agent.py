"""suwagent ships no agent of its own: the reviewer and the shipper moved to the suwgate plugin, and agent-review works with or without it."""
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent / "plugins" / "suwagent"


class NoAgents(unittest.TestCase):
    def test_suwagent_ships_no_reviewer_and_no_shipper_agent(self):
        for name in ("reviewer", "shipper"):
            self.assertFalse((PLUGIN / "agents" / f"{name}.md").exists(), name)
        self.assertFalse((PLUGIN / "agents").exists() and any((PLUGIN / "agents").iterdir()))

    def test_agent_review_names_the_suwgate_reviewer_and_carries_the_fallback(self):
        skill = (PLUGIN / "skills" / "agent-review" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("suwgate:reviewer", skill)
        self.assertNotIn("suwagent:reviewer", skill)
        self.assertIn("general-purpose subagent", skill)
        self.assertIn("read-only", skill)
        self.assertIn("file:line", skill)
        self.assertIn("never reviews the change it wrote", skill)

    def test_every_finding_carries_a_guard_and_the_page_lists_the_candidates(self):
        skill = (PLUGIN / "skills" / "agent-review" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("`guard`", skill)
        self.assertIn("`guards`", skill)
        self.assertIn("guard candidates", skill)


if __name__ == "__main__":
    unittest.main()
