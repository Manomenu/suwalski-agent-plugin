"""The pictures of a page are made by the recorder agent on a cheaper model, named once: in the agent's own file."""
import unittest

from test_reviewer_agent import PLUGIN, frontmatter


class Recorder(unittest.TestCase):
    def test_the_agent_runs_on_a_cheaper_model_and_cannot_edit(self):
        fields = {k.strip(): v.strip() for k, v in frontmatter(PLUGIN / "agents" / "recorder.md").items()}
        self.assertEqual("sonnet", fields["model"])
        self.assertFalse({t.strip() for t in fields["tools"].split(",")} & {"Edit", "Write", "NotebookEdit"})

    def test_it_looks_for_faults_of_the_product_before_the_push_and_reports_them_first(self):
        agent = (PLUGIN / "agents" / "recorder.md").read_text(encoding="utf-8")
        self.assertIn("look for faults of the change itself", agent)
        self.assertLess(agent.index("Return first the faults"), agent.index("Then one line per file"))
        proof = (PLUGIN / "skills" / "pr-proof" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("## `record`: the recordings alone, before the push", proof)
        self.assertIn("[record:", frontmatter(PLUGIN / "skills" / "pr-proof" / "SKILL.md")["argument-hint"])

    def test_the_skills_that_show_screens_hand_the_shooting_to_it_and_name_no_model(self):
        for skill in ("pr-proof", "prototype-ui"):
            text = (PLUGIN / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("suwagent:recorder", text)
            self.assertNotIn("sonnet", text.lower())


if __name__ == "__main__":
    unittest.main()
