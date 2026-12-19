---
name: visual-spec
description: Write a visual specification of WHAT to build and WHY (the goal and what is fixed, pictures of it at work, acceptance criteria grouped by situation, what is left out and why, open questions) as an HTML page the user reviews and approves in the browser, before any code. Use before a larger change, a new feature, or any change of behaviour whose requirements are not yet pinned down, and when the user asks for a spec, specification, requirements, "spisz wymagania" or "zrób specyfikację".
when_to_use: The user describes a feature or change in a few sentences and the details (edge cases, scope, UX, data) are still open; or the user says "visual spec", "spec", "specyfikacja", "wymagania", "co dokładnie ma robić".
argument-hint: "[what to specify]"
---

# Visual spec

A spec settles **what** the change does and **why**, so the user can approve it before anything
is built. It talks about users, inputs, outputs, states and limits, and names an endpoint, a field or a
format only where someone outside sees it (a public API, a file format). A sentence that would have to
change in a refactor that changes no behaviour does not belong in a spec: that is the test for every line.

A spec is a chain: the **goal** a user reaches in the product, what is **fixed** on the way (checked facts and
the owner's decisions with their reasons, never an inherited limit taken on trust), the **criteria** that prove the goal is reached within them, and the
end-to-end tests that prove the criteria. Each link follows from the one before it.

One **living spec per feature**, not one per task. A feature is one goal of a user with one owner
("discounts"), not a project, a repository, a screen or a layer (the interface, the API). A
criterion lives in one spec and is never repeated in another; if another must mention it, it names its id. When the spec of the feature already
exists, a task is a **delta** in it: criteria added, changed or dropped, edited in place, with
no changelog and no "changed from" notes; the chat message names the delta, git keeps the
history. A new spec is written only for a new feature.

**First, before writing anything:** read the living specs in `docs/visual/spec/` and send each criterion to one of:
a new spec, an existing spec, an edit or a removal of an existing criterion, or nowhere. Say
the routing in one or two lines of chat and go on, without waiting for a confirmation unless a
criterion would change or remove an existing promise. Then write exactly that: a page per new
spec, a delta in each existing spec, nothing for what went nowhere.

## Read before writing

- `${CLAUDE_PLUGIN_ROOT}/shared/rules/light-text.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/linear-page.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/show-it.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/details-on-request.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/goal-first.md`
- `${CLAUDE_PLUGIN_ROOT}/hooks/context/first-principles.md`: how the goal, the facts and the authors of requirements are found
- `${CLAUDE_PLUGIN_ROOT}/shared/authoring.md`: the page workflow (create, check, publish, register, hand off) and the review loop
- `${CLAUDE_PLUGIN_ROOT}/shared/kinds/spec.html`: the skeleton `vdoc.py new spec <slug>` starts the page
  from; its comments name the block files of `${CLAUDE_PLUGIN_ROOT}/shared/blocks/` that fit each part

Publishing mode: **${user_config.publish_mode}** (`artifact` or `local`; see authoring.md; if a placeholder shows, use `artifact`).

What to specify: $ARGUMENTS (if empty, use the change being discussed in the conversation).

## Rules

- **Read-only.** Make no source changes while specifying. The only files you write are the
  spec pages the routing names.
- **Research first.** Read the code involved so you know what the change departs from:
  today's behaviour, screens, data and limits. The paths and symbols you find stay off
  this page.
- **Describe what is settled, not what it replaces.** Every section says how the feature
  behaves once the spec holds, in the present tense, as if it had always been so. No
  "today", "currently", "as before", "no longer", "now also": a sentence about the state
  before the change is true for one task and false the day it ships, so the spec starts to
  rot at merge. Where the old behaviour matters to the why, it is a rejected approach (`decisions`).
- **Ask up front what shapes the spec.** Ask in chat, however many, what changes the whole shape of the spec; everything
  else goes in as a recommended default in the Open questions form.
- **Criteria prove the goal** (method.md, section 3): the fewest observable behaviours (a user action
  and what they see) that, all holding, show the goal reached within what is fixed. Too detailed and
  too many is the usual mistake, not too few.
- **Every criterion has an id**, `AC-<feature>-<n>` (`AC-export-csv-3`), shown at the start of its
  item. Tests and lint rules name the id, so each criterion can be traced to the guardrails that
  keep it true (`vdoc.py criteria`, and a project's own check when it has one). Ids come only
  from `vdoc.py ids <spec>`, never by hand, and an id is never renumbered: a guardrail of the old
  number would silently guard the new text.

## The page, in order

Three lasting parts and two that come and go. A promise lives only in a criterion: what would have
been an edge-case table, a contract section or a rule in prose is a criterion, or it is not promised.
The skeleton lays them out.

1. **Header**: `doc-kind` "Spec", status `draft`, the goal as the title and the state marks
   (`blocks/marks.md`), such as the number of criteria and of questions that wait on the owner.
2. `goal`, titled "Cel i stałe" / "Goal and what is fixed": who can see or do what once the spec
   holds, with one real example (a real request, record or screen), then what is fixed and what was
   removed (`goal-first.md`).
3. `scenarios`, titled "Jak to wygląda" / "What it looks like", **optional**: pictures that show the
   criteria at work, in the order a person meets them. A `flow` of the steps is the usual one; a
   wireframe when something visible changes, a diagram when there are branches or states, a table of
   fields when what someone sends or gets changes. Each picture names the ids it shows.
4. `acceptance`, titled "Co obiecujemy" / "What we promise": the proof of the goal. Group the criteria by
   situation ("Gdy szukasz adresu", "Gdy coś się nie uda") with an `<h3>` per group when it helps reading,
   in the order of use. Each criterion opens with its id, then its bold lead
   and one sentence as `shared/rules/light-text.md` says: the lead says the promise in plain words,
   the sentence holds only the values the owner would mind seeing change. Everything stays
   in this one section, and nothing inside it carries
   a `data-role`: the gate reads the ids from here.
5. `decisions`, titled "Czego nie obiecujemy i dlaczego" / "What we do not promise, and why",
   **optional**: what was chosen between options (one sentence each: what, and why not otherwise),
   what a reader would expect but is left out, what another spec owns, and the lasting limits. Close
   with **Rejected approaches** when there are any: a `cols` block of `rejected` items, each with a
   real example of how it fails; the usual way is one of them when the spec departs from it. A decision
   that concerns several features goes to `docs/adr/` as its own file, linked from here; an ADR is never
   edited, a change of mind is a new file that says what it supersedes.
6. `questions`, titled "Do rozstrzygnięcia" / "To decide", **temporary**: the single Open questions
   form, each question with a recommended answer. The answer goes into the text once given and the
   part disappears.

A risk of the rollout or the migration belongs to the pull request, not here: it is about one task and is
false the day the change ships. An older spec with other sections still passes `check`, with a warning for its missing goal; move it to this shape when a task
changes it anyway.

## Before the hand-off

Each criterion the task added or edited proves part of the goal or of a fixed decision, repeats no other, and its
guardrail sits at the public boundary (method.md, section 3); a slow guardrail says what makes it slow and how to make
it cheaper without losing the proof, and with no guardrails yet, the kind you forecast. A criterion whose words you
changed gets a changed test, or a line in the hand-off saying why its unchanged test proves the new words. No prose restates a criterion,
promises what none holds, or describes how; prose stays only for *why* or what a criterion cannot say (a sketch, a
scenario's context).

## Hand-off

Follow the hand-off step in authoring.md. The build starts once the spec is approved (status `approved`), never before.

## When the task is finished

The spec is committed as the **final spec** (`hooks/context/method.md`, section 8; the accepted deviations come
from `/suwagent:visual-recap deviations`). Its acceptance criteria then describe what was built and verified.

Send a reviewer the spec files' diff in the merge request, not a link to this page: a living spec moves as
other tasks land, and it never says what this task touched. Publishing this page to the same
artifact from another task moves that link too.
