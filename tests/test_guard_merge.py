"""guard-merge.py asks the user before a merge into the main branch that skips the owner's yes or a force-push, and lets
everything else pass, auto-merge of a pull request included: the owner said yes to its PR proof in the conversation."""
import git_env  # noqa: F401  (drops a hook's GIT_DIR before any test runs git)
import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "plugins" / "suwagent" / "scripts" / "guard-merge.py"
spec = importlib.util.spec_from_file_location("guard_merge", SCRIPT)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


def asks(command, branch="feature/x"):
    return guard.decide(command, "/tmp", lambda cwd: branch) is not None


class WhatAsks(unittest.TestCase):
    def test_merging_a_pull_or_merge_request_at_once_asks(self):
        for command in ("gh pr merge 12 --squash", "gh -R o/r pr merge 3", "glab mr merge 4", "gh pr merge --disable-auto 3"):
            with self.subTest(command=command):
                self.assertTrue(asks(command))

    def test_turning_auto_merge_on_does_not_ask_a_second_time(self):
        for command in ("gh pr merge 71 --auto --merge", "cd app && gh pr merge --auto",
                        "git push -u origin feature/x 2>&1 | tail -1 && gh pr merge 71 --auto --merge 2>&1 | tail -1"):
            with self.subTest(command=command):
                self.assertFalse(asks(command))

    def test_auto_merge_does_not_hide_a_dangerous_command_beside_it(self):
        self.assertTrue(asks("gh pr merge 7 --auto && git push --force origin feature/x"))
        self.assertTrue(asks("gh pr merge 7 --auto; gh pr merge 8"))
        self.assertTrue(asks("bash -c 'gh pr merge 7 --auto' && git push origin main"))

    def test_git_merge_asks_only_on_the_main_branch(self):
        self.assertTrue(asks("git merge feature/x", branch="master"))
        self.assertTrue(asks("git merge --no-ff feature/x", branch="main"))
        self.assertFalse(asks("git merge master", branch="feature/x"))
        self.assertFalse(asks("git merge --abort", branch="master"))

    def test_a_checkout_earlier_in_the_line_decides_the_branch(self):
        self.assertTrue(asks("git checkout master && git merge feature/x", branch="feature/x"))
        self.assertTrue(asks("git switch main; git merge feature/x", branch="feature/x"))
        self.assertFalse(asks("git checkout feature/y && git merge master", branch="master"))

    def test_push_to_the_main_branch_asks(self):
        for command in ("git push origin master", "git push origin main", "git push origin HEAD:main",
                        "git push origin feature/x:refs/heads/master", "git push origin :main", "git push --all"):
            with self.subTest(command=command):
                self.assertTrue(asks(command))
        self.assertTrue(asks("git push", branch="master"))
        self.assertTrue(asks("git push origin HEAD", branch="main"))

    def test_push_of_a_feature_branch_passes(self):
        for command in ("git push origin feature/x", "git push -u origin feature/x", "git push", "git push origin HEAD",
                        "git push origin feature/main-menu", "git push origin mainline"):
            with self.subTest(command=command):
                self.assertFalse(asks(command))

    def test_force_push_asks_in_every_spelling(self):
        for command in ("git push --force origin feature/x", "git push -f origin feature/x",
                        "git push --force-with-lease origin feature/x", "git push --force-with-lease=feature/x origin feature/x",
                        "git push -uf origin feature/x", "git push origin +feature/x", "git push --force-if-includes"):
            with self.subTest(command=command):
                self.assertTrue(asks(command))

    def test_reads_and_other_commands_pass(self):
        for command in ("git log --oneline -15", "git status", "git diff master...HEAD", "gh pr view 12", "gh pr checks --watch",
                        "gh pr create --fill", "glab mr view 4", "git pull", "git fetch origin", "ls", "git commit -m 'merge things'"):
            with self.subTest(command=command):
                self.assertFalse(asks(command, branch="master"))


class Parsing(unittest.TestCase):
    def test_quoting_does_not_hide_or_invent_a_command(self):
        self.assertFalse(asks('echo "gh pr merge 1" && git status'))
        self.assertFalse(asks("git commit -m 'git push --force; gh pr merge'"))
        self.assertTrue(asks("git 'push' '--force' origin feature/x"))
        self.assertTrue(asks('bash -c "glab mr merge 4"'))

    def test_chains_and_several_commands_in_one_line(self):
        self.assertTrue(asks("cd repo && git add . && git commit -m x && git push origin feature/x --force"))
        self.assertTrue(asks("git status; gh pr merge 5\ngit log"))
        self.assertTrue(asks("git fetch || git push origin main"))
        self.assertTrue(asks("(cd repo && gh pr merge 7)"))
        self.assertFalse(asks("cd repo && git add . && git commit -m x && git push origin feature/x"))

    def test_redirections_keep_the_command_whole(self):
        self.assertTrue(asks("git push 2>&1 origin main"))
        self.assertTrue(asks("git push --force origin feature/x &> /dev/null"))

    def test_environment_prefix_and_git_options(self):
        self.assertTrue(asks("GIT_SSH_COMMAND=ssh git push -f origin feature/x"))
        self.assertTrue(asks("git -C repo -c core.editor=true push --force"))

    def test_heredoc_text_is_not_a_command(self):
        self.assertFalse(asks("cat > notes.md <<'EOF'\ngh pr merge 1\ngit push --force\nEOF\ngit status"))

    def test_an_unparsable_line_still_asks_for_the_clear_cases_and_never_raises(self):
        self.assertTrue(asks('echo "oops; gh pr merge 3'))
        self.assertFalse(asks("echo 'oops; git status"))


class AutoMergeIsWatched(unittest.TestCase):
    def test_turning_auto_merge_on_names_the_watch_of_that_pull_request(self):
        repo = SCRIPT.parent
        line = guard.watch_line(f"cd {repo} && gh -R o/r pr merge 17 --auto --merge --body 'a b'", "/tmp", lambda cwd: "f")
        self.assertTrue(line.startswith(f"cd {repo} && python3 "), line)
        self.assertTrue(line.endswith("merge-watch.py 17 -R o/r"), line)
        self.assertTrue(guard.watch_line("gh pr merge --auto", "/tmp", lambda cwd: "f").endswith("merge-watch.py"))
        self.assertTrue(guard.watch_line("gh pr merge 9 --auto && git push -f", "/tmp", lambda cwd: "f").endswith("py 9"))

    def test_a_merge_without_auto_or_turning_it_off_names_no_watch(self):
        for command in ("gh pr merge 3 --squash", "gh pr merge --disable-auto 3", "glab mr merge 4 --auto", "git status"):
            with self.subTest(command=command):
                self.assertFalse(guard.watch_line(command, "/tmp", lambda cwd: "f"))


class AsHook(unittest.TestCase):
    def run_hook(self, payload, raw=None):
        run = subprocess.run([sys.executable, str(SCRIPT)], input=raw if raw is not None else json.dumps(payload),
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(0, run.returncode, run.stderr)
        return run.stdout

    def test_asks_with_the_documented_output_shape(self):
        out = json.loads(self.run_hook({"tool_name": "Bash", "cwd": "/tmp", "tool_input": {"command": "gh pr merge 12 --squash"}}))
        decision = out["hookSpecificOutput"]
        self.assertEqual("PreToolUse", decision["hookEventName"])
        self.assertEqual("ask", decision["permissionDecision"])
        self.assertIn("owner approves every force-push", decision["permissionDecisionReason"])

    def test_turning_auto_merge_on_only_tells_the_agent_to_start_the_watch(self):
        out = json.loads(self.run_hook({"tool_name": "Bash", "cwd": "/tmp", "tool_input": {"command": "gh pr merge 12 --auto"}}))
        decision = out["hookSpecificOutput"]
        self.assertNotIn("permissionDecision", decision)
        self.assertIn("run_in_background", decision["additionalContext"])
        self.assertIn("merge-watch.py 12", decision["additionalContext"])
        plain = json.loads(self.run_hook({"tool_name": "Bash", "cwd": "/tmp", "tool_input": {"command": "gh pr merge 12"}}))
        self.assertNotIn("additionalContext", plain["hookSpecificOutput"])

    def test_silent_for_a_read_another_tool_and_garbage(self):
        self.assertEqual("", self.run_hook({"tool_name": "Bash", "cwd": "/tmp", "tool_input": {"command": "git log"}}))
        self.assertEqual("", self.run_hook({"tool_name": "Read", "tool_input": {"command": "gh pr merge 1"}}))
        self.assertEqual("", self.run_hook(None, raw="not json"))

    def test_the_real_branch_of_a_repository_is_read(self):
        import tempfile
        root = tempfile.mkdtemp(prefix="guard-merge-")
        subprocess.run(["git", "init", "-q", "-b", "master", root], check=True)
        out = self.run_hook({"tool_name": "Bash", "cwd": root, "tool_input": {"command": "git merge feature/x"}})
        self.assertEqual("ask", json.loads(out)["hookSpecificOutput"]["permissionDecision"])
        subprocess.run(["git", "-C", root, "checkout", "-q", "-b", "feature/y"], check=True)
        self.assertEqual("", self.run_hook({"tool_name": "Bash", "cwd": root, "tool_input": {"command": "git merge master"}}))


if __name__ == "__main__":
    unittest.main()
