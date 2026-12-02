#!/usr/bin/env python3
"""Stop hook: a visual page that fails `vdoc.py check` does not end the turn.

Finds the pages docs/visual/<kind>/*.html that are new or changed in the working tree (git status; pages of
the gitignored kinds count when they were written in the last two hours), runs `vdoc.py check` on each and,
when one fails, prints {"decision": "block", "reason": ...} so Claude keeps working and fixes it.

It does nothing when `stop_hook_active` is true (the turn already continued because of a stop hook), outside a
git repository, or when no such page changed. It stays within a few seconds and never fails the turn itself:
any error in this script ends in exit 0 with no output.
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

VDOC = Path(__file__).resolve().parent / "vdoc.py"
PAGE_RE = re.compile(r"^docs/visual/(?:spec|plan|recap|guardrails|review|proof)/[^/]+\.html$")
BUDGET = 8.0          # seconds for the whole hook
MAX_PAGES = 8
RECENT = 2 * 3600     # seconds: an ignored page counts as changed when it is this fresh
MAX_REASON = 3000


def git(root, *args, timeout=3):
    out = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=timeout)
    return out.stdout if out.returncode == 0 else None


def changed_pages(root):
    """Relative paths of pages that are untracked, added or modified, or ignored but written recently."""
    status = git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--ignored", "--", "docs/visual")
    if not status:
        return []
    pages, entries, now = [], status.split("\0"), time.time()
    i = 0
    while i < len(entries):
        entry = entries[i]
        i += 1
        if len(entry) < 4:
            continue
        code, path = entry[:2], entry[3:]
        if code[0] in "RC":
            i += 1  # the next entry is the old path
        if not PAGE_RE.match(path) or "D" in code:
            continue
        if code == "!!" and now - (Path(root) / path).stat().st_mtime > RECENT:
            continue
        pages.append(path)
    return sorted(pages)[:MAX_PAGES]


def check(root, page, timeout):
    """The ERROR lines of `vdoc.py check`, or [] when the page is fine."""
    run = subprocess.run([sys.executable, str(VDOC), "check", page], cwd=root, capture_output=True, text=True,
                         encoding="utf-8", timeout=timeout)
    if run.returncode == 0:
        return []
    lines = [line for line in run.stdout.splitlines() if line.startswith("ERROR")]
    return lines or [run.stderr.strip() or run.stdout.strip() or "vdoc.py check failed"]


def main():
    try:
        data = json.load(sys.stdin)
        if data.get("stop_hook_active"):
            return
        started = time.monotonic()
        top = git(data.get("cwd") or os.getcwd(), "rev-parse", "--show-toplevel")
        if not top:
            return
        root = top.strip()
        failures = {}
        for page in changed_pages(root):
            left = BUDGET - (time.monotonic() - started)
            if left < 1:
                break
            problems = check(root, page, left)
            if problems:
                failures[page] = problems
        if not failures:
            return
        parts = ["A visual page you wrote or changed fails its check, so the turn is not finished."]
        for page, problems in failures.items():
            parts.append(page)
            parts.extend(f"  {p}" for p in problems)
        parts.append(f'Fix: edit only the content area of each page, then run `python3 "{VDOC}" check <page>` '
                     "until it prints OK, and publish the page again if it was published.")
        print(json.dumps({"decision": "block", "reason": "\n".join(parts)[:MAX_REASON]}))
    except Exception:
        pass


if __name__ == "__main__":
    main()
