"""The README cannot go stale silently: it names every skill, names no skill that is gone, and counts skills and page kinds right."""
import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
SKILLS = {p.name for p in (ROOT / "plugins" / "suwagent" / "skills").iterdir() if (p / "SKILL.md").is_file()}
spec = importlib.util.spec_from_file_location("vdoc", ROOT / "plugins" / "suwagent" / "scripts" / "vdoc.py")
vdoc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vdoc)
# Hyphenated words that start like a skill name but are not one.
NOT_SKILLS = {"spec-driven", "criteria-update", "visual-workflow"}


def mentions(name):
    return re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", README) is not None


class Readme(unittest.TestCase):
    def test_every_slash_command_is_a_skill_that_exists(self):
        named = set(re.findall(r"/suwagent:([a-z][a-z0-9-]*)", README))
        self.assertFalse(named - SKILLS, f"README names skills with no folder: {sorted(named - SKILLS)}")

    def test_no_other_skill_like_name_points_at_a_removed_skill(self):
        prefixes = {name.split("-")[0] for name in SKILLS} | {"criteria", "spec", "review"}
        candidates = set(re.findall(rf"(?<![\w/-])((?:{'|'.join(sorted(prefixes))})(?:-[a-z]+)+)(?![\w-])", README))
        stale = candidates - SKILLS - NOT_SKILLS
        self.assertFalse(stale, f"README names skills with no folder: {sorted(stale)}")

    def test_every_skill_folder_is_named_in_the_readme(self):
        # visual-plan is started only when the owner asks for it, so nothing recommends it, the README included
        missing = sorted(name for name in SKILLS - {"visual-plan"} if not mentions(name))
        self.assertFalse(missing, f"README never names: {missing}")

    def test_the_stated_number_of_skills_is_the_real_one(self):
        stated = {int(n) for n in re.findall(r"\b(\d+) skills\b", README)}
        self.assertTrue(stated, "README should say how many skills there are")
        self.assertEqual({len(SKILLS)}, stated)

    def test_the_stated_number_of_page_kinds_is_the_real_one(self):
        stated = {int(n) for n in re.findall(r"\b(\d+) kinds of page\b", README)}
        self.assertTrue(stated, "README should say how many kinds of page there are")
        self.assertEqual({len(vdoc.KINDS)}, stated)


if __name__ == "__main__":
    unittest.main()
