"""Every page kind starts from its skeleton in shared/kinds/, whose comments are the way into the block files of
shared/blocks/; the spec and the plan keep the owner's comment buttons in the calm column; the plan is an overview
nobody is sent to; and the block catalog lives only as block files."""
import git_env  # noqa: F401  (drops a hook's GIT_DIR before any test runs git)
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PLUGIN = REPO / "plugins" / "suwagent"
VDOC = PLUGIN / "scripts" / "vdoc.py"
SHARED = PLUGIN / "shared"
ROLE_RE = re.compile(r'<section\b[^>]*data-role="([\w-]+)"')


def vdoc(*args, cwd):
    return subprocess.run([sys.executable, str(VDOC), *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")


def new_page(kind):
    root = Path(tempfile.mkdtemp(prefix=f"vdoc-{kind}-"))
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    made = vdoc("new", kind, "export-csv", "--title", "Eksport CSV", "--date", "2026-12-05", cwd=root)
    assert made.returncode == 0, made.stderr
    page = root / "docs" / "visual" / kind / "2026-12-05-export-csv.html"
    content = re.search(r"<!-- CONTENT START -->(.*?)<!-- CONTENT END -->", page.read_text(encoding="utf-8"), re.S)[1]
    return root, page, content


def tracked_text_files():
    names = subprocess.run(["git", "ls-files"], cwd=REPO, capture_output=True, text=True, check=True).stdout.split()
    for name in names:
        path = REPO / name
        if path.suffix in {".md", ".html", ".json", ".py", ".sh"} and path.is_file():
            yield name, path.read_text(encoding="utf-8", errors="replace")


class Skeletons(unittest.TestCase):
    def test_every_kind_has_a_skeleton_whose_comments_name_only_block_files_that_exist(self):
        for kind in ("spec", "plan", "recap", "proof", "prototype", "roadmap", "analysis"):
            with self.subTest(kind=kind):
                skeleton = SHARED / "kinds" / f"{kind}.html"
                comments = " ".join(re.findall(r"<!--(.*?)-->", skeleton.read_text(encoding="utf-8"), re.S))
                named = set(re.findall(r"blocks/([\w-]+\.md)", comments))
                self.assertTrue(named)
                for name in named:
                    self.assertTrue((SHARED / "blocks" / name).is_file(), f"{kind}.html names blocks/{name}, which does not exist")
                self.assertRegex(comments, r"any other block of\s+shared/blocks/")

    def test_new_spec_lays_out_goal_and_promises_and_ids_numbers_its_criterion(self):
        root, page, content = new_page("spec")
        self.assertEqual(["goal", "acceptance"], ROLE_RE.findall(content))
        self.assertIn('<ul class="marks">', content)
        for optional in ('"scenarios"', '"decisions"', '"questions"'):
            self.assertIn(optional, content, "the optional parts are named in the skeleton's comments")
        ids = vdoc("ids", str(page), cwd=root)
        self.assertEqual(0, ids.returncode, ids.stdout + ids.stderr)
        self.assertIn("AC-export-csv-1", page.read_text(encoding="utf-8"))
        checked = vdoc("check", str(page), cwd=root)
        self.assertEqual(0, checked.returncode, checked.stdout)

    def test_new_plan_is_an_overview_with_goal_approach_and_choices(self):
        root, page, content = new_page("plan")
        self.assertEqual(["goal", "approach", "choices"], ROLE_RE.findall(content))
        approach = re.search(r'data-role="approach".*?</section>', content, re.S)[0]
        self.assertIn('<div class="media-pair">', approach)
        self.assertIn('"open"', content)
        for gone in ('class="files"', 'class="steps"', 'data-role="verification"', "x-code"):
            self.assertNotIn(gone, content)
        checked = vdoc("check", str(page), cwd=root)
        self.assertEqual(0, checked.returncode, checked.stdout)
        self.assertNotIn("WARN", checked.stdout)


class GoalFirst(unittest.TestCase):
    def test_every_kind_but_the_proof_and_the_analysis_opens_with_its_goal_and_fixed_points(self):
        for kind in ("spec", "plan", "recap", "prototype", "roadmap"):
            with self.subTest(kind=kind):
                _, _, content = new_page(kind)
                self.assertEqual("goal", ROLE_RE.findall(content)[0])
                goal = re.search(r'data-role="goal".*?</section>', content, re.S)[0]
                self.assertRegex(goal, r'<ul class="(leads|checks)">')
                self.assertIn("blocks/goal.md", goal)

    def test_the_proof_keeps_star_and_names_the_goal_in_its_task_part(self):
        _, _, content = new_page("proof")
        task = re.search(r'data-role="task".*?</section>', content, re.S)[0]
        self.assertIn("<h2>Goal:", task)
        self.assertIn("rules/goal-first.md", task)
        self.assertIn('<ul class="leads">', task)

    def test_a_fact_whose_note_names_no_kind_warns(self):
        root, page, _ = new_page("spec")
        text = page.read_text(encoding="utf-8")
        untagged = text.replace("Fact: its source · Your decision: its reason · Assumption: how to check it · Agent's proposal: its reason", "the docs", 1)
        page.write_text(untagged, encoding="utf-8")
        self.assertIn('the fact note "the docs" opens with no kind', vdoc("check", str(page), cwd=root).stdout)
        page.write_text(untagged.replace(">the docs<", ">Założenie: limit dostawcy<"), encoding="utf-8")
        self.assertNotIn("opens with no kind", vdoc("check", str(page), cwd=root).stdout)

    def test_a_goal_without_fixed_points_fails(self):
        root, page, _ = new_page("plan")
        text = page.read_text(encoding="utf-8")
        text = re.sub(r'(<section data-role="goal">.*?)<ul class="leads">.*?</ul>', r"\1", text, count=1, flags=re.S)
        page.write_text(text, encoding="utf-8")
        checked = vdoc("check", str(page), cwd=root)
        self.assertEqual(1, checked.returncode, checked.stdout)
        self.assertIn('<section data-role="goal"> names no facts', checked.stdout)

    def test_a_plan_with_its_parts_out_of_order_fails(self):
        root, page, _ = new_page("plan")
        text = page.read_text(encoding="utf-8")
        goal = re.search(r'<section data-role="goal">.*?</section>\n', text, re.S)[0]
        text = text.replace(goal, "").replace("<!-- CONTENT END -->", goal + "<!-- CONTENT END -->")
        page.write_text(text, encoding="utf-8")
        checked = vdoc("check", str(page), cwd=root)
        self.assertIn("a plan page's sections come in this order: goal, approach, choices, open (optional)", checked.stdout)


class CalmColumnWithComments(unittest.TestCase):
    def test_every_kind_is_calm_and_only_spec_and_plan_get_comment_buttons(self):
        template = (SHARED / "template.html").read_text(encoding="utf-8")
        self.assertIn(':is([data-kind="proof"], [data-kind="recap"], [data-kind="spec"], [data-kind="plan"], [data-kind="prototype"], [data-kind="roadmap"], [data-kind="analysis"]) {', template)
        self.assertIn('const commentable = ["spec", "plan", "roadmap", "analysis"].includes(root.dataset.kind);', template)
        self.assertIn("if (!h || !commentable) return;", template)
        self.assertIn("document.body.append(bar)", template, "the feedback bar stays")


class PlanIsHidden(unittest.TestCase):
    ALLOWED = ("plugins/suwagent/skills/visual-plan/", "plugins/suwagent/shared/kinds/plan.html",
               "plugins/suwagent/scripts/vdoc.py", "tests/")

    def test_nothing_outside_its_own_files_names_visual_plan(self):
        for name, text in tracked_text_files():
            if name.startswith(self.ALLOWED):
                continue
            with self.subTest(file=name):
                self.assertNotIn("visual-plan", text)

    def test_the_skill_starts_only_when_asked(self):
        skill = (PLUGIN / "skills" / "visual-plan" / "SKILL.md").read_text(encoding="utf-8")
        description = re.search(r"^description: (.*)$", skill, re.M)[1]
        self.assertIn("Start it only when the user explicitly asks for a plan or an overview of the approach", description)


class BlockFilesOnly(unittest.TestCase):
    def test_the_catalog_is_gone_and_nothing_points_at_it(self):
        self.assertFalse((SHARED / "components.md").exists())
        for name, text in tracked_text_files():
            if name.startswith("tests/"):
                continue
            with self.subTest(file=name):
                self.assertNotIn("components.md", text)

    def test_authoring_keeps_only_the_workflow(self):
        text = (SHARED / "authoring.md").read_text(encoding="utf-8")
        for gone in ("## Quality bar", "minutes of reading", "## Header"):
            self.assertNotIn(gone, text)
        for kept in ("vdoc.py\" new", "check", "register", "Hand over", "shot"):
            self.assertIn(kept, text)

    def test_every_skill_that_writes_a_page_points_to_its_skeleton(self):
        for skill, kind in (("visual-spec", "spec"), ("visual-plan", "plan"), ("visual-recap", "recap"), ("pr-proof", "proof"),
                            ("visual-roadmap", "roadmap"), ("analysis", "analysis")):
            with self.subTest(skill=skill):
                text = (PLUGIN / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn(f"${{CLAUDE_PLUGIN_ROOT}}/shared/kinds/{kind}.html", text)


if __name__ == "__main__":
    unittest.main()
