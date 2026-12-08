---
name: visual-spec
description: Write a visual specification of WHAT to build and WHY (the goal and what is fixed, pictures of it at work, acceptance criteria grouped by situation, what is left out and why, open questions) as an HTML page the user reviews and approves in the browser, before any code. Use before a larger change, a new feature, or any change of behaviour whose requirements are not yet pinned down, and when the user asks for a spec, specification, requirements, "spisz wymagania" or "zrób specyfikację".
when_to_use: The user describes a feature or change in a few sentences and the details (edge cases, scope, UX, data) are still open; or the user says "visual spec", "spec", "specyfikacja", "wymagania", "co dokładnie ma robić".
argument-hint: "[what to specify]"
---

# Visual spec

A spec settles **what** the change does and **why**, so the user can approve it before anything
is built. It says nothing about files or functions to change: that is the code's business. A sentence that would have to change in a
refactor that changes no behaviour does not belong in a spec: that is the test for every line.

One **living spec per feature**, not one per task. A feature is one behaviour with one owner
("discounts"), not a project, a repository or a screen. When the spec of the feature already
exists, a task is a **delta** in it: criteria added, changed or dropped, edited in place, with
no changelog and no "changed from" notes; the chat message names the delta, git keeps the
history. A new spec is written only for a new feature.

**First, before writing anything:** read the living specs in `docs/visual/spec/`. A feature
that already has a spec gets a delta in it, never a new spec. Send each criterion to one of:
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
  this page. Delegate wide exploration to a subagent if it's large.
- **Describe what is settled, not what it replaces.** Every section says how the feature
  behaves once the spec holds, in the present tense, as if it had always been so. No
  "today", "currently", "as before", "no longer", "now also": a sentence about the state
  before the change is true for one task and false the day it ships, so the spec starts to
  rot at merge. Where the old behaviour matters to the why, it goes into **Rejected
  approaches** (the last lasting part) as one option that was weighed and not kept, with its reason.
- **Ask little, up front.** Ask a clarifying question in chat only when the answer changes the
  whole shape of the spec (up to 3, batched). Everything else goes in as a recommended
  default in the Open questions form.
- **Specify the behaviour, not the code.** Talk about users, inputs, outputs, states, rules and
  limits. Mention an endpoint, a field or a format only where a user, an API caller or another
  system sees it (a public API, a file format, an event that others depend on).
- **Acceptance criteria are the contract.** Each one is observable and checkable (a user
  action and the visible result, or an input and its output), concrete enough that
  a test can later show it passes or fails.
- **Only promises that matter** (method.md, section 3). Before writing a criterion ask: would the
  owner or a user notice and mind if this broke? If not, leave it out everywhere: no criterion, no
  sentence in the prose, no test with an id. A detail of how it happens to be built is not a promise.
- **As light as it can be** (method.md, section 3): only the criteria needed to keep the product
  reaching the spec's goal in its settled approach, proven end to end, in as few and as short
  end-to-end tests as is reasonable. Too detailed and too many end-to-end tests is the usual mistake, not too few.
- **Every criterion has an id**, `AC-<feature>-<n>` (`AC-export-csv-3`), shown at the start of its
  item. Tests and lint rules name the id, so each criterion can be traced to the guardrails that
  keep it true (`vdoc.py criteria`, and a project's own check when it has one). Write the
  criteria without ids and run `vdoc.py ids <spec>`: it numbers the new ones and never reuses a
  number, not even one of a criterion dropped earlier (it reads the folder's git history). An id
  stays with its criterion for good: never renumber, because a guardrail of the old number would
  silently guard the new text. `check` fails on a criterion without an id, with two, or with an id
  another spec of the folder defines.

## The page, in order

Three lasting parts and two that come and go. A promise lives only in a criterion: what would have
been an edge-case table, a contract section or a rule in prose is a criterion, or it is not promised.
The skeleton lays them out.

1. **Header**: `doc-kind` "Spec", status `draft`, the promise as the title and the state marks
   (`blocks/marks.md`), such as the number of criteria and of questions that wait on the owner.
2. `goal`, titled "Cel i stałe" / "Goal and what is fixed": who can see or do what once the spec
   holds, with one real example (a real request, record or screen), then what is fixed and what was
   removed (`goal-first.md`). A lasting reason, not a picture of the system before the change: that
   goes to the last part.
3. `scenarios`, titled "Jak to wygląda" / "What it looks like", **optional**: pictures that show the
   criteria at work, in the order a person meets them. A `flow` of the steps is the usual one; a
   wireframe when something visible changes, a diagram when there are branches or states, a table of
   fields when what someone sends or gets changes. Each picture names the ids it shows and states no
   promise of its own: a sentence here that promises something no criterion holds is a mistake.
4. `acceptance`, titled "Co obiecujemy" / "What we promise": the contract. Group the criteria by
   situation ("Gdy szukasz adresu", "Gdy coś się nie uda") with an `<h3>` per group, in the order of
   use, not in the order they were written. Each criterion opens with its id, then its bold lead
   and one sentence as `shared/rules/light-text.md` says: the lead says the promise in plain words,
   the sentence holds the exact values a test needs. One promise per criterion: a sentence that
   holds several is split, and each part gets its own id from `vdoc.py ids`. Everything stays
   in this one section, and nothing inside it carries
   a `data-role`: the gate reads the ids from here.
5. `decisions`, titled "Czego nie obiecujemy i dlaczego" / "What we do not promise, and why",
   **optional**: what was chosen between options (one sentence each: what, and why not otherwise),
   what a reader would expect but is left out, what another spec owns, and the lasting limits. Close
   with **Rejected approaches** when there are any: a `cols` block of `rejected` items, each with a
   real example of how it fails. The behaviour before the change is one of them when it explains the
   why, told as an option, not as "today", and so is the usual way when the spec departs from it. A decision that concerns several features goes to
   `docs/adr/` as its own file, linked from here; a decision is never edited, a change of mind is a
   new sentence or file that says what it supersedes.
6. `questions`, titled "Do rozstrzygnięcia" / "To decide", **temporary**: the single Open questions
   form, each question with a recommended answer. The answer goes into the text once given and the
   part disappears.

A risk of the rollout or the migration belongs to the pull request, not here: it is about one task and is
false the day the change ships. An older spec with other sections still passes `check`, with a warning for its missing goal; move it to this shape when a task
changes it anyway.

## Self-check before the hand-off

Run both checks on the criteria the task added or edited. Fix what they find, then state the result
in the hand-off, one line per check.

1. **Are the guardrails at the boundary, and worth their cost?** Each criterion's guardrail belongs
   at the public boundary: the UI through a headless browser (a real browser only for how it looks),
   the HTTP API, the CLI, or a library's public API, because that test is also what CI records for
   the PR proof. A criterion guarded only by a unit test is a finding: either the promise is a
   product promise (move its guardrail to the boundary) or it is not (drop it from the spec; the unit
   test stays, without an id). Then the cost: the run time from the test runner's timings or the last
   CI log (run the guardrails only, never the whole suite, when no timing exists). A slow boundary
   test is a cost, not a defect; for each slow one say what makes it slow (a real browser where a
   headless one would do, a real database where the API test could seed less, waiting on timers) and
   whether the criterion is worth that cost: keep it, make it cheaper, or reword or drop the
   criterion. Then the count: a criterion that only repeats another, or that the first use would catch,
   is dropped, and criteria of one flow share one end-to-end test. With no guardrails yet (spec before code), judge the planned kind (e2e, integration,
   unit) from the criterion's wording and say it is a forecast.
2. **Is the text redundant?** Read the prose around the criteria. Cut a passage that restates a
   criterion in other words (the criterion is the promise). A passage that states an observable rule
   no criterion holds becomes a criterion with a guardrail, or it is an unchecked promise. A passage
   that describes how instead of what is cut. Keep prose that explains *why*, or that a
   criterion cannot say (a sketch, a scenario's context).

## Hand-off

Follow the hand-off step in authoring.md, and add the one-line result of each self-check. End by
asking the user to review the page and comment on it or paste the feedback. Once the spec is
approved (status `approved`), the build starts. Don't start coding before that.

## When the task is finished

The spec is the one page of the task that is committed, and it is committed as the **final
spec**: rewritten so that it reads as if it had assumed the deviations the user accepted (see
`/suwagent:visual-recap deviations`) from the start, with no history of what changed. Its acceptance
criteria then describe what was built and verified.

Send a reviewer the spec files' diff in the merge request, not a link to this page: a living spec moves as
other tasks land, and it never says what this task touched. Publishing this page to the same
artifact from another task moves that link too.
