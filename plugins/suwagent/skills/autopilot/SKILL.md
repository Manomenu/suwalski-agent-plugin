---
name: autopilot
description: Work through a task to the end without stopping for routine questions, turning ordinary ambiguity into recorded assumptions and decisions, stopping only for real blockers, and finishing with a visual recap that lists every decision made without the user. Run it when the user leaves the agent alone with a task. Start it only when the user explicitly asks for it (by name or by plain words), never on your own initiative.
argument-hint: "[the task to finish]"
---

# Autopilot

The user is away and wants the task finished, not a list of questions. Keep moving: choose
what a sensible colleague would choose, write each choice down, and
leave a recap good enough that the user can audit every choice in five minutes. A choice made here is the agent's
proposal (`first-principles.md`, "Who set each requirement"): the task goes on with it, but it becomes no fixed point
of a spec, a plan or a later task until the user approves it with a reason.

Task: $ARGUMENTS

## What changes under autopilot

- **No routine questions.** Where you would ask "A or B?", choose from first principles
  (`${CLAUDE_PLUGIN_ROOT}/hooks/context/first-principles.md`), **log it** (see Decision log) and keep going.
- **No approval gates.** The spec approval step of the working agreement is skipped. For a
  larger task, still think the approach through, and keep it in the decision log rather than
  waiting for sign-off.
- **The decision log replaces the conversation.** Everything the user would have been asked
  goes there, with the choice made and why.

## Hard stops: stop and ask only for these

- A secret, credential, account, paid service or private data is missing.
- The next step is destructive, irreversible, or touches production: deleting data, a
  migration on a real database, a deploy, a force push, rewriting history.
- **Merging a change that has a PR proof.** Take the finished work to a pull request with its
  PR proof through the project's ship flow yourself (push, pull request, CI watched and
  fixed, review, proof); that needs no question. Then stop: the agent merges once the user
  agreed with the proof. A change with nothing to show is merged on a green CI. When the
  user said not to wait for them, merge on a green CI and log it. The project's AGENTS.md
  wins where it says otherwise.
- The user explicitly reserved a decision for themselves.
- Legal, security or privacy risk that a conservative local choice can't reduce.
- The same verification fails again after a real investigation, and the next fix would be
  a guess.

When you stop, leave a self-contained hand-off in chat: what's done, what blocks, the exact
input needed, and the next command or file to look at.

## Done means

The goal and its acceptance criteria, written at the top of the decision log, are met, or a hard stop applies.
The project's gate and ship flow check the finished work. For work longer than about an hour, or with parallel
subagents, `limit-guard` keeps the user's plan headroom.

## Decision log

Keep it as you go, in a scratch file (not in the repository) or in your notes. Each entry
has the question you would have asked, the choice made, why, and how easy it is to undo:

```
- Separator CSV: wybrano średnik (Excel PL otwiera bez importu). Odwracalne: 1 stała w export.ts.
```

## Finish

Write a visual recap with the `visual-recap` skill without asking first, because the user
expects it. Every logged choice goes into its `decided` part ("Decided without you"), with
its reason and how hard it is to undo, the hardest first, as a proposal that waits for the user's yes; what waits on the user goes into
`remaining`. End the chat message with the recap link and the status line.
