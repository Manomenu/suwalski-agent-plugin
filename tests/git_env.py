"""Git gives a hook its repository in GIT_DIR and friends (always so in a linked worktree). A test that makes its own
temporary repository would then read the real one, so the tests that run git drop those variables first."""
import os
import subprocess

for name in subprocess.run(["git", "rev-parse", "--local-env-vars"], capture_output=True, text=True).stdout.split():
    os.environ.pop(name, None)
