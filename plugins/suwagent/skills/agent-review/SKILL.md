---
name: agent-review
description: Review a finished change at diff level by a separate reviewer agent that did not write it: bugs, edge cases, duplicated logic, needless complexity, security slips, tests that would stay green if the behaviour broke, and scope beyond the spec. Findings come back in chat, blockers first. It never re-judges the spec or the concept: that is the human's job on the spec.
when_to_use: A change is ready for review and the human will not read the diff; or the user says "agent-review", "zrób review diffu", "niech agent przejrzy kod", "review kodu".
argument-hint: "[branch | base...head | MR number | empty for the working tree]"
---

# Agent review

The human reads the spec and the PR proof; this review reads the diff and its tests for them. It
has one job, the code, and it is done by a reviewer that did not write the code.

What to review: $ARGUMENTS (if empty, the current branch against its base, or the working
tree when the branch has no commits of its own).

## Rules

- **A separate reviewer.** Start the agent `suwagent:reviewer` (the Agent tool, `subagent_type`
  `suwagent:reviewer`, no `model`: the agent file sets it) with the
  branch, merge request or range to read, the spec's slug and the path of the engineering rules,
  `${CLAUDE_PLUGIN_ROOT}/hooks/context/engineering.md`. Its rules (diff level only, evidence,
  severities, the tests of the touched criteria) are in `agents/reviewer.md`; do not restate them
  to it. This session never reviews the change it wrote. If this session wrote nothing of the
  change, it may review directly, and says so.
- **A kind, when the caller gives a list.** When the caller passes a list of kinds of mistake with their
  meanings (a project's gate may keep one, so its dashboard can count mistakes by kind), hand it to the
  reviewer word for word, and keep each finding's `kind` in what comes back. Without a list, findings have no kind.
- **Guard candidates.** A finding whose `guard` (defined in `agents/reviewer.md`) is not `none` is a
  guard candidate; the owner decides which become rules (method.md, section 5).
- **A mistake that got past the review is kept.** When a bug is traced to a pull request this review had passed, add one
  row to `docs/review-cases.md` of the repository with the bug (created with the first row): the pull request, the commit
  the reviewer read (the description may name it; else the last commit before the review's fixes) and what it should have
  reported. That is the reviewer's test set. It is run only when `agents/reviewer.md` or its model changes, by whoever
  changes it, in each repository of the owner that has the file and is at hand: every case once with the old file's text and once with the new,
  each given to an agent as its whole brief, compared by how many mistakes each finds.
- **No page.** A review is valid for one merge request only, so it stays in the conversation.

## What comes back

A short list in chat, from the reviewer's report, blockers first, then should-fix, then nits:

- one line per finding: severity, its kind when a list was given, `file:line`, what is wrong, how it was
  proven (`ran`, `read` or `guess`), and the guard;
- one line on whether the diff stays inside the spec, naming what it does beyond it;
- the count of guard candidates.

The caller fixes what it chooses; a finding it does not fix goes into the `remaining` part of the PR proof
(`/suwagent:pr-proof`).
