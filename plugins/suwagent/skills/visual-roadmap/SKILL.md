---
name: visual-roadmap
description: Write or update the project's roadmap page: its goals in order, each an outcome for the user, never a task.
when_to_use: "mapa drogi", "roadmapa", "co dalej", "dokąd zmierzamy"; or a task reached a goal of the roadmap.
argument-hint: "[what to change: a goal reached, a new goal, a new order]"
---

# Visual roadmap

The goals of a project in the order the owner set, so anyone can see where it is heading, what is now and what is
next. Goals only: tasks run in parallel as far as they can and live in the project's threads, issues and pull
requests, and each new task must serve the goal we are at.

It is its own kind, not a plan: a plan is the approach to one task, asked for once and thrown away; a roadmap spans
the whole project, has no approach in it, is committed and lives as long as the project does.

## Read before writing

- `${CLAUDE_PLUGIN_ROOT}/shared/rules/light-text.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/linear-page.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/show-it.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/details-on-request.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/goal-first.md`
- `${CLAUDE_PLUGIN_ROOT}/hooks/context/first-principles.md`: how a goal is told from a means
- `${CLAUDE_PLUGIN_ROOT}/shared/authoring.md`: the page workflow (create, check, publish, register, hand off)
- `${CLAUDE_PLUGIN_ROOT}/shared/kinds/roadmap.html`: the skeleton `vdoc.py new roadmap roadmap` starts the page
  from; its comments name the block files of `${CLAUDE_PLUGIN_ROOT}/shared/blocks/` that fit each part

Publishing mode: **${user_config.publish_mode}** (`artifact` or `local`; see authoring.md; if a placeholder shows, use `artifact`).

What to change: $ARGUMENTS (if empty, write the roadmap from the conversation, or bring the existing one up to date).

## One page per project

One roadmap per repository, in `docs/visual/roadmap/`. When one exists, edit it in place and publish it to the same
artifact; never start a second. Git keeps its history: no changelog on the page.

## A goal

- **An outcome for the user**, in the words they would say once it holds ("Każdego ranka w kilka minut wiem, co się
  ruszyło"), never a means ("dodać przebieg co rano"). A milestone named by a task is turned into the outcome it serves,
  or it is no goal.
- **How the user knows it holds**, in one sentence ("Po czym poznasz: …"), with a number when one exists.
- **The order is the owner's decision.** Propose one from what each goal needs, and ask in `open` when two could swap.
- **One goal is now.** The later ideas are one unordered item; an idea moves up only when the owner orders it.

## The page

Create it with `vdoc.py new roadmap roadmap` and replace the skeleton's placeholders:

1. **Header**: where we are in one line as the title, the date it is as of, the state marks.
2. `goal`, titled "Dokąd i fakty": the destination and what the project stands on: checked facts and the owner's decisions with their reasons, never a choice without one (`goal-first.md`).
3. `road`, titled "Cele po kolei": one item per goal (`blocks/road.md`), each goal written once on the page.
4. `open` (optional): what would change the order.
5. The last line: what can be asked for.

`vdoc.py check` holds the order of the parts and of the goals, and refuses a road with no goal or more than one now.

## When a goal is reached

The change that reaches it also updates the page: the goal `done` with its month and only its `refs`, the next one
`now` with its "how far", the following one `next` only when the owner set it, the marks and the date current, the
same artifact republished. Say in one line which goal is reached and which is now.
