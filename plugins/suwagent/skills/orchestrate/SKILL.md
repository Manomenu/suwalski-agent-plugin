---
name: orchestrate
description: Run a large task as an orchestrator. The session's own expensive model keeps planning, decisions, integration and final review, and hands token-heavy work (repository scans, docs extraction, test runs, log reduction, bounded code edits) to cheaper parallel subagents with precise hand-off packets. Use for big, parallelizable work where the main model would otherwise spend most of its tokens reading and running things. Start it only when the user explicitly asks for it (by name or by plain words), never on your own initiative.
argument-hint: "[the task to run as an orchestrator]"
---

# Orchestrate

Spend the expensive model on judgment, and cheaper subagents on volume. The main model
decides what to do, splits the work, checks the evidence and integrates. Subagents read,
search, run and make bounded edits, then report back compactly.

Task: $ARGUMENTS

## 1. Split the work

- **Keep with the main model**: understanding the goal, architecture and trade-offs,
  resolving ambiguity, choosing between conflicting findings, integrating changes, and the
  final review.
- **Delegate**: broad repository scans and inventories, extracting facts from long docs,
  running test suites and browser checks, reducing logs, clustering test failures, and
  bounded edits in files no other agent touches.
- **Don't delegate** the immediate blocker your next step depends on. Do it yourself.

## 2. Pick the model per slice

Use the Agent tool's `model` option and choose the cheapest model that does the slice well. A
cheaper model pays off where the work is reading or running and the result is easy to check
(search, inventories, docs extraction, log reduction, test runs); bounded edits and tests usually
need a mid model; a slice that needs design judgment stays in the main session. When a cheap
slice comes back wrong or thin, give the next one a stronger model instead of more instructions.

## 3. Write hand-off packets

Each subagent starts cold, so its brief stands alone: the repository path, the goal, the scope and what is out
of it, how the result is verified, and what the main model must decide. Its standing rules (scope, when to stop, how
to report) reach it through the hook (`${CLAUDE_PLUGIN_ROOT}/hooks/context/worker.md`); don't restate them.

## 4. Run in waves

- Run as many subagents in parallel as the work splits into, within the user's number when they
  set one; the real limit is the plan's usage, which `limit-guard` reads.
- Never let two agents edit the same files at once. Give editing agents disjoint files, or
  `isolation: "worktree"`.

## 5. Review before you believe

Treat subagent reports as leads, not verdicts: check a finding yourself only when much is built
on it or two subagents disagree. The finished change is checked once, by the project's gate and
ship flow.

## Finish

Report like any task under the working agreement. Mention in one line how the work was split: how many subagents, on which models.
