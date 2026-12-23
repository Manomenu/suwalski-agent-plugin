"""The pictures of a page are made by the recorder agent on a cheaper model, named once: in the agent's own file."""
import unittest

from test_reviewer_agent import PLUGIN, frontmatter


class Recorder(unittest.TestCase):
    def test_the_agent_runs_on_a_cheaper_model_and_cannot_edit(self):
        fields = {k.strip(): v.strip() for k, v in frontmatter(PLUGIN / "agents" / "recorder.md").items()}
        self.assertEqual("sonnet", fields["model"])
        self.assertFalse({t.strip() for t in fields["tools"].split(",")} & {"Edit", "Write", "NotebookEdit"})

    def test_a_fault_walk_happens_only_when_asked_and_reports_its_faults_first_with_what_was_not_walked(self):
        agent = (PLUGIN / "agents" / "recorder.md").read_text(encoding="utf-8")
        for phrase in ("Only when the brief asks for a fault walk", "look for faults of the product", "Fix none",
                       "open with the faults", "what the recorder could not walk"):
            self.assertIn(phrase, " ".join(agent.split()))

    def test_record_makes_no_page_asks_for_the_walk_and_hands_over_one_folder_with_the_notes(self):
        path = PLUGIN / "skills" / "pr-proof" / "SKILL.md"
        section = " ".join(path.read_text(encoding="utf-8").split("## `record`")[1].split("## How it reads")[0].split())
        for phrase in ("before the push", "write no page", "asking the recorder for a fault walk", "do the walk yourself",
                       "`before/`", "`shots.md`", "Return the faults first"):
            self.assertIn(phrase, section)
        self.assertIn("[record:", frontmatter(path)["argument-hint"])

    def test_a_change_that_does_not_show_on_a_screen_gets_no_recording(self):
        proof = " ".join((PLUGIN / "skills" / "pr-proof" / "SKILL.md").read_text(encoding="utf-8").split())
        self.assertIn("or a screen on which the change does not show. Record nothing", proof)
        self.assertIn("or nothing to see on a screen, make no recording", proof)

    def test_the_skills_that_show_screens_hand_the_shooting_to_it_and_name_no_model(self):
        for skill in ("pr-proof", "prototype-ui"):
            text = (PLUGIN / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("suwagent:recorder", text)
            self.assertNotIn("sonnet", text.lower())


if __name__ == "__main__":
    unittest.main()
