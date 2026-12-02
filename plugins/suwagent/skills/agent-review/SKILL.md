---
name: agent-review
description: Review a finished change at diff level as a separate reviewer, never as its author. A subagent with a clean context reads the diff of the branch, merge request or working tree together with the spec and the guardrails page, and reports what is wrong in the code (bugs, unhandled edge cases, duplicated logic, needless complexity, security slips, and anything the diff does beyond the spec), each with file:line, a severity and the guard that would have caught it. The result is a one-off page in docs/visual/review/, valid until the merge request closes, which the human reads instead of the diff on the ordinary review path. It never re-judges the spec or the concept: that is the human's job on the spec and the guardrails page.
when_to_use: A change is ready for review and the human will not read the diff; or the user says "agent-review", "zrób review diffu", "niech agent przejrzy kod", "review kodu".
argument-hint: "[branch | base...head | MR number | empty for the working tree]"
---

# Agent review

The human reads the spec and the guardrails page; this page is what reads the diff for
them. It has one job, the code, and it is written by a reviewer that did not write the code.

Before writing, read:

- `${CLAUDE_PLUGIN_ROOT}/shared/authoring.md`: where the file goes, the steps
  (`vdoc.py new` → write → `check` → publish + `register`), the review loop
- `${CLAUDE_PLUGIN_ROOT}/shared/components.md`: the block catalog, especially "Table",
  "Callouts", "Code with notes" and "Open questions"

Publishing mode: **${user_config.publish_mode}** (`artifact` or `local`; see authoring.md;
a placeholder here means `artifact`).

What to review: $ARGUMENTS (if empty, the current branch against its base, or the working
tree when the branch has no commits of its own).

## Rules

- **A separate reviewer.** When the suwgate plugin is installed, start its agent
  `suwgate:reviewer` (the Agent tool, `subagent_type` `suwgate:reviewer`; a different model from
  the author when one is available) with the branch, merge request or range to read, the spec's
  slug and the guardrails page. It has a clean context and no tool that edits files: it reports.
  When it is not installed, start a general-purpose subagent with a clean context and the same
  inputs, and this fixed instruction: *You are read-only: you edit nothing and run no command that
  changes the tree or the repository (`git diff`, `git log`, `git show` and reading files only).
  Read the diff with the spec and the guardrails page and judge the code: bugs, unhandled edge
  cases, duplicated logic, needless complexity, security slips, and anything the diff does beyond
  the spec; never whether the spec is right. Return findings, worst first, each with `file:line`,
  what fails and how, a severity (blocker, should fix, nit) and the guard that would have caught
  it (a type, a lint rule, a test at the public boundary, a hook, a suwgate guard, or none).*
  This session never reviews the change it wrote and writes the page from the reviewer's report. If
  this session wrote nothing of the change, it may review directly, and the page says so.
- **Every finding has a `guard`**: the lowest check that would have caught it before review (a
  type, a lint rule, a test at the public boundary, a hook, a suwgate guard, or `none`), in a few
  words. A finding whose guard is not `none` is a guard candidate; the owner decides which become
  rules (method.md, section 5). Check the guard the reviewer names exists as something
  that could be added, not as a wish.
- **The spec's slug.** Create the page with the slug of the living spec the change belongs to
  (`vdoc.py new review <spec-slug>`), so `links` finds the spec. A review page of an earlier
  merge request of the same feature may still be on disk (the folder is gitignored): start
  over with `--force`; a review is never carried from one merge request to the next.

## Sections, in order

1. **Header**, `doc-kind` "Review", status `done`, the branch and commit in the meta line,
   the nav links `vdoc.py links` prints, and one line saying who reviewed (the `suwgate:reviewer` agent or the fallback subagent,
   and its model when known).
2. `tldr`: 🟢 (nothing above nit), 🟡 (should-fix findings) or 🔴 (a blocker), the counts per
   severity, and in one sentence whether the diff stays inside the spec.
3. `findings`: one `<h3>` per finding, worst first: severity `tag`, `file:line`, what is wrong,
   the failure scenario, the fix in one sentence, and `Guard:` with the guard. A `Code with
   notes` block only when a few lines make the finding clearer than words.
4. `guards`: the guard candidates, findings whose guard is not `none`, as a short `table`
   (finding · guard · where it would live). With none, one sentence says so.
5. `scope`: what the diff does beyond the spec's criteria, if anything, as a `table`
   (what · where · keep or drop, recommended).
6. `questions`: one fieldset with a checkbox per finding, blockers and should-fix marked
   `data-recommended`, so the user picks what the author fixes now.

No diffs on the page beyond the `Code with notes` blocks: `file:line` is the reference.

## After the user decides

The chosen findings are the author's work: fix them, run the gate once over all of them,
and republish the recap if one exists. This page is a working page of one merge request:
it stays out of git (`docs/visual/review/` in `.gitignore`) and is not updated after the
merge.

## Hand-off

Follow the hand-off step in authoring.md. Start the chat summary with the same 🟢/🟡/🔴 as
the TL;DR and the counts, say how many guard candidates there are, and say what the user decides
(which findings the author fixes, which guards become rules).
