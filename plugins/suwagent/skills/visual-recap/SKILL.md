---
name: visual-recap
description: Hand over work that is not one pull request (an autopilot run across repositories, a session that opened several pull requests, an investigation) as a visual recap page the owner reads after being away. It answers three questions, always in this order, in one calm column: what is done (one item per finished thing, with its pull request or PR proof, and before/after pictures where something changed visibly), what was decided without the owner (hardest to undo first) and what is left for them (numbered, verb first), under state marks that say at a glance whether anything waits on the owner. One pull request gets its PR proof instead. With the argument `deviations` it writes only where the build departs from the spec or plan.
when_to_use: An autopilot or orchestrate run has finished, a session opened several pull requests or touched several repositories, or an investigation is done and the owner was away; or the user says "visual recap", "recap", "podsumowanie", "co zrobiłeś", "co się działo", "zdaj raport"; or, with `deviations`, the user asks how the work differs from the spec or plan ("odstępstwa", "deviations", "co zrobiłeś inaczej niż w specu", "rozbieżności").
argument-hint: "[deviations] [what to recap: this session, a run, a range of pull requests]"
---

# Visual recap

The recap is the hand-off of work that is not one pull request. The owner opens it after being
away and wants three answers: what is done, what was decided without them, and what waits on them.
It reports and doesn't sell: what failed, was skipped or was not verified is said plainly.

## Read before writing

- `${CLAUDE_PLUGIN_ROOT}/shared/rules/light-text.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/linear-page.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/show-it.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/details-on-request.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/authoring.md`: the page workflow (create, check, publish, register, hand off)
- `${CLAUDE_PLUGIN_ROOT}/shared/kinds/recap.html`: the skeleton `vdoc.py new recap <slug>` starts the page
  from; its comments name the block files of `${CLAUDE_PLUGIN_ROOT}/shared/blocks/` that fit each part

Publishing mode: **${user_config.publish_mode}** (`artifact` or `local`; see authoring.md; if a placeholder shows, use `artifact`).

What to recap: $ARGUMENTS (empty: everything this session did). A first word `deviations` means
the deviations-only recap, below.

## When not to write one

- **One pull request**: its PR proof (`/suwagent:pr-proof`) is the page. Say so in one line.
- **A tiny change**: one sentence in chat.

## Gather, once

List every pull request, merge and repository the work touched (`gh pr list --author @me`,
`gh pr view <n>`, `git log`), the decision log of an autopilot run, and what was run with its real
result. A claim with no run behind it is marked unverified, never passed.

## The parts, in order

Create the page with `vdoc.py new recap <slug> --title "…" --lang pl|en` and replace the
skeleton's placeholders. Headings in Polish: "Zrobione", "Jak to się łączy", "Zdecydowane bez
Ciebie", "Zostaje dla Ciebie".

1. **Header**: `doc-kind` "Recap", the title as the outcome, a meta line (date, how many
   repositories and pull requests), and the state marks (`blocks/marks.md`), such as "5 of 5
   merged", "CI green", "1 unverified", "3 wait for you".
2. `done`: one item per finished thing (`blocks/leads.md`): a bold lead saying what is true now,
   one sentence, a link to its pull request or PR proof. Under it, as `show-it.md` says: a visible
   change carries before/after pictures (`blocks/media-pair.md`), a changed order of events a small
   before/after sequence (`blocks/seq.md`), a change with no trace on screen one sentence saying so.
3. `links` (optional): only when things connect across repositories, such as a released package
   and who uses it now (`blocks/links.md`). Left out otherwise.
4. `decided`: each decision made without the owner as a bold lead, one sentence and a grey note
   on how hard it is to undo (`blocks/leads.md`), the hardest first. "Nic" / "Nothing" when none.
5. `remaining`: what waits on the owner, numbered, verb first (`blocks/actions.md`). "Nic" /
   "Nothing" when nothing.
6. The last line: what can be asked for ("Szczegóły na pytanie: …").

No TL;DR, no walkthrough of the code, no criteria table, no diagrams of types: a pull request's
own proof holds what is about that pull request. `vdoc.py check` holds the order of the parts.

## Deviations

Where does what was built differ from what was agreed, and why? The baseline is the spec, then
the plan (`docs/visual/spec/`, `docs/visual/plan/`, or one given as a path, a link or text). What
matches is a number in the TL;DR, nothing more. Go through the baseline item by item and check
each against the code, the tests and, for UI, the running app; then go through the changed files
and find what no item asked for. Every difference is one entry:

- **kind**: `changed` (built differently), `dropped` (not built, on purpose), `partial` (started,
  not finished), `added` (built without being in the spec or plan);
- **source**: the item it departs from (a criterion, a scenario, a plan step or decision), named
  as that document names it;
- **promised / built**: both in plain words, at the level of behaviour;
- **why**: from this conversation, commit messages, code comments or an autopilot decision log. When
  none can be found, say the reason is unknown in a `callout assumption`; never invent one;
- **impact**: what it changes for a user, a caller, the data or compatibility, and whether a criterion
  now fails (a `fail` needs the test, command or `file:line` that shows it);
- **recommendation**: `keep` (better; update the spec), `fix` (change the code to match the spec),
  or `decide` (a real trade-off that is the user's call).

Leave out what changes no behaviour or decision: a renamed private helper, a file split unlike the
plan's file map, steps in another order. The page reports and doesn't defend: a deviation without
a good reason is shown as one.

**Deviations-only recap.** The same recap page kind, with its own sections in place of the skeleton's three parts (`check` knows it by its `tldr`), 2-4 minutes of reading, with only these
sections: the header (nav links from `vdoc.py links`), `tldr` (counts that matter, such as 9 of 12
criteria as specified and 1 needing a decision; 🟢 none that matter or all `keep`, 🟡 some need the
user's decision, 🔴 a criterion fails or a promise to users is broken), `deviations` (a summary
`table` first, worst first, with `tag`s for kind and recommendation; then per deviation an `<h3>`
and a `cols` of **Spec/Plan** vs **Built**, the built side `chosen` only on `keep`, the why as a
`callout decision`, the impact; a Mermaid diagram only when a flow or structure changed), `added`
(a `table`, kept apart so scope creep is visible), `unfinished` (`dropped` and `partial` as a
`checks` list with `data-status` and `evidence`) and `questions` (one fieldset per `decide`, and
per `keep` that changes a promise to users, with the recommended option marked). No spec and no
plan: stop, say in one line there is nothing to compare against, and suggest the full recap; never
reconstruct a spec from the code. No deviations: no page, one line with the count and the evidence
(e.g. "12/12 criteria as specified"), and offer the full recap.

**After the user decides**, what they want fixed goes back to implementation, and the deviations
they keep go into the **final spec**: rewritten, once the task is finished, as if it had assumed them
from the start, with no "changed from" notes and no link to this page. The final spec is the only
page of the task that is committed.

## Hand-off

Follow the hand-off step in authoring.md: the link, and in one line what waits on the user.
