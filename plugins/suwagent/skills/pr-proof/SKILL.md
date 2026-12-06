---
name: pr-proof
description: Write the PR proof of a pull request, the one page the user reads instead of the diff. It tells the change as a short linear story (situation, task, action, result, what remains) that is read top to bottom in a minute, and leaves the details for the reader to ask about. The result is shown by kind of change: screenshots and video before and after for a UI change, one scenario before and after for a behaviour change, an evaluation table before and after for a model's behaviour, the bug before and the fix after for a bug fix, the behaviour after for a new feature. Recordings come from CI (the recordings artifact of the pull request's CI run, named `proof-media` unless the project's AGENTS.md names another), never from rerunning the tests. A screen CI recorded nothing for is still shown, as the agent's own screenshots of the running product, said to be its own. It refuses a refactor, optimisation, performance or stability change, which has nothing to show.
when_to_use: Called by the project's ship flow after CI is green and the review is clean; or a developer working by hand asks for the page of a pull request or of the current branch, "pr-proof", "dowód PR", "pokaż przed i po".
argument-hint: "[pull request number | empty for the current branch's] [recordings: folders of the after and before recordings, or run ids]"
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

Like a recap, the page is a working page of one task: a local `.html` in
`docs/visual/proof/`, gitignored (add the line when `git check-ignore`
shows it is not, as `hooks/context/method.md` says), and published as an artifact in `artifact` mode.

## What the owner expects of every proof page

Four things, and every rule below serves one of them:

1. **STAR order, judged by its goal**: situation, task, action, result, what remains. Always, all visible.
   The task names the goal and the fixed points the change touches; the result says whether the goal is reached
   and the fixed points held.
2. **You see how it looks** (`show-it.md`).
3. **The text is light** (`light-text.md`).
4. **The rest is a conversation** (`details-on-request.md`).

## Refuse first

Read the kind of change from the diff against the merge-base with `master`:

| The diff | Kind | PR proof |
| :- | :- | :- |
| a spec in `docs/visual/spec/` added | new feature | after only |
| a spec edited | behaviour | one scenario, before and after |
| snapshots of the `visual` step changed, specs not | UI | screenshots and video, before/after |
| a test added or changed that was red before the fix, specs not | bug fix | one scenario, before (the bug) and after |
| none of these | refactor, optimisation, performance, stability | none: "behaviour unchanged" |

Code that visibly changes behaviour while no spec changed and no test was red before it is a
contradiction: say so and stop. A bug fix changes a spec only when the bug revealed a promise that
matters and no criterion holds it.
A refactor, optimisation, performance or stability change gets no page: say so in one line,
with the reason ("no spec and no snapshot changed: behaviour unchanged"), and stop.

## How it reads

One story in STAR order (situation, task, action, result, what remains), read top to bottom in
about a minute, in the language of the conversation, by the four rule files above. The proof's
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
   `careful: login`, when the change touches the always-careful list: login and permissions, payments, data migrations,
   code without characterization tests, and what the project's AGENTS.md adds under Review)
   and how many things remain (`nothing remains` / `2 remain`).
2. `situation`: what went wrong or was missing, as the user or client met it, with one
   concrete example.
3. `task`: the goal, what the user gets, as its heading (one sentence under it only when needed), then the fixed points the change touches and
   kept to, at most 3 leads (`blocks/leads.md`): a hard limit, a decision or a requirement, in the user's words, its
   grey note saying where it comes from (a measurement, the docs, a contract, the owner's decision, a spec). A fixed
   point nobody would miss is left out (`goal-first.md`).
4. `action`: what changed, at most 3 bullets, each named by its behaviour, then the skeleton's
   before/after of what the change is about, filled as `show-it.md` says. A spec that was
   added or changed, or how the criteria are checked, is at most one sentence here, never a
   section of its own.
5. `result`: first the verdict, one sentence: the goal reached, partly or not, by what the evidence shows,
   and whether the fixed points of the task held (a broken one is named, and goes into `remaining` too). Then the
   evidence, by kind of change; each piece is opened by one short sentence saying what it shows:
   - UI: a before/after (`blocks/before-after.md`) per screen that changed (screenshot, and the
     video of the e2e test that walks it);
   - behaviour: one real interaction as `steps` (`blocks/steps.md`), the same steps before and
     after, and the before/after of its video;
   - a model's behaviour (a prompt, an agent, a writer): a `table` (`blocks/table.md`) of the evaluation before and
     after (the setup and the number of runs in one line above it), then the checks that guard
     exactly the promised behaviour, run by run; a hand count of real answers when one exists;
   - bug fix: the scenario as `steps`, the same steps before and after, and the before/after of
     the test that was red before the fix: before shows the bug, after the fix;
   - new feature: the scenario and its video after only.
   A new feature with a screen also gets a screenshot of each state the scenario passes through.
   Numbers only from runs that happened; name the runs on request, never invent one. Where the
   recordings come from is below.
6. `remaining`: what is left, at most 3 leads (`blocks/leads.md`): partial misses with their counts, what
   fails for another reason (and whose task it is), and the findings of `/suwagent:agent-review`
   the change did not fix.
7. The last line: "Szczegóły na pytanie:" followed by what can be asked for (the runs, traces,
   the prompt or the diff before and after, the review findings, the exceptions this pull
   request added to the gate's configuration).

## Where the recordings come from

No test is run again: the tests already ran once, in CI. A recording the project's own recorder
makes is not a test run, and it is how a model's real behaviour is shown: a gate runs on stand-in
models, so CI never records what a real model does.

**Handed-over recordings win over searching.** When the caller (the project's ship flow, or the
user) names where the recordings are (folders with the after and the before recordings, or run
ids), use exactly those and do not search. A caller that says a run recorded nothing means
there is no recording for that side, and the rule for a screen without a recording (below)
applies. The After and Before rules that follow are what this skill does when it is started by
hand with no sources given.

- **After**: the recordings artifact (`proof-media` unless the project's AGENTS.md names another) of the pull request's last green CI run
  (`gh run list --branch <branch>`, then `gh run download <id> -n <artifact name>`).
- **Before**: the same artifact of the CI run that actually tested the tree of `master`'s
  head. Usually that is the last green run on `master` (`gh run list --branch master`, then
  `gh run download`). When that run skipped its tests because the tree had already passed on
  the pull request (a gate that stamps trees records this as a commit status), read the
  commit's statuses (`gh api repos/{owner}/{repo}/commits/<sha>/statuses`) and take the run
  the status's target URL names. A test that is new in this pull request has no before.
- **A project recorder**: when the project's AGENTS.md names a command that records the running
  product (a conversation, a screen walked through), it is the source for what CI cannot record,
  and above all for a real model's behaviour. Run it against the product of the branch, say in one
  line of `result` that the recording is local, not CI's, and on which model and setup it ran.
  Before that the product must run as the project says (AGENTS.md names how); the recorder's
  `--help` says what it needs.
  A recording walks what changes; a state that does not move is a screenshot, and a long page is
  scrolled to what it shows (`show-it.md`).
- Copy the files you show into `media/` next to the page, named after the page, and pass each
  in `files` when publishing.
- No recording of a screen the change added or changed (no e2e test walks it, the repository
  has none, and no project recorder can record it): the page still shows how it looks. Take screenshots of the real running product
  yourself, one per state of the scenario (`vdoc.py shot`, or this session's browser tool; see
  "Screenshots" in authoring.md), say in one line of `result` that they are your own and not
  CI's, and put the missing e2e test into `remaining`, because the boundary test is what
  records the proof. Never test data that is real customer data.
- No screen at all (an API, a CLI, a library): show the behaviour from the spec's scenarios as
  `steps`, with the real answers of a run that happened, and say in one line that there is
  nothing to record.
- Never invent a recording, a screenshot or an answer.

## Hand-off

Run `vdoc.py check` and clear its warnings, publish, `register`, add the link to the pull request
description (`gh pr edit --body`, keeping the rest of the body) when a pull request is open, and
return the link in one line.

Then the proof is a conversation (`details-on-request.md`): a question about a refusal case, a
number, a file or a why is answered in chat.
