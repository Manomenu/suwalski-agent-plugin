"""Every skill has a valid frontmatter whose name matches its folder, and the session context names every page kind."""
import re
import subprocess
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent / "plugins" / "suwagent"
SKILLS = PLUGIN / "skills"
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def as_shell_path(path):
    """The hook runs in sh, which on Windows (Git Bash) prints a C: drive path as /c/..."""
    drive_path = re.match(r"([A-Za-z]):/(.*)", path.as_posix())
    return f"/{drive_path[1].lower()}/{drive_path[2]}" if drive_path else path.as_posix()


def frontmatter(path):
    m = FRONTMATTER.match(path.read_text(encoding="utf-8"))
    assert m, f"{path} has no frontmatter"
    fields = {}
    for line in m.group(1).splitlines():
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields


class Skills(unittest.TestCase):
    def test_every_skill_names_itself_after_its_folder_and_says_when_to_use_it(self):
        for folder in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
            with self.subTest(skill=folder.name):
                fields = frontmatter(folder / "SKILL.md")
                self.assertEqual(folder.name, fields.get("name"))
                self.assertGreater(len(fields.get("description", "")), 80)

    def test_the_method_skills_exist(self):
        for name in ("agent-review", "visual-spec", "visual-recap", "pr-proof"):
            self.assertTrue((SKILLS / name / "SKILL.md").exists(), name)

    def test_session_context_names_every_page_kind_and_the_method_skills(self):
        hot = (PLUGIN / "hooks" / "context" / "visual-workflow.md").read_text(encoding="utf-8")
        self.assertIn("docs/visual/<kind>/", hot)
        for skill in ("agent-review", "pr-proof"):
            self.assertIn(f"/suwagent:{skill}", hot)
        method = (PLUGIN / "hooks" / "context" / "method.md").read_text(encoding="utf-8")
        for kind in ("plan", "recap", "proof"):
            self.assertIn(f"docs/visual/{kind}/", method)
        for phrase in ("living spec per feature", "one-way", "characterization tests", "always-careful", "docs/adr/"):
            self.assertIn(phrase, method)

    def test_removed_skills_stay_removed_and_nothing_points_at_them(self):
        for name in ("criteria-triage", "spec-review", "visual-deviation", "task-triage"):
            self.assertFalse((SKILLS / name).exists(), name)
        for path in list(PLUGIN.rglob("*.md")) + list(PLUGIN.rglob("*.json")):
            text = path.read_text(encoding="utf-8")
            for name in ("criteria-triage", "spec-review", "visual-deviation", "task-triage"):
                self.assertNotIn(name, text, f"{path} still names {name}")

    def test_ship_and_garden_moved_out_of_suwagent(self):
        for name in ("ship", "garden"):
            self.assertFalse((SKILLS / name).exists(), name)
        self.assertFalse((PLUGIN / "agents" / "shipper.md").exists())
        for path in list(PLUGIN.rglob("*.md")) + list(PLUGIN.rglob("*.json")):
            text = path.read_text(encoding="utf-8")
            for stale in ("suwagent:ship", "suwagent:garden", "suwagent:shipper"):
                self.assertNotIn(stale, text, f"{path} still names {stale}")

    def test_suwgate_is_named_only_in_the_readme_recommendation(self):
        root = PLUGIN.parents[1]
        tracked = subprocess.run(["git", "ls-files"], cwd=root, capture_output=True, text=True, check=True).stdout.split("\n")
        for name in filter(None, tracked):
            path = root / name
            if name == "tests/test_skills.py" or not path.is_file() or path.suffix == ".png":
                continue
            lines = path.read_text(encoding="utf-8", errors="replace").lower().split("\n")
            hits = [line for line in lines if "suwgate" in line]
            if name == "README.md":
                hits = [line for line in hits if not line.startswith("**works well with.**")]
                self.assertEqual(sum("suwgate" in line for line in lines), 1, "README names suwgate in one line only")
            self.assertEqual(hits, [], f"{name} names the gate tool: suwagent works alone, only the README recommendation may name it")

    def test_pr_proof_records_with_the_project_recorder_never_from_ci(self):
        skill = (SKILLS / "pr-proof" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Only from the project's own recorder", skill)
        self.assertIn("Handed-over recordings win", skill)
        self.assertNotIn("proof-media", skill)
        self.assertNotIn("gh run download", skill)
        self.assertIn("recordings:", frontmatter(SKILLS / "pr-proof" / "SKILL.md")["argument-hint"])

    def test_the_hook_names_the_method_file_by_its_absolute_path(self):
        import subprocess
        out = subprocess.run(["sh", str(PLUGIN / "scripts" / "session-context.sh")], capture_output=True, text=True,
                             encoding="utf-8", env={"PATH": "/usr/bin:/bin"}, check=True).stdout
        self.assertIn(as_shell_path(PLUGIN / "hooks" / "context" / "method.md"), out)

    def test_first_principles_are_always_on_and_the_hook_names_their_file(self):
        import subprocess
        env = {"PATH": "/usr/bin:/bin", "CLAUDE_PLUGIN_OPTION_SUGGEST_VISUAL_DOCS": "false",
               "CLAUDE_PLUGIN_OPTION_QUICK_RECAP": "false", "CLAUDE_PLUGIN_OPTION_MANDATORY_DOCS": "false",
               "CLAUDE_PLUGIN_OPTION_THINK_BIGGER": "false"}
        out = subprocess.run(["sh", str(PLUGIN / "scripts" / "session-context.sh")], capture_output=True, text=True,
                             encoding="utf-8", env=env, check=True).stdout
        self.assertIn('First principles, never "as always"', out)
        self.assertIn(as_shell_path(PLUGIN / "hooks" / "context" / "first-principles.md"), out)
        self.assertNotIn("A bigger goal", out)
        on = subprocess.run(["sh", str(PLUGIN / "scripts" / "session-context.sh")], capture_output=True, text=True,
                            encoding="utf-8", env={"PATH": "/usr/bin:/bin"}, check=True).stdout
        self.assertIn("A bigger goal, never a bigger pull request", on)
        procedure = (PLUGIN / "hooks" / "context" / "first-principles.md").read_text(encoding="utf-8")
        for phrase in ("Name the goal as an outcome, never as a tool", "Separate facts from assumptions",
                       "Delete before improving", "Compare with the usual way", "The Algorithm", "Who set each requirement",
                       "A small, known problem: copy.", "Five questions that find an assumption", "A price is not physics", "Test it at a small scale",
                       "Propose, never rebuild silently"):
            self.assertIn(phrase, procedure)
        self.assertIn("engineering.md beside it", out)
        rules = (PLUGIN / "hooks" / "context" / "engineering.md").read_text(encoding="utf-8")
        self.assertEqual(list(range(1, 20)), [int(n) for n in re.findall(r"^(\d+)\. \*\*", rules, re.M)])
        review = (SKILLS / "agent-review" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/hooks/context/engineering.md", review)
        reviewer = (PLUGIN / "agents" / "reviewer.md").read_text(encoding="utf-8")
        for phrase in ("engineering rules file whose path your brief", "`proof`: how far you got", "no findings is a valid result"):
            self.assertIn(phrase, reviewer)
        for skill in ("autopilot", "visual-plan", "analysis"):
            self.assertIn("hooks/context/first-principles.md", (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8"))



class SessionContext(unittest.TestCase):
    def test_the_session_start_output_stays_under_the_hook_output_cap(self):
        """Claude Code passes a hook's stdout to the agent only up to 10,000 characters; above that it saves a file
        and the agent sees a 2,000-character preview, so the method would drop out of every session."""
        import subprocess
        out = subprocess.run(["sh", str(PLUGIN / "scripts" / "session-context.sh")], capture_output=True, text=True,
                             encoding="utf-8", env={"PATH": "/usr/bin:/bin"}, check=True).stdout
        self.assertLess(len(out), 9500, f"session context is {len(out)} characters; shorten hooks/context/*.md")
        self.assertLess(len(out.encode("utf-8")), 7500, "the session context is the working agreement: keep it short")

    def test_the_context_opens_with_the_five_step_workflow_map(self):
        import subprocess
        out = subprocess.run(["sh", str(PLUGIN / "scripts" / "session-context.sh")], capture_output=True, text=True,
                             encoding="utf-8", env={"PATH": "/usr/bin:/bin"}, check=True).stdout
        self.assertTrue(out.startswith("How a task runs here (follow it without being asked):\n"), out[:80])
        lines = out.splitlines()[1:6]
        for number, line in enumerate(lines, 1):
            self.assertTrue(line.startswith(f"{number}. "), line)
        self.assertIn("/suwagent:visual-spec", lines[0])
        self.assertIn("/suwagent:pr-proof", lines[3])
        self.assertNotIn("/suwagent:", out[:out.index("1. ")])
        self.assertLess(out.index("/suwagent:pr-proof"), out.index("The method is described in"))


if __name__ == "__main__":
    unittest.main()
