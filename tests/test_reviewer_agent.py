"""The reviewer cannot edit: its tool list is an allowlist without Edit, Write or NotebookEdit, and agent-review starts it."""
import re
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent / "plugins" / "suwagent"


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    block = re.match(r"\A---\n(.*?)\n---\n", text, re.S)[1]
    return dict(line.split(":", 1) for line in block.splitlines() if ":" in line)


class Reviewer(unittest.TestCase):
    def test_the_tool_list_is_an_allowlist_with_no_editing_tool(self):
        fields = {k.strip(): v.strip() for k, v in frontmatter(PLUGIN / "agents" / "reviewer.md").items()}
        self.assertEqual("reviewer", fields["name"])
        self.assertIn("tools", fields, "without a tools line the agent inherits Edit and Write")
        tools = {t.strip() for t in fields["tools"].split(",")}
        self.assertFalse(tools & {"Edit", "Write", "NotebookEdit", "MultiEdit"}, tools)
        self.assertNotIn("disallowedTools", fields)
        self.assertTrue({"Read", "Grep", "Glob"} <= tools)

    def test_agent_review_starts_the_reviewer_and_not_a_general_purpose_agent(self):
        skill = (PLUGIN / "skills" / "agent-review" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("suwagent:reviewer", skill)
        self.assertNotIn("general-purpose", skill)
        self.assertIn("never reviews the change it wrote", skill)

    def test_every_finding_carries_a_guard_and_comes_back_in_chat_with_no_page(self):
        skill = (PLUGIN / "skills" / "agent-review" / "SKILL.md").read_text(encoding="utf-8")
        agent = (PLUGIN / "agents" / "reviewer.md").read_text(encoding="utf-8")
        for text in (skill, agent):
            self.assertIn("`guard`", text)
            self.assertNotIn("vdoc.py", text)
        self.assertIn("guard candidates", skill)
        self.assertIn("short list in chat", skill)
        proof = (PLUGIN / "skills" / "pr-proof" / "SKILL.md").read_text(encoding="utf-8")
        for text in (skill, proof):
            self.assertRegex(text, r"`remaining`[\s\S]{0,300}finding|finding[\s\S]{0,300}`remaining`")

    def test_the_reviewer_judges_whether_the_tests_of_a_touched_criterion_would_go_red(self):
        agent = (PLUGIN / "agents" / "reviewer.md").read_text(encoding="utf-8")
        self.assertIn("each acceptance criterion the diff touches", agent)
        self.assertIn("whether they would go red if the behaviour broke", agent)
        self.assertIn('the engineering rule "A test must be able to fail"', agent)

    def test_the_reviewer_reads_the_threat_page_and_judges_untrusted_input_by_it(self):
        agent = " ".join((PLUGIN / "agents" / "reviewer.md").read_text(encoding="utf-8").split())
        self.assertIn("`docs/threats.md`, when the repository has one", agent)
        self.assertIn("takes an input it calls untrusted without a check", agent)

    def test_a_finding_gets_a_kind_only_from_a_list_the_caller_gives(self):
        skill = (PLUGIN / "skills" / "agent-review" / "SKILL.md").read_text(encoding="utf-8")
        agent = (PLUGIN / "agents" / "reviewer.md").read_text(encoding="utf-8")
        self.assertIn("`kind`, only when your brief gives a list of kinds", agent)
        self.assertIn("`other` when none fits", agent)
        self.assertIn("Never a kind outside the list", agent)
        self.assertIn("hand it to the\n  reviewer word for word", skill)
        self.assertIn("Without a list, findings have no kind", skill)

    def test_the_shipper_agent_moved_out_and_suwagent_names_no_other_plugin(self):
        self.assertFalse((PLUGIN / "agents" / "shipper.md").exists())
        skill = (PLUGIN / "skills" / "agent-review" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("fallback", skill)


if __name__ == "__main__":
    unittest.main()
