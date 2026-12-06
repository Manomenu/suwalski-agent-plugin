#!/usr/bin/env python3
"""Watch a pull request whose auto-merge is on until GitHub has merged it, and stop early, loudly, when it will not.

usage: merge-watch.py [<pr>] [-R owner/repo] [--every SECONDS] [--stall MINUTES] [--give-up MINUTES]

<pr> is what `gh pr merge` took: a number, a URL or a branch; none means the current branch's pull request.
Start it in the background right after `gh pr merge --auto`. It polls `gh pr view` and ends with one line:

  exit 0  merged
  exit 1  closed without a merge, or a draft
  exit 2  conflict with the base branch: merge the base in, resolve, push, start the watch again
  exit 3  a check failed: fix it, push, start the watch again
  exit 4  auto-merge was turned off: turn it on again, or say why not
  exit 5  nothing runs and GitHub does not merge: something other than the checks holds it
  exit 6  still not merged when the watch gave up
  exit 7  gh failed

A branch that is only behind its base is updated with `gh pr update-branch` and the watch goes on.
"""
import argparse
import json
import subprocess
import sys
import time

FIELDS = "state,isDraft,mergeStateStatus,autoMergeRequest,statusCheckRollup,headRefOid,url"
FAILED = {"FAILURE", "ERROR", "CANCELLED", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE"}
PENDING = {"PENDING", "EXPECTED", "QUEUED", "IN_PROGRESS", "WAITING", "REQUESTED"}


class GhError(Exception):
    pass


def check_name(check):
    return check.get("name") or check.get("context") or "?"


def check_result(check):
    """FAILED, PENDING or DONE for one entry of statusCheckRollup (a CheckRun or a StatusContext)."""
    if check.get("__typename") == "StatusContext" or "state" in check:
        state = check.get("state") or ""
        return "FAILED" if state in FAILED else "PENDING" if state in PENDING else "DONE"
    if (check.get("status") or "") != "COMPLETED":
        return "PENDING"
    return "FAILED" if (check.get("conclusion") or "") in FAILED else "DONE"


def verdict(pr, quiet_since, now, stall_seconds):
    """What one look at the pull request says: (exit code, line) when the watch ends, else None.
    `quiet_since` is when the pull request was last seen with nothing running."""
    url = pr.get("url", "the pull request")
    if pr.get("state") == "MERGED":
        return 0, f"merged: {url}"
    if pr.get("state") == "CLOSED":
        return 1, f"closed without a merge: {url}. Say so; reopen it only if the owner wants it"
    if pr.get("isDraft"):
        return 1, f"a draft: {url}. Run `gh pr ready`, turn auto-merge on again and start the watch again"
    checks = pr.get("statusCheckRollup") or []
    failed = sorted({check_name(c) for c in checks if check_result(c) == "FAILED"})
    if failed:
        return 3, (f"check failed: {', '.join(failed)} on {url}. Read its log (`gh run view --log-failed`), fix it, push, "
                   "and start the watch again; auto-merge stays on")
    if pr.get("mergeStateStatus") == "DIRTY":
        return 2, (f"conflict with the base branch: {url}. Merge the base into the branch, resolve, run the gate, push, "
                   "and start the watch again; auto-merge stays on")
    if not pr.get("autoMergeRequest"):
        return 4, f"auto-merge is off: {url}. Turn it on again with `gh pr merge --auto`, or tell the owner why not"
    if quiet_since is not None and now - quiet_since >= stall_seconds:
        return 5, (f"nothing runs and GitHub does not merge ({pr.get('mergeStateStatus')}): {url}. Find what holds it "
                   "(`gh pr checks`, a required review, a ruleset, a required check that never started), fix it, "
                   "or ask the owner when only they can")
    return None


def watch(view, update_branch, sleep, now, every, stall_seconds, give_up_seconds, say=print):
    start, quiet_since, updated_for = now(), None, None
    while True:
        pr = view()
        running = any(check_result(c) == "PENDING" for c in pr.get("statusCheckRollup") or [])
        if pr.get("mergeStateStatus") == "BEHIND" and pr.get("headRefOid") != updated_for:
            update_branch()
            updated_for = pr.get("headRefOid")
            say("behind its base: updated the branch on GitHub (`git pull` before the next local change)")
            running = True
        quiet_since = None if running or pr.get("mergeStateStatus") in ("UNKNOWN", None) else (quiet_since or now())
        ended = verdict(pr, quiet_since, now(), stall_seconds)
        if ended:
            return ended
        if now() - start >= give_up_seconds:
            return 6, (f"still not merged after {int(give_up_seconds // 60)} min ({pr.get('mergeStateStatus')}): "
                       f"{pr.get('url')}. Tell the owner what it waits on")
        sleep(every)


def gh(*args):
    out = subprocess.run(["gh", *args], capture_output=True, text=True)
    if out.returncode != 0:
        raise GhError(out.stderr.strip() or f"gh {' '.join(args)} failed")
    return out.stdout


def main(argv=None):
    p = argparse.ArgumentParser(prog="merge-watch.py", description=__doc__.split("\n\n", 1)[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("\n\n", 1)[1])
    p.add_argument("pr", nargs="?")
    p.add_argument("-R", "--repo")
    p.add_argument("--every", type=float, default=30)
    p.add_argument("--stall", type=float, default=10)
    p.add_argument("--give-up", type=float, default=180)
    a = p.parse_args(argv)
    target = ([a.pr] if a.pr else []) + (["-R", a.repo] if a.repo else [])
    try:
        code, line = watch(lambda: json.loads(gh("pr", "view", *target, "--json", FIELDS)),
                           lambda: gh("pr", "update-branch", *target), time.sleep, time.monotonic,
                           a.every, a.stall * 60, a.give_up * 60)
    except GhError as e:
        code, line = 7, f"gh failed: {e}. Fix the cause (sign-in, network, the pull request's name) and start the watch again"
    print(line)
    return code


if __name__ == "__main__":
    sys.exit(main())
