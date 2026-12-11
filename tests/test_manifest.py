"""The marketplace and the plugin manifest agree with each other and with the files: a broken manifest, a
missing file a hook or a skill points at, or an option nobody declared would fail only at install time."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKET = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
TEXT = {".md", ".json", ".sh", ".py", ".html"}


def plugins():
    return [(entry, ROOT / entry["source"]) for entry in MARKET["plugins"]]


def manifest(folder):
    return json.loads((folder / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))


def texts(folder):
    return [p for p in folder.rglob("*") if p.is_file() and p.suffix in TEXT and "__pycache__" not in p.parts]


class Manifest(unittest.TestCase):
    def test_the_marketplace_names_each_plugin_as_its_manifest_does(self):
        self.assertRegex(MARKET["name"], SLUG)
        for entry, folder in plugins():
            with self.subTest(plugin=entry["name"]):
                self.assertTrue(folder.is_dir(), f'{entry["source"]} is not a folder')
                self.assertEqual(entry["name"], manifest(folder)["name"])
                self.assertRegex(entry["name"], SLUG)
                for field in ("description", "author", "license"):
                    self.assertTrue(manifest(folder).get(field), f"plugin.json has no {field}")

    def test_the_marketplace_description_names_no_skill_the_plugin_lacks(self):
        for entry, folder in plugins():
            skills = {p.name for p in (folder / "skills").iterdir() if p.is_dir()} if (folder / "skills").is_dir() else set()
            for gone in ("task triage", "ship to a pull request", "garden"):
                self.assertNotIn(gone, entry["description"], f'the marketplace still promises "{gone}"; the plugin has {sorted(skills)}')

    def test_every_file_under_the_plugin_root_that_a_text_names_exists(self):
        for _, folder in plugins():
            for path in texts(folder):
                for ref in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([A-Za-z0-9_./-]+)", path.read_text(encoding="utf-8", errors="replace")):
                    with self.subTest(file=path.relative_to(folder).as_posix(), ref=ref):
                        self.assertTrue((folder / ref.rstrip(".")).exists(), f"{ref} does not exist in the plugin")

    def test_every_option_a_script_reads_is_declared_in_the_manifest(self):
        for _, folder in plugins():
            declared = {name.upper() for name in manifest(folder).get("userConfig", {})}
            read = set()
            for path in texts(folder):
                read |= set(re.findall(r"CLAUDE_PLUGIN_OPTION_([A-Z0-9_]+)", path.read_text(encoding="utf-8", errors="replace")))
            self.assertEqual(set(), read - declared, "an option is read but not declared in userConfig")

    def test_every_agent_has_a_name_that_matches_its_file_and_a_description(self):
        for _, folder in plugins():
            for path in (folder / "agents").glob("*.md"):
                head = path.read_text(encoding="utf-8").split("---")[1]
                with self.subTest(agent=path.name):
                    self.assertIn(f"name: {path.stem}\n", head)
                    self.assertRegex(head, r"\ndescription: \S")


    def test_every_subagent_gets_the_standing_rules_with_paths_that_exist(self):
        import subprocess
        import sys
        for _, folder in plugins():
            config = json.loads((folder / "hooks" / "hooks.json").read_text(encoding="utf-8"))
            if "hooks" not in config:
                continue  # a mod: a hooks module, no command hooks and no subagents of its own
            hooks = config["hooks"]
            self.assertIn("subagent-context.py", json.dumps(hooks["SubagentStart"]))
            out = subprocess.run([sys.executable, str(folder / "scripts" / "subagent-context.py")], capture_output=True,
                                 text=True, encoding="utf-8", check=True).stdout
            output = json.loads(out)["hookSpecificOutput"]
            self.assertEqual("SubagentStart", output["hookEventName"])
            rules = output["additionalContext"]
            self.assertNotIn("{dir}", rules)
            self.assertLess(len(rules), 2000, "every subagent pays for these rules: keep them short")
            named = re.findall(r"(/\S+\.md)", rules)
            self.assertEqual(2, len(named))
            for path in named:
                self.assertTrue(Path(path.rstrip(".:")).is_file(), path)
            for phrase in ("Never ask the person a question", "ran (the command), read (file:line) or guess"):
                self.assertIn(phrase, rules)


if __name__ == "__main__":
    unittest.main()
