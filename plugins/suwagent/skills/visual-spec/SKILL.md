---
name: visual-spec
description: Write a visual specification of WHAT to build and WHY (problem, scenarios, behaviour, UI sketches, acceptance criteria, open questions) as an HTML page the user reviews and approves in the browser, before any plan or code. Use before a larger change, a new feature, or any change of behaviour whose requirements are not yet pinned down, and when the user asks for a spec, specification, requirements, "spisz wymagania" or "zrób specyfikację".
when_to_use: The user describes a feature or change in a few sentences and the details (edge cases, scope, UX, data) are still open; or the user says "visual spec", "spec", "specyfikacja", "wymagania", "co dokładnie ma robić".
argument-hint: "[what to specify]"
---

# Visual spec

A spec settles **what** the change does and **why**, so the user can approve it before anyone
plans **how**. It says nothing about files or functions to change. That belongs in
`/visual-plan`, which builds on the approved spec. A sentence that would have to change in a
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

Before writing, read these two files. They hold the rules shared by the visual skills
and the HTML blocks:

- `${CLAUDE_PLUGIN_ROOT}/shared/authoring.md`: the page workflow (create, check, publish, register, hand off), the review loop and the quality bar
- `${CLAUDE_PLUGIN_ROOT}/shared/components.md`: the block catalog

Publishing mode: **${user_config.publish_mode}** (`artifact` or `local`; see authoring.md; if a placeholder shows, use `artifact`).

What to specify: $ARGUMENTS (if empty, use the change being discussed in the conversation).

## Rules

- **Read-only.** Make no source changes while specifying. The only files you write are the
  spec pages the routing names.
- **Research first.** Read the code involved so you know what the change departs from:
  today's behaviour, screens, data and limits. The paths and symbols you find belong in the
  plan, not on this page. Delegate wide exploration to a subagent if it's large.
- **Describe what is settled, not what it replaces.** Every section says how the feature
  behaves once the spec holds, in the present tense, as if it had always been so. No
  "today", "currently", "as before", "no longer", "now also": a sentence about the state
  before the change is true for one task and false the day it ships, so the spec starts to
  rot at merge. Where the old behaviour matters to the why, it goes into **Rejected
  approaches** (section 7b) as one option that was weighed and not kept, with its reason.
- **Ask little, up front.** Ask a clarifying question in chat only when the answer changes the
  whole shape of the spec (up to 3, batched). Everything else goes in as a recommended
  default in the Open questions form.
- **Specify the behaviour, not the code.** Talk about users, inputs, outputs, states, rules and
  limits. Mention an endpoint, a field or a format only where a user, an API caller or another
  system sees it (a public API, a file format, an event that others depend on).
- **Acceptance criteria are the contract.** Each one is observable and checkable (a user
  action and the visible result, or an input and its output), concrete enough that
  `/visual-recap` can later mark it pass or fail with evidence.
- **Every criterion has an id**, `AC-<feature>-<n>` (`AC-export-csv-3`), shown at the start of its
  item. Tests and lint rules name the id, so each criterion can be traced to the guardrails that
  keep it true (`/suwagent:visual-guardrails`, and a project's own check when it has one). Write the
  criteria without ids and run `vdoc.py ids <spec>`: it numbers the new ones and never reuses a
  number, not even one of a criterion dropped earlier (it reads the folder's git history). An id
  stays with its criterion for good: never renumber, because a guardrail of the old number would
  silently guard the new text. `check` fails on a criterion without an id, with two, or with an id
  another spec of the folder defines.

## Sections, in order

Leave out a section that has nothing to say; never write one that only says "N/A". Block syntax is in
components.md.

1. **Header** (authoring.md), `doc-kind` "Spec", status `draft`.
2. `tldr`: 2-4 sentences: the change, who it's for, why now.
3. `problem`: the need the feature answers, from the side of the user or API caller, with a real
   example (a real request, record or screen), never paths or symbols. A lasting reason (who needs
   what, what must hold for them), not a picture of the system before the change: that goes to
   Rejected approaches.
4. `scenarios`: 2-5, each with a real user and real data, the steps and the outcome. The first is
   the main happy path.
5. `behaviour`: rules and flow. A Mermaid `flowchart` or `stateDiagram-v2` when there are branches or
   states, and a table of edge cases (situation → expected behaviour): empty, too large, no
   permission, concurrent edit, network failure, invalid input.
6. `ui`: only if something visible changes. Wireframes of the entry point before/after and one per
   new state (empty, loading, error, success), with real labels in the user's language.
7. `data`: only if what a user, an API caller or another system sends or gets changes (a field, an
   API, a file format, an event): a table of fields with types and meaning, or an `erDiagram`, in the
   terms of the one who sends or gets them.
7a. `contract`: only when other repositories or modules consume the feature: what it promises them
   and why. Never a list of consumers: it is a snapshot of other repositories' state and rots the
   moment one upgrades. Who a breaking change affects is found when the change is made (the owner's
   CI diff, tickets), not kept in the spec.
7b. `decisions`: only when something was chosen between options. One sentence per decision: what was
   chosen and why not otherwise. Close with **Rejected approaches**: a `cols` block of `rejected`
   items, one per option not taken, each with a real example of how it fails and the reason. The
   behaviour before the change is one of them when it explains the why ("Routes only at the root:
   behind a proxy that keeps <code>/bot</code>, every call is 404"), told as an option, not as
   "today". Something a reader would expect but that is left out is a decision too: say what is out
   and why. A decision that concerns several features goes to `docs/adr/` as its own file, linked
   from the spec; a decision is never edited, a change of mind is a new sentence or file that says
   what it supersedes.
8. `acceptance`: a `checks` list without statuses, 4-12 items, each starting with its id.
9. `risks`: real risks and assumptions (`callout risk` / `callout assumption`), including rollout and
   migration concerns when users or data are affected.
10. `questions`: the single Open questions form, each question with a recommended answer.

Mark what is not permanent: a `tag` "optional" on sections 7a and 7b, a `tag` "temporary" on the
Open questions (the answer goes into the text once given).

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
   criterion. With no guardrails yet (spec before code), judge the planned kind (e2e, integration,
   unit) from the criterion's wording and say it is a forecast.
2. **Is the text redundant?** Read the prose around the criteria. Cut a passage that restates a
   criterion in other words (the criterion is the promise). A passage that states an observable rule
   no criterion holds becomes a criterion with a guardrail, or it is an unchecked promise. A passage
   that describes how instead of what belongs in the plan. Keep prose that explains *why*, or that a
   criterion cannot say (a sketch, a scenario's context).

## Hand-off

Follow the hand-off step in authoring.md, and add the one-line result of each self-check. End by
asking the user to review the page and comment on it or paste the feedback. Once the spec is
approved (status `approved`), suggest `/suwagent:visual-plan` as the next step. Don't start planning
or coding before that.

## When the task is finished

The spec is the one page of the task that is committed, and it is committed as the **final
spec**: rewritten so that it reads as if it had assumed the deviations the user accepted (see
`/suwagent:visual-recap deviations`) from the start, with no history of what changed. Its acceptance
criteria then describe what was built and verified.

Send a reviewer the spec files' diff in the merge request, not a link to this page: a living spec moves as
other tasks land, and it never says what this task touched. Publishing this page to the same
artifact from another task moves that link too.
