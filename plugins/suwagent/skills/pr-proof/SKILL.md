---
name: pr-proof
description: Write the PR proof of a pull request, the one page the user reads instead of the diff. It tells the change as a short linear story (situation, task, action, specs, how the criteria are checked, result, what remains) that is read top to bottom in a minute, and leaves the details for the reader to ask about. The result is shown by kind of change: screenshots and video before and after for a UI change, one scenario before and after for a behaviour change, an evaluation table before and after for a model's behaviour, the behaviour after for a new feature. Recordings come from CI (the proof-media artifact of suwgate's gate.yml), never from rerunning the tests. It refuses a refactor, optimisation, performance or stability change, which has nothing to show.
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
the current branch against `master`: the meta line then names the branch only, the result comes
from the branch's last green CI run, or, with none, says in one line that it is not proven yet).

Like a plan or a recap, the page is a working page of one task: a local `.html` in
`docs/visual/proof/`, gitignored (recommend the line as authoring.md says when `git check-ignore`
shows it is not), and published as an artifact in `artifact` mode.

## Refuse first

Read the kind of change as `/suwagent:ship` does (the table in its step 2). A refactor,
optimisation, performance or stability change gets no page: say so in one line, with the
reason ("no spec and no snapshot changed: behaviour unchanged"), and stop.

## How it reads

One linear story, read top to bottom in about a minute, in the language of the conversation.
Every sentence is about what a user, a client or a caller of the product sees, never about
the code or the process. Say what changed and what it proves; leave how for the reader to ask:
the page ends with what can be shown on request, and shows none of it. No diffs, no code, no
list of commits, no restating the spec. The gate is green by the time this page exists
(ship waits for it), so it is one fact in the header, not a section.

## Sections, in order

Create the page with `vdoc.py new proof <spec-slug>` (the slug of the living spec the change
belongs to; a change without a spec takes the branch name). Each section is a few sentences
or a short list.

1. **Header**: `doc-kind` "PR proof", the title says the change as an outcome ("SR-109: writer
   nie zmyśla"), and the meta line holds the pull request, the branch and the gate result
   ("MR !25 · gałąź SR-109-abstention-problem · gate 11/11"). If the change touches the
   always-careful list (login and permissions, payments, data migrations, code without
   characterization tests, and what the project's AGENTS.md adds under Review), a `callout warn`
   follows: "Careful path: read the diff of <files>". Otherwise nothing.
2. `situation`: what went wrong or was missing, as the user or client met it, with one concrete
   example, and why it matters.
3. `task`: what the change must do, as 2-3 promises, and what it deliberately leaves alone
   ("bez zmian w streamingu").
4. `action`: what changed, one bullet per element, each named by its behaviour (a bold name,
   then one or two sentences). Things the author must now write or configure belong here too.
5. `specs`: only when a spec changed: which spec was added, edited or shortened, how many
   criteria it has, and what moved between specs.
6. `checks`: how the criteria are checked, in 2-3 sentences: what the gate's tests guard (in
   general, not test by test) and what is checked outside the gate and how.
7. `result`: the evidence, by kind of change:
   - UI: a `media-pair` per screen that changed (screenshot, and the video of the e2e test that
     walks it);
   - behaviour: one real interaction as `steps`, the same steps before and after, and the
     `media-pair` of its video;
   - a model's behaviour (a prompt, an agent, a writer): a `table` of the evaluation before and
     after (the setup and the number of runs in one line above it), then the checks that guard
     exactly the promised behaviour, run by run; a hand count of real answers when one exists;
   - new feature: the scenario and its video after only.
   Numbers only from runs that happened; name the runs on request, never invent one.
8. `remaining`: what is left, plainly: partial misses with their counts, and what fails for
   another reason (and whose task it is). "Nic" when nothing remains.
9. The last line: "Szczegóły na pytanie:" followed by what can be shown (the runs, traces, the
   prompt or the diff before and after, the agent-review page, the exceptions this pull request
   added to `suwgate.yml`).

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
