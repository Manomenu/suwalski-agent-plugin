"""merge-watch.py keeps a pull request with auto-merge on until GitHub merged it, and ends early, with the fix, when
GitHub will not merge it: a conflict, a red check, auto-merge turned off, or nothing running at all."""
import contextlib
import importlib.util
import io
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "plugins" / "suwagent" / "scripts" / "merge-watch.py"
spec = importlib.util.spec_from_file_location("merge_watch", SCRIPT)
mw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mw)

AUTO = {"mergeMethod": "MERGE"}
RUNNING = [{"__typename": "CheckRun", "name": "gate", "status": "IN_PROGRESS", "conclusion": ""}]
GREEN = [{"__typename": "CheckRun", "name": "gate", "status": "COMPLETED", "conclusion": "SUCCESS"},
         {"__typename": "StatusContext", "context": "stack", "state": "SUCCESS"}]


def pr(**kw):
    base = {"state": "OPEN", "isDraft": False, "mergeStateStatus": "BLOCKED", "autoMergeRequest": AUTO,
            "statusCheckRollup": RUNNING, "headRefOid": "a1", "url": "https://github.com/o/r/pull/1"}
    return {**base, **kw}


def run(*looks, stall=600, give_up=3600):
    """Feed the watch these looks at the pull request, one per poll of 30 s; the last repeats."""
    looks, clock, updates, said = list(looks), [0.0], [], []

    def view():
        return looks.pop(0) if len(looks) > 1 else looks[0]

    def sleep(seconds):
        clock[0] += seconds

    code, line = mw.watch(view, lambda: updates.append(clock[0]), sleep, lambda: clock[0], 30, stall, give_up, said.append)
    return code, line, updates, clock[0]


class EndsOnlyWhenMergedOrStuck(unittest.TestCase):
    def test_waits_through_running_checks_and_ends_when_merged(self):
        code, line, _, waited = run(pr(), pr(), pr(statusCheckRollup=GREEN, mergeStateStatus="CLEAN"), pr(state="MERGED"))
        self.assertEqual(0, code)
        self.assertIn("merged", line)
        self.assertEqual(90, waited)

    def test_a_conflict_ends_the_watch_with_the_fix(self):
        code, line, _, _ = run(pr(), pr(mergeStateStatus="DIRTY", statusCheckRollup=[]))
        self.assertEqual(2, code)
        self.assertIn("Merge the base into the branch", line)

    def test_a_red_check_ends_the_watch_with_its_name(self):
        red = [{"__typename": "CheckRun", "name": "gate/stack", "status": "COMPLETED", "conclusion": "FAILURE"}]
        code, line, _, _ = run(pr(), pr(statusCheckRollup=red))
        self.assertEqual(3, code)
        self.assertIn("gate/stack", line)
        code, _, _, _ = run(pr(statusCheckRollup=[{"__typename": "StatusContext", "context": "ci", "state": "ERROR"}]))
        self.assertEqual(3, code)

    def test_auto_merge_turned_off_or_a_closed_pull_request_ends_the_watch(self):
        self.assertEqual(4, run(pr(autoMergeRequest=None))[0])
        self.assertEqual(1, run(pr(state="CLOSED"))[0])
        self.assertEqual(1, run(pr(isDraft=True))[0])

    def test_green_but_not_merging_ends_after_the_stall_time_not_before(self):
        code, line, _, waited = run(pr(statusCheckRollup=GREEN, mergeStateStatus="BLOCKED"), stall=600)
        self.assertEqual(5, code)
        self.assertIn("BLOCKED", line)
        self.assertGreaterEqual(waited, 600)
        self.assertLess(waited, 660)

    def test_long_running_checks_end_only_when_the_watch_gives_up(self):
        code, line, _, waited = run(pr(), give_up=1200)
        self.assertEqual(6, code)
        self.assertIn("Tell the owner", line)
        self.assertEqual(1200, waited)

    def test_a_branch_behind_its_base_is_updated_once_per_head(self):
        behind = pr(mergeStateStatus="BEHIND", statusCheckRollup=GREEN)
        _, _, updates, _ = run(behind, behind, pr(headRefOid="b2"), pr(state="MERGED"))
        self.assertEqual(1, len(updates))


class AsCommand(unittest.TestCase):
    def test_help_names_every_way_it_ends(self):
        out = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True).stdout
        for code in range(8):
            self.assertIn(f"exit {code}", out)

    def test_a_failing_gh_ends_with_its_own_code(self):
        def failing(*args):
            raise mw.GhError("not signed in")
        real, mw.gh = mw.gh, failing
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(7, mw.main(["5"]))
            self.assertIn("not signed in", out.getvalue())
        finally:
            mw.gh = real


if __name__ == "__main__":
    unittest.main()
