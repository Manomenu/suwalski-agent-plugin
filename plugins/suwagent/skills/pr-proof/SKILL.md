---
name: pr-proof
description: Write the PR proof of a pull request, the one page the user reads instead of the diff. It tells the change as a short linear story (situation, task, action, result, what remains) that is read top to bottom in a minute, and leaves the details for the reader to ask about. The result is shown by kind of change: screenshots and video before and after for a UI change, one scenario before and after for a behaviour change, an evaluation table before and after for a model's behaviour, the bug before and the fix after for a bug fix, the behaviour after for a new feature. Recordings and screenshots come only from the project's own recorder, run on the branch and on `master`, never from CI's test recordings. With no recorder, the agent's own screenshots of the running product, said to be its own. It refuses a refactor, optimisation, performance or stability change, which has nothing to show.
when_to_use: Called by the project's ship flow twice, with `record` before the push and for the page after CI is green; or a developer working by hand asks for the page of a pull request or of the current branch, "pr-proof", "dowód PR", "pokaż przed i po".
argument-hint: "[record: only the recordings, before the push] [pull request number | empty for the current branch's] [recordings: the folder `record` made]"
---

# PR proof

## Read before writing

- `${CLAUDE_PLUGIN_ROOT}/shared/rules/light-text.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/linear-page.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/show-it.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/details-on-request.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/goal-first.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/authoring.md`: the page workflow (create, check, publish, register, hand off)
- `${CLAUDE_PLUGIN_ROOT}/shared/kinds/proof.html`: the skeleton `vdoc.py new proof <slug>` starts the page
  from; its comments name the block files of `${CLAUDE_PLUGIN_ROOT}/shared/blocks/` that fit each part

Publishing mode: **${user_config.publish_mode}** (`artifact` or `local`; see authoring.md;
a placeholder here means `artifact`).

Pull request: $ARGUMENTS (if empty, the open pull request of the current branch; with none open,
the current branch against `master`: the gate mark in the header then says `unchecked`, the result comes
from the branch's last green CI run, or, with none, says in one line that it is not proven yet).

The page is a working page of one task (`hooks/context/method.md`, section 8), published as an artifact in `artifact` mode.

## Refuse first

Read the kind of change from the diff against the merge-base with `master`:

| The diff | Kind | PR proof |
| :- | :- | :- |
| a spec in `docs/visual/spec/` added | new feature | after only |
| a spec edited | behaviour | one scenario, before and after |
| snapshots of the `visual` step changed, specs not | UI | screenshots and video, before/after |
| a test added or changed that was red before the fix, specs not | bug fix | one scenario, before (the bug) and after; none where the repository opted out of proofs for fixes (`hooks/context/workflow-map.md`, step 5) |
| none of these | refactor, optimisation, performance, stability | none: "behaviour unchanged" |

Code that visibly changes behaviour while no spec changed and no test was red before it is a
contradiction: say so and stop. A bug fix changes a spec only when the bug revealed a promise that
matters and no criterion holds it.
A refactor, optimisation, performance or stability change gets no page: say so in one line,
with the reason ("no spec and no snapshot changed: behaviour unchanged"), and stop.

## `record`: the recordings alone, before the push

With `record` in the arguments, do only this and write no page. There is no pull request yet: read the diff of the
current branch. Refuse by kind as above, choose the scenes and the notes, and have them made as "Where the recordings
come from" says, asking the recorder for a fault walk. With no recorder, or nothing to see on a screen,
make no recording and do the walk yourself on the running product, by the same point of `agents/recorder.md`; the real
answers it got go into `shots.md`.

The files go into `docs/visual/proof/media/<spec slug or branch name>/after/` and `before/`, and the recorder's lines
about them (what each shows, each note with its `data-at`) into `shots.md` beside the two. The folder is gitignored
(`hooks/context/method.md`, section 8): check it first, because the project's gate may refuse untracked files.

Return the faults first, each said to belong to the change or to be older than it (does `master` do the same?), then the
folder. A fault found here is fixed before the first CI run, instead of costing a second one.

## How it reads

One story in STAR order (situation, task, action, result, what remains), read top to bottom in
about a minute, in the language of the conversation. The proof's
own budget: at most 250 words of prose on the whole page and at most 60 in each section other
than `result`. No lists of tests, no numbers that are not the evidence, no restating the spec.
`vdoc.py check` enforces the order and warns when the text runs long or `result` has no evidence.

## Sections, in order

Create the page with `vdoc.py new proof <spec-slug>` (the slug of the living spec the change
belongs to; a change without a spec takes the branch name) and replace the skeleton's placeholders. All five sections are required
and visible, each with an `<h2>` that starts with its STAR word ("Sytuacja: …", "Cel: …",
"Co się zmieniło", "Rezultat", "Co zostaje"; in English "Situation: …", "Goal: …",
"What changed", "Result", "What remains").

1. **Header**: `doc-kind` "PR proof", the outcome as the title, and right under it the state marks
   (`blocks/marks.md`): the goal (`goal reached` as `holds`, `goal partly reached` as `waits`, `goal not reached` as
   `broken`), the gate (`gate 11/11` as `holds`, `broken`, or `unchecked` with the reason
   when CI has not proven it), the review path (`ordinary`, or `careful: <what it touches, in words>`, such as
   `careful: login`, when the change touches the always-careful list of `hooks/context/method.md`, which makes it a pull request of its own)
   and how many things remain (`nothing remains` / `2 remain`).
2. `situation`: what went wrong or was missing, as the user or client met it, with one
   concrete example.
3. `task`: the goal, what the user gets, as its heading (one sentence under it only when needed), then the fixed
   points the change touches and kept to, as leads (`blocks/leads.md`), as `goal-first.md` says.
4. `action`: what changed, at most 3 bullets, each named by its behaviour, then the skeleton's
   before/after of what the change is about, filled as `show-it.md` says. A spec that was
   added or changed, or how the criteria are checked, is at most one sentence here, never a
   section of its own.
5. `result`: first the verdict on the goal and the facts (`goal-first.md`); a broken fact goes into
   `remaining` too. Then the evidence, by kind of change; each piece is opened by one short sentence saying what it shows:
   - UI: a before/after (`blocks/before-after.md`) per screen that changed (screenshot, and a
     recording that walks it). The notes on the picture (`blocks/noted.md`) say it: "Nowe:" and "Zmiana:" on the
     after, what was wrong or is gone on the before, so the list in `action` stays short;
   - behaviour: one real interaction as `steps` (`blocks/steps.md`), the same steps before and
     after, and the before/after of its video;
   - a model's behaviour (a prompt, an agent, a writer): a `table` (`blocks/table.md`) of the evaluation before and
     after (the setup and the number of runs in one line above it), then the checks that guard
     exactly the promised behaviour, run by run; a hand count of real answers when one exists;
   - bug fix: the scenario as `steps`, the same steps before and after, with their recordings, and
     the lines of the test that was red before the fix: before shows the bug, after the fix;
   - new feature: the scenario and its video after only.
   A new feature with a screen also gets a screenshot of each state the scenario passes through.
   Numbers only from runs that happened; name the runs on request, never invent one. Where the
   recordings come from is below.
6. `remaining`: what is left, at most 3 leads (`blocks/leads.md`): partial misses with their counts, what
   fails for another reason (and whose task it is), the faults older than the change, and the findings of `/suwagent:agent-review`
   the change did not fix.
7. The last line: "Szczegóły na pytanie:" followed by what can be asked for (the runs, traces,
   the prompt or the diff before and after, the review findings, the exceptions this pull
   request added to the gate's configuration).

## Where the recordings come from

Only from the project's own recorder: the command its AGENTS.md names for recordings and screenshots of
the running product. Never from CI's test recordings (nobody can see anything in them) and never by
rerunning the tests: the tests already ran once, in CI.

- **Handed-over recordings win.** When the caller names the folder `record` made, use its files and its
  `shots.md`. Record a scene again only when a later commit changed what it shows.
- **The `suwagent:recorder` agent makes them**: you choose what to show and write the notes, and it gets all the scenes of
  the page in one brief, before and after. Look at what it returns before you use it.
- **Every recording of typical use carries its notes** (`show-it.md`): the recorder's note step before each click on
  something new or changed.
- **After**: the recorder run on the product of the branch. **Before**: the same blocks on the product
  of `master`'s head (a worktree of it). Something new has no before.
- Run the product as AGENTS.md says first; the recorder's `--help` says what it needs. Say in one line
  of `result` on which model and setup it ran when a model's behaviour is shown (CI only runs stand-in models).
- No recorder: take screenshots of the real running product yourself, one per state of the scenario
  (`vdoc.py shot`, or this session's browser tool; see "Screenshots" in authoring.md), and say in one
  line of `result` that they are your own.
- Nothing to see: no screen at all (an API, a CLI, a library), or a screen on which the change does not show. Record
  nothing: show the behaviour from the spec's scenarios as `steps`, with the real answers of a run that happened,
  and say in one line that there is nothing to record.
- Copy the files you show into `media/` next to the page, named after the page, and pass each
  in `files` when publishing.

## Hand-off

Check, publish and register as authoring.md says; add the link to the pull request description
(`gh pr edit --body`, keeping the rest of the body) when a pull request is open, and return the link in one line.
