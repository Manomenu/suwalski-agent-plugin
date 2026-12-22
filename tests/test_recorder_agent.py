"""The pictures of a page are made by the recorder agent on a cheaper model, named once: in the agent's own file."""
import unittest

from test_reviewer_agent import PLUGIN, frontmatter


class Recorder(unittest.TestCase):
    def test_the_agent_runs_on_a_cheaper_model_and_cannot_edit(self):
        fields = {k.strip(): v.strip() for k, v in frontmatter(PLUGIN / "agents" / "recorder.md").items()}
        self.assertEqual("sonnet", fields["model"])
        self.assertFalse({t.strip() for t in fields["tools"].split(",")} & {"Edit", "Write", "NotebookEdit"})

    def test_the_skills_that_show_screens_hand_the_shooting_to_it_and_name_no_model(self):
        for skill in ("pr-proof", "prototype-ui"):
            text = (PLUGIN / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("suwagent:recorder", text)
            self.assertNotIn("sonnet", text.lower())


if __name__ == "__main__":
    unittest.main()
