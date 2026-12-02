#!/usr/bin/env python3
"""PreToolUse hook for Bash: a merge into the main branch and a force-push need the user's yes.

Reads the hook input JSON on stdin. When the command merges into master/main or force-pushes, prints the
permission decision "ask" (Claude Code shows the reason and asks the user); otherwise prints nothing and
exits 0, so the normal permission flow applies. It never denies and never fails the tool call: any error
in this script ends in exit 0 with no output.
"""
import json
import os
import re
import subprocess
import sys

MAIN = ("master", "main")
REASON = "The owner approves every merge into the main branch and every force-push; ask them first."
WRAPPERS = {"sudo", "command", "time", "nohup", "exec", "env", "nice", "builtin"}
SHELLS = {"bash", "sh", "zsh", "dash"}
PUSH_VALUE_OPTIONS = {"-o", "--push-option", "--repo", "--receive-pack", "--exec"}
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


def scan(commands, cwd, branch_of, depth=0):
    """Return the reason to ask for the first dangerous command, else None. `cwd` and the branch follow `cd`,
    `git -C` and `git checkout/switch` earlier in the line."""
    state = {"cwd": cwd, "branch": None}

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
                if found:
                    return found
        elif head in ("gh", "glab"):
            rest = words[1:7]
            if any(rest[k:k + 2] in (["pr", "merge"], ["mr", "merge"]) for k in range(len(rest))):
                return "merge"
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
                    return found
            elif sub == "merge":
                if current in MAIN and not any(a in ("--abort", "--quit", "--continue") for a in args):
                    return "merge into the main branch"
            elif sub in ("checkout", "switch") and cwd_here == state["cwd"]:
                names = [a for a in args[:args.index("--")] if not a.startswith("-")] if "--" in args else \
                    [a for a in args if not a.startswith("-")]
                if names and names[0] != ".":
                    state["branch"] = names[0]
    return None


def decide(command, cwd, branch_of=current_branch):
    """The reason to ask for `command`, or None to let it pass."""
    try:
        commands = split_commands(drop_heredoc_bodies(command))
    except ValueError:
        # Could not parse it: fall back to the plain text, still asking only for the clear cases.
        if re.search(r"\b(gh\s+pr\s+merge|glab\s+mr\s+merge)\b", command):
            return "merge"
        if re.search(r"\bgit\b.*\bpush\b.*(--force|\s-f\b)", command):
            return "force-push"
        return None
    return scan(commands, cwd, branch_of)


def main():
    try:
        data = json.load(sys.stdin)
        if data.get("tool_name") != "Bash":
            return
        command = (data.get("tool_input") or {}).get("command") or ""
        why = decide(command, data.get("cwd") or os.getcwd())
        if why:
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask",
                                                     "permissionDecisionReason": REASON}}))
    except Exception:
        pass


if __name__ == "__main__":
    main()
