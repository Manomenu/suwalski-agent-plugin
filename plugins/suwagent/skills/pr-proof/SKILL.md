---
name: pr-proof
description: Write the PR proof of a pull request, the one page the user reads instead of the diff. It tells the change as a short linear story (situation, task, action, result, what remains) that is read top to bottom in a minute, and leaves the details for the reader to ask about. The result is shown by kind of change: screenshots and video before and after for a UI change, one scenario before and after for a behaviour change, an evaluation table before and after for a model's behaviour, the behaviour after for a new feature. Recordings come from CI (the proof-media artifact of suwgate's gate.yml), never from rerunning the tests. It refuses a refactor, optimisation, performance or stability change, which has nothing to show.
when_to_use: Called by /suwagent:ship after CI is green and the review is clean; or a developer working by hand asks for the page of a pull request or of the current branch, "pr-proof", "dowód PR", "pokaż przed i po".
argument-hint: "[pull request number | empty for the current branch's]"
---

# PR proof

Before writing, read `${CLAUDE_PLUGIN_ROOT}/shared/authoring.md` and
`${CLAUDE_PLUGIN_ROOT}/shared/components.md`, especially "PR proof (STAR)", "Before / after
media" and "Scenario steps".

Publishing mode: **${user_config.publish_mode}** (`artifact` or `local`; see authoring.md;
a placeholder here means `artifact`).

Pull request: $ARGUMENTS (if empty, the open pull request of the current branch; with none open,
the current branch against `master`: the gate mark in the header then says `unchecked`, the result comes
from the branch's last green CI run, or, with none, says in one line that it is not proven yet).

Like a plan or a recap, the page is a working page of one task: a local `.html` in
`docs/visual/proof/`, gitignored (recommend the line as authoring.md says when `git check-ignore`
shows it is not), and published as an artifact in `artifact` mode.

## Refuse first

Read the kind of change as `/suwagent:ship` does (the table in its step 2). A refactor,
optimisation, performance or stability change gets no page: say so in one line, with the
reason ("no spec and no snapshot changed: behaviour unchanged"), and stop.

## How it reads

One story in STAR order (situation, task, action, result, what remains), read top to bottom in
about a minute, in the language of the conversation. Every section is 1-3 short sentences or
at most 3 bullets, and every sentence is about what a user, a client or a caller of the product
sees, never about the code or the process. `result` shows ONE piece of evidence, the strongest,
with one sentence above it. No details, no collapsed parts, no lists of tests, no file names, no
numbers that are not the evidence, no diffs, no code, no list of commits, no restating the
spec. Anything else the reader wants, they ask for in the conversation: the last line names
what can be asked for. The look is calm: one narrow column, no cards, no table of contents,
colour only on the state marks in the header. `vdoc.py check` enforces the order and warns
when a section runs long.

## Sections, in order

Create the page with `vdoc.py new proof <spec-slug>` (the slug of the living spec the change
belongs to; a change without a spec takes the branch name). All five sections are required
and visible, each with an `<h2>` that starts with its STAR word ("Sytuacja: …", "Zadanie: …",
"Co się zmieniło", "Rezultat", "Co zostaje"; in English "Situation: …", "Task: …",
"What changed", "Result", "What remains").

1. **Header**: `doc-kind` "PR proof", the title as an outcome ("SR-109: writer nie zmyśla"),
   and right under it the state marks (`ul.marks`), the only coloured things on the page: the
   gate (`gate 11/11` as `holds`, `broken`, or `unchecked` with the reason when CI has not
   proven it), the review path (`ordinary`, or `careful: read the diff of <files>` when the
   change touches the always-careful list: login and permissions, payments, data migrations,
   code without characterization tests, and what the project's AGENTS.md adds under Review)
   and how many things remain (`nothing remains` / `2 remain`).
2. `situation`: what went wrong or was missing, as the user or client met it, with one
   concrete example.
3. `task`: what the change must do, as 1-3 promises.
4. `action`: what changed, at most 3 bullets, each named by its behaviour. A spec that was
   added or changed, or how the criteria are checked, is at most one sentence here, never a
   section of its own.
5. `result`: one sentence saying what the evidence shows, then ONE piece of it, by kind of change:
   - UI: one `media-pair` of the screen that changed (screenshot or the e2e video);
   - behaviour: one real interaction as `steps`, or the `media-pair` of its video;
   - a model's behaviour (a prompt, an agent, a writer): one small `table` of the evaluation
     before and after, the setup and the number of runs in the sentence above;
   - new feature: the scenario and its video after only.
   Numbers only from runs that happened; name the runs on request, never invent one.
6. `remaining`: what is left, at most 3 bullets: partial misses with their counts, and what
   fails for another reason (and whose task it is). One line ("Nic") when nothing remains.
7. The last line: "Szczegóły na pytanie:" followed by what can be asked for (the runs, traces,
   the prompt or the diff before and after, the agent-review page, the exceptions this pull
   request added to `suwgate.yml`).

## Where the recordings come from

Nothing is run again: the tests already ran once, in CI.

- **After**: the `proof-media` artifact of the pull request's last green run
  (`gh run list --branch <branch>`, then `gh run download <id> -n proof-media`).
- **Before**: the `proof-media` artifact of the run that stamped the tree of `master`'s head:
  read the `ci/tree` commit status of that commit (`gh api repos/{owner}/{repo}/commits/<sha>/statuses`),
  whose target URL names the run. A test that is new in this pull request has no before.
- Copy the files you show into `media/` next to the page, named after the page, and pass each
  in `files` when publishing.
- No artifact (a repository without e2e tests or before suwgate kept them): say so in one line
  of `result` and show the behaviour from the spec's scenarios as `steps` instead. Never
  invent a recording.

## Hand-off

Run `vdoc.py check`, publish, `register`, add the link to the pull request description
(`gh pr edit --body`, keeping the rest of the body) when a pull request is open, and return the link.
