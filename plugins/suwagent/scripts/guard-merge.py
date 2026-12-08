#!/usr/bin/env python3
"""PreToolUse hook for Bash: a merge into the main branch that skips the owner's yes, and a force-push, ask the user.

Reads the hook input JSON on stdin. When the command merges into master/main by hand, merges a pull request at
once or force-pushes, prints the permission decision "ask" (Claude Code shows the reason and asks the user);
otherwise it prints no decision, so the normal permission flow applies. Turning auto-merge on
(`gh pr merge --auto`) is not asked here: the owner already said yes in the conversation, to the PR proof, and
only the permission flow sees the conversation; a prompt here would ask a second time. The answer then tells
the agent to start merge-watch.py in the background, so a pull request GitHub cannot merge does not wait
unseen. It never denies and never fails the tool call: any error in this script ends in exit 0 with no output.
"""
import json
import os
import re
import shlex
import subprocess
import sys

MAIN = ("master", "main")
WATCH_NOW = ("Auto-merge only waits; nothing tells anyone when GitHub cannot merge. Once this command has run, start "
             "the watch in the background (run_in_background) and keep the pull request until it says merged: {line}  "
             "It ends with one line: merged, or what stops the merge and the fix. Fix it yourself (merge the base in "
             "and resolve a conflict, fix a red check, push), start the watch again, and ask the owner only for what "
             "you cannot fix.")
REASON = ("The owner approves every force-push and every merge into the main branch outside a pull request; ask "
          "them first. A pull request merges with `gh pr merge --auto` once the owner agreed with its PR proof.")
WRAPPERS = {"sudo", "command", "time", "nohup", "exec", "env", "nice", "builtin"}
SHELLS = {"bash", "sh", "zsh", "dash"}
PUSH_VALUE_OPTIONS = {"-o", "--push-option", "--repo", "--receive-pack", "--exec"}
WATCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "merge-watch.py")
GH_VALUE_OPTIONS = {"-R", "--repo", "-t", "--subject", "-b", "--body", "-F", "--body-file", "--match-head-commit",
                    "-A", "--author-email"}
HEREDOC_RE = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][\w]*)\1")


def drop_heredoc_bodies(text):
    """The lines between `<<EOF` and `EOF` are data, not commands."""
    out, end = [], None
    for line in text.split("\n"):
        if end is not None:
            if line.strip() == end:
                end = None
            continue
        out.append(line)
        m = HEREDOC_RE.search(line)
        if m:
            end = m[2]
    return "\n".join(out)


def split_commands(text):
    """Split a shell line into simple commands, each a list of unquoted words. Handles quotes, backslashes,
    `;`, `&&`, `||`, `|`, `&`, newlines, subshell parentheses and backticks; redirections such as 2>&1 stay in a word."""
    commands, words, word, has_word, quote = [], [], [], False, None
    i, n = 0, len(text)

    def end_word():
        nonlocal word, has_word
        if has_word:
            words.append("".join(word))
        word, has_word = [], False

    def end_command():
        nonlocal words
        end_word()
        if words:
            commands.append(words)
        words = []

    while i < n:
        c = text[i]
        if quote == "'":
            if c == "'":
                quote = None
            else:
                word.append(c)
        elif quote == '"':
            if c == '"':
                quote = None
            elif c == "\\" and i + 1 < n and text[i + 1] in '"\\$`':
                i += 1
                word.append(text[i])
            else:
                word.append(c)
        elif c == "\\" and i + 1 < n:
            i += 1
            if text[i] != "\n":
                word.append(text[i])
                has_word = True
        elif c in "'\"":
            quote, has_word = c, True
        elif c in " \t":
            end_word()
        elif c == "&" and ((word and word[-1] in "<>") or (i + 1 < n and text[i + 1] == ">")):
            word.append(c)
            has_word = True
        elif c in ";&|\n()`":
            end_command()
        else:
            word.append(c)
            has_word = True
        i += 1
    if quote is not None:
        raise ValueError("unbalanced quote")
    end_command()
    return commands


def current_branch(cwd):
    try:
        out = subprocess.run(["git", "-C", cwd, "symbolic-ref", "--short", "-q", "HEAD"], capture_output=True,
                             text=True, timeout=2)
        return out.stdout.strip() if out.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def ref_name(ref):
    ref = ref.lstrip("+")
    ref = ref.split(":", 1)[1] if ":" in ref else ref
    return ref[len("refs/heads/"):] if ref.startswith("refs/heads/") else ref


def push_problem(args, branch):
    """args are the words after `git push`. Returns the reason to ask, or None."""
    positional, force, i = [], False, 0
    while i < len(args):
        a = args[i]
        if a in PUSH_VALUE_OPTIONS:
            i += 1
        elif a in ("--all", "--mirror"):
            return "push of every branch"
        elif a.startswith("--force"):
            force = True
        elif a.startswith("--"):
            pass
        elif re.fullmatch(r"-[A-Za-z0-9]+", a):
            force = force or "f" in a
        elif a.startswith("-"):
            pass
        else:
            positional.append(a)
        i += 1
    refspecs = positional[1:]
    if any(r.startswith("+") for r in refspecs):
        force = True
    if force:
        return "force-push"
    if not refspecs:
        return "push to the main branch" if branch in MAIN else None
    for r in refspecs:
        target = ref_name(r)
        if target == "HEAD":
            target = branch
        if target in MAIN:
            return "push to the main branch"
    return None


def auto_merge_watch(before, args, cwd):
    """`before` are gh's words before `pr merge`, `args` the words after it. When they turn auto-merge on, the
    shell line that watches the pull request until it is merged; else None."""
    if "--auto" not in args or "--disable-auto" in args:
        return None
    repo, positional, words, i = [], [], before + args, 0
    while i < len(words):
        if words[i] in GH_VALUE_OPTIONS and i + 1 < len(words):
            if words[i] in ("-R", "--repo"):
                repo = ["-R", words[i + 1]]
            i += 1
        elif i >= len(before) and not words[i].startswith("-"):
            positional.append(words[i])
        i += 1
    return " ".join(["cd", shlex.quote(cwd), "&&", "python3", shlex.quote(WATCH),
                     *map(shlex.quote, positional[:1] + repo)])


def scan(commands, cwd, branch_of, depth=0):
    """Return (the reason to ask for the first dangerous command or None, the watch line when the line turns
    auto-merge on), or None when neither. `cwd` and the branch follow `cd`, `git -C` and `git checkout/switch`
    earlier in the line."""
    state = {"cwd": cwd, "branch": None}
    watch = None

    def branch():
        if state["branch"] is None:
            state["branch"] = branch_of(state["cwd"])
        return state["branch"]

    for words in commands:
        words = list(words)
        while words and (re.fullmatch(r"[A-Za-z_]\w*=.*", words[0]) or words[0] in WRAPPERS):
            words.pop(0)
        if not words:
            continue
        head = os.path.basename(words[0])
        if head == "cd" and len(words) > 1:
            target = os.path.join(state["cwd"], os.path.expanduser(words[1]))
            if os.path.isdir(target):
                state["cwd"], state["branch"] = os.path.normpath(target), None
        elif head in SHELLS and "-c" in words and depth < 3:
            idx = words.index("-c")
            if idx + 1 < len(words):
                found = scan(split_commands(drop_heredoc_bodies(words[idx + 1])), state["cwd"], branch_of, depth + 1)
                if found and found[0]:
                    return found[0], watch or found[1]
                watch = watch or (found and found[1])
        elif head in ("gh", "glab"):
            rest = words[1:]
            for k in range(min(len(rest), 6)):
                if rest[k:k + 2] == ["pr", "merge"] and head == "gh":
                    line = auto_merge_watch(rest[:k], rest[k + 2:], state["cwd"])
                    if not line:
                        return "merge", watch
                    watch = watch or line
                    break
                if rest[k:k + 2] in (["pr", "merge"], ["mr", "merge"]):
                    return "merge", watch
        elif head == "git":
            rest, cwd_here = words[1:], state["cwd"]
            while rest and rest[0].startswith("-"):
                opt = rest.pop(0)
                if opt in ("-C", "-c", "--git-dir", "--work-tree", "--namespace") and rest:
                    value = rest.pop(0)
                    if opt == "-C":
                        cwd_here = os.path.normpath(os.path.join(cwd_here, value))
            if not rest:
                continue
            sub, args = rest[0], rest[1:]
            current = branch() if cwd_here == state["cwd"] else branch_of(cwd_here)
            if sub == "push":
                found = push_problem(args, current)
                if found:
                    return found, watch
            elif sub == "merge":
                if current in MAIN and not any(a in ("--abort", "--quit", "--continue") for a in args):
                    return "merge into the main branch", watch
            elif sub in ("checkout", "switch") and cwd_here == state["cwd"]:
                names = [a for a in args[:args.index("--")] if not a.startswith("-")] if "--" in args else \
                    [a for a in args if not a.startswith("-")]
                if names and names[0] != ".":
                    state["branch"] = names[0]
    return (None, watch) if watch else None


def judge(command, cwd, branch_of=current_branch):
    """(the reason to ask for `command`, the watch line when it turns auto-merge on), or None to let it pass."""
    try:
        commands = split_commands(drop_heredoc_bodies(command))
    except ValueError:
        # Could not parse it: fall back to the plain text, still asking only for the clear cases.
        if re.search(r"\b(gh\s+pr\s+merge|glab\s+mr\s+merge)\b", command):
            return "merge", None
        if re.search(r"\bgit\b.*\bpush\b.*(--force|\s-f\b)", command):
            return "force-push", None
        return None
    return scan(commands, cwd, branch_of)


def decide(command, cwd, branch_of=current_branch):
    """The reason to ask for `command`, or None to let it pass."""
    found = judge(command, cwd, branch_of)
    return found and found[0]


def watch_line(command, cwd, branch_of=current_branch):
    """The shell line that watches the pull request `command` turns auto-merge on for, or None."""
    found = judge(command, cwd, branch_of)
    return found and found[1]


def main():
    try:
        data = json.load(sys.stdin)
        if data.get("tool_name") != "Bash":
            return
        command = (data.get("tool_input") or {}).get("command") or ""
        found = judge(command, data.get("cwd") or os.getcwd())
        if found:
            output = {"hookEventName": "PreToolUse"}
            if found[0]:
                output.update(permissionDecision="ask", permissionDecisionReason=REASON)
            if found[1]:
                output["additionalContext"] = WATCH_NOW.format(line=found[1])
            print(json.dumps({"hookSpecificOutput": output}))
    except Exception:
        pass


if __name__ == "__main__":
    main()
