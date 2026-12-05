---
name: agent-review
description: Review a finished change at diff level as a separate reviewer, never as its author. A subagent with a clean context reads the diff of the branch, merge request or working tree together with the spec and the tests of the criteria it touches, and reports what is wrong in the code (bugs, unhandled edge cases, duplicated logic, needless complexity, security slips, tests that would stay green if the behaviour broke, and anything the diff does beyond the spec), each with file:line, a severity, how it was proven and the guard that would have caught it. The findings come back to the caller as a short list in chat, blockers first; what the caller does not fix goes into the PR proof's remaining part. It never re-judges the spec or the concept: that is the human's job on the spec.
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
  `suwagent:reviewer`; a different model from the author when one is available) with the
  branch, merge request or range to read, the spec's slug and the path of the engineering rules,
  `${CLAUDE_PLUGIN_ROOT}/hooks/context/engineering.md`. It has a clean context and no tool that
  edits files, so it cannot change the code: it reports. Its rules (diff level only, evidence,
  severities, the tests of the touched criteria) are in `agents/reviewer.md`; do not restate them
  to it. This session never reviews the change it wrote. If this session wrote nothing of the
  change, it may review directly, and says so.
- **Every finding has a `guard`**: the lowest check that would have caught it before review (a
  type, a lint rule, a test at the public boundary, a hook, a guard of the project's gate, or `none`).
  A finding whose guard is not `none` is a guard candidate; the owner decides which become rules
  (method.md, section 5). Check the guard the reviewer names exists as something that could be
  added, not as a wish.
- **No page.** A review is valid for one merge request only, so it stays in the conversation.

## What comes back

A short list in chat, from the reviewer's report, blockers first, then should-fix, then nits:

- one line per finding: severity, `file:line`, what is wrong, how it was proven (`ran`, `read` or
  `guess`), and the guard;
- one line on whether the diff stays inside the spec, naming what it does beyond it;
- the count of guard candidates.

When nothing is above `nit`, one line says so. The caller fixes what it chooses and runs the gate
once over all of the fixes; a finding it does not fix goes into the `remaining` part of the PR proof
(`/suwagent:pr-proof`).
