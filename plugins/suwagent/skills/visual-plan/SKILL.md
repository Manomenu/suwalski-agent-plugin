---
name: visual-plan
description: Write a visual implementation plan of HOW to build a change (approach and decisions, architecture diagram, file map, planned code shapes, ordered steps with checks, verification, risks, open questions) as an HTML page the user reviews and approves in the browser before any code is written. Use before implementing a larger or multi-file change, after a spec is approved, or when the user asks for a plan, "zaplanuj", "plan implementacji", or wants to turn an existing text plan into something reviewable.
when_to_use: The change touches several files, adds a feature, changes an API or data shape, or has more than one reasonable approach; or an approved spec for this work exists in docs/visual/spec/; or the user says "visual plan", "plan", "zaplanuj", "jak to zrobisz", "plan implementacji".
argument-hint: "[what to plan, or a path to a spec / a text plan]"
---

# Visual plan

A plan says **how** the change gets built, concretely enough that the user can approve it, or
redirect it, before any code exists. It builds on an approved spec when one exists.

## Read before writing

- `${CLAUDE_PLUGIN_ROOT}/shared/rules/light-text.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/linear-page.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/show-it.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/details-on-request.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/authoring.md`: the page workflow (create, check, publish, register, hand off), the review loop and the quality bar
- `${CLAUDE_PLUGIN_ROOT}/shared/components.md`: the block catalog

Publishing mode: **${user_config.publish_mode}** (`artifact` or `local`; see authoring.md; if a placeholder shows, use `artifact`).

What to plan: $ARGUMENTS (if empty, use the change being discussed in the conversation).

## Inputs

- **A spec.** Look in `docs/visual/spec/` for this work: the path in the arguments, the
  slug the conversation used, or the newest file whose slug matches. If one exists, read it,
  create the plan with the **same slug** (`vdoc.py new plan <slug>`), put the spec link from
  `vdoc.py links` in `doc-nav`, and plan to meet its acceptance criteria. Don't restate the
  spec; refer to it.
- **An existing text plan.** If one exists (pasted, a file, or a plan from plan mode), treat it
  as source material. Keep its facts and decisions, and rewrite it as a standalone plan
  document.
- **No spec, and the requirements are unclear.** Suggest `/suwagent:visual-spec` first, in one
  line. If the user wants the plan anyway, put the requirement gaps in Open questions.

## Rules

- **Read-only until approved.** Make no source changes while planning. The only file you
  write is the plan page. If the session is in plan mode, say that the page can be written
  once the user leaves plan mode, or present the plan through the normal plan-mode approval
  and offer the visual page right after.
- **Research first, and lead with reuse.** Read the real code. For each step, say what it
  reuses (existing functions, components, tables, helpers) before what it adds.
- **Decide the hard-to-reverse things explicitly**: data model, public IDs, API and wire
  formats, auth/ownership boundaries, migrations. Each gets a `callout decision` with its
  reason. Put alternatives you seriously weighed in `cols`, with the chosen one marked.
- **The smallest first cut.** State what's in, and what's deliberately deferred.
- **Steps keep the code working.** Order them so the build and the tests pass after each one.
  Each step names the files it touches and has a `done-when` check.
- **Verification exercises the real workflow**: the commands to run (tests, type check,
  build) and at least one end-to-end check that matches what a user does.

## Sections, in order

1. **Header**, `doc-kind` "Plan", status `draft`, with `Zakres`/scope (≈ files, steps) in the
   meta line, the title as the outcome (the approach in one line) and the state marks
   (`blocks/marks.md`), such as the open questions that wait on the owner.
2. `approach`: the key decisions (`callout decision`), the options weighed (`cols`), and the
   scope cut (in / deferred). The approach is derived as
   `${CLAUDE_PLUGIN_ROOT}/hooks/context/first-principles.md` says; the usual way is one of the
   options weighed, with the reason it won or lost.
3. `architecture`: a Mermaid diagram of the parts and how data or control moves after the
   change. Use a before/after pair in `cols` when the structure itself changes. A
   `sequenceDiagram` when the order of calls is the point. Skip it for changes with no
   structure to show.
4. `files`: a `files` map of every file to add, change or delete, each with a `why`.
5. `code`: only when the reader must agree on a contract: a new public signature, type,
   schema or config shape, as short `x-code` blocks (at most ~15 lines each) with notes.
   Otherwise leave it out. No implementations.
6. `steps`: an ordered `steps` list (usually 3-8). When the work is delivered as stacked MRs
   (`/suwagent:mr-chain`), add a `chain` section after it: the MR split as a `flow` and a table
   of index, branch, what it does and done-when.
7. `verification`: the exact commands and the manual/end-to-end check. If a spec exists, map
   its acceptance criteria to how each will be checked (a `checks` list or a table).
8. `risks`: real risks, each with a mitigation or rollback. Include migration and
   backward-compatibility concerns where data or callers exist.
9. `questions`: the single Open questions form, each question with a recommended answer.

## Hand-off

Follow the hand-off step in authoring.md, and name the areas the work will touch. Presenting
the plan is the approval request, so don't also ask "does this look good?". After approval
(status `approved`), implement it, re-reading the plan page before each major step. If the
work has to depart from the plan, update the page first and say so in chat. When the
implementation is done and verified, it goes to a pull request with its PR proof (`/suwagent:pr-proof`).
