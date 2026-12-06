"""stop-visual-check.py blocks the end of a turn while a changed visual page fails `vdoc.py check`, and otherwise stays silent."""
import git_env  # noqa: F401  (drops a hook's GIT_DIR before any test runs git)
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "plugins" / "suwagent" / "scripts"
HOOK, VDOC = SCRIPTS / "stop-visual-check.py", SCRIPTS / "vdoc.py"
GOOD = ('<section data-role="goal"><h2>goal</h2><p>x</p><ul class="leads"><li><b>x.</b> x</li></ul></section>\n'
        + "".join(f'<section data-role="{role}"><h2>{role}</h2><p>x</p></section>\n' for role in ("approach", "choices")))


def git(root, *args):
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


class StopHook(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="stop-visual-"))
        git(self.root, "init", "-q")
        git(self.root, "config", "user.email", "t@example.com")
        git(self.root, "config", "user.name", "t")

    def page(self, kind="plan", slug="export", body=None):
        run = subprocess.run([sys.executable, str(VDOC), "new", kind, slug, "--title", "Export plan", "--date", "2026-10-25"],
                             cwd=self.root, capture_output=True, text=True, check=True)
        path = self.root / "docs" / "visual" / kind / f"2026-10-25-{slug}.html"
        # every kind starts from a skeleton; no body means an emptied content area, a page check fails
        text = path.read_text(encoding="utf-8")
        path.write_text(re.sub(r"<!-- CONTENT START -->.*?<!-- CONTENT END -->",
                               lambda m: f"<!-- CONTENT START -->\n{body or ''}\n<!-- CONTENT END -->", text, flags=re.S), encoding="utf-8")
        return path

    def stop(self, **extra):
        payload = {"cwd": str(self.root), "hook_event_name": "Stop", "stop_hook_active": False, **extra}
        run = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload), capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(0, run.returncode, run.stderr)
        return run.stdout

    def test_a_new_broken_page_blocks_and_shows_the_problem_and_the_fix(self):
        self.page()
        out = json.loads(self.stop())
        self.assertEqual("block", out["decision"])
        self.assertIn("docs/visual/plan/2026-10-25-export.html", out["reason"])
        self.assertIn("ERROR the content area is empty", out["reason"])
        self.assertIn("vdoc.py", out["reason"])

    def test_a_good_new_page_passes(self):
        self.page(body=GOOD)
        self.assertEqual("", self.stop())

    def test_a_modified_committed_page_that_breaks_blocks(self):
        path = self.page("spec", "notes", body='<section data-role="tldr"><h2>TL;DR</h2><p>x</p></section>')
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "spec")
        text = path.read_text(encoding="utf-8").replace("<!-- CONTENT END -->", "<section><h2>Open</h2></section>\n<section><!-- CONTENT END -->")
        path.write_text(text, encoding="utf-8")
        self.assertEqual("block", json.loads(self.stop())["decision"])

    def test_an_ignored_page_written_now_is_checked(self):
        (self.root / ".gitignore").write_text("docs/visual/plan/\n", encoding="utf-8")
        self.page()
        self.assertEqual("block", json.loads(self.stop())["decision"])

    def test_a_clean_committed_page_is_left_alone(self):
        self.page()
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "broken page committed earlier")
        self.assertEqual("", self.stop())

    def test_stop_hook_active_never_blocks_again(self):
        self.page()
        self.assertEqual("", self.stop(stop_hook_active=True))

    def test_outside_a_git_repository_and_on_bad_input_it_does_nothing(self):
        outside = tempfile.mkdtemp(prefix="stop-nogit-")
        run = subprocess.run([sys.executable, str(HOOK)], input=json.dumps({"cwd": outside}), capture_output=True, text=True)
        self.assertEqual((0, ""), (run.returncode, run.stdout))
        run = subprocess.run([sys.executable, str(HOOK)], input="not json", capture_output=True, text=True)
        self.assertEqual((0, ""), (run.returncode, run.stdout))

    def test_no_visual_pages_means_silence(self):
        (self.root / "README.md").write_text("x", encoding="utf-8")
        self.assertEqual("", self.stop())


class HooksJson(unittest.TestCase):
    def test_the_four_events_are_wired_with_exec_form_and_the_plugin_root(self):
        hooks = json.loads((SCRIPTS.parent / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]
        self.assertEqual({"SessionStart", "SubagentStart", "PreToolUse", "Stop"}, set(hooks))
        self.assertEqual("Bash", hooks["PreToolUse"][0]["matcher"])
        for event, script in (("PreToolUse", "guard-merge.py"), ("Stop", "stop-visual-check.py"), ("SubagentStart", "subagent-context.py")):
            handler = hooks[event][0]["hooks"][0]
            self.assertEqual(["${CLAUDE_PLUGIN_ROOT}/scripts/" + script], handler["args"])
            self.assertTrue((SCRIPTS / script).is_file())
            self.assertLessEqual(handler["timeout"], 15)


if __name__ == "__main__":
    unittest.main()
