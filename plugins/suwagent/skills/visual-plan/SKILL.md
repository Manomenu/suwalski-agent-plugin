---
name: visual-plan
description: Write a short visual overview of how the agent would approach something (the goal and what is fixed first, then the approach in a few steps with one before/after picture of what it is about, the choices made between options, and the questions still open) as an HTML page the user reads and comments on in the browser. Start it only when the user explicitly asks for a plan or an overview of the approach, by name or in plain words; never on your own initiative and never as a step of the usual work.
when_to_use: The user explicitly asks for a plan, "zaplanuj", "plan", "jak byś to zrobił", "pokaż podejście", or an overview of the approach before work starts.
argument-hint: "[what to plan]"
---

# Visual plan

An overview of **how** the agent would approach something, at the level of ideas, for the owner who
asked for one. It is not a gate: the usual work goes spec → build → PR proof without it.

## Read before writing

- `${CLAUDE_PLUGIN_ROOT}/shared/rules/light-text.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/linear-page.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/show-it.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/details-on-request.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/goal-first.md`
- `${CLAUDE_PLUGIN_ROOT}/hooks/context/first-principles.md`: how the approach is derived
- `${CLAUDE_PLUGIN_ROOT}/shared/authoring.md`: the page workflow (create, check, publish, register, hand off) and the review loop
- `${CLAUDE_PLUGIN_ROOT}/shared/kinds/plan.html`: the skeleton `vdoc.py new plan <slug>` starts the page
  from; its comments name the block files of `${CLAUDE_PLUGIN_ROOT}/shared/blocks/` that fit each part

Publishing mode: **${user_config.publish_mode}** (`artifact` or `local`; see authoring.md; if a placeholder shows, use `artifact`).

What to plan: $ARGUMENTS (if empty, what the conversation is about).

## The page

Create it with `vdoc.py new plan <slug>` (the slug of the spec of this work when there is one) and
replace the skeleton's placeholders. Read the real code first; change none while planning.

1. **Header**: the approach in one line as the title, and the state marks.
2. `goal`, titled "Cel i stałe": the goal, what is fixed and what was removed (`goal-first.md`).
3. `approach`: three to five steps as leads, built from the fixed points, and one before/after or
   sequence picture of what it is about.
4. `choices`: what was chosen between options and why not otherwise; each rejected option one line,
   the usual way among them when the approach departs from it.
5. `open` (optional): the questions that wait on the owner, as one form.
6. The last line: what can be asked for.

No file map, no code, no ordered steps with checks, no verification: those are the work itself.

## Hand-off

Follow the hand-off step in authoring.md. The owner's comments and answers change the page; the work
starts when the owner says so.
