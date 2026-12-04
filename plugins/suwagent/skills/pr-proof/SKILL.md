---
name: pr-proof
description: Write the PR proof of a pull request, the one page the user reads instead of the diff. It tells the change as a short linear story (situation, task, action, result, what remains) that is read top to bottom in a minute, and leaves the details for the reader to ask about. The result is shown by kind of change: screenshots and video before and after for a UI change, one scenario before and after for a behaviour change, an evaluation table before and after for a model's behaviour, the behaviour after for a new feature. Recordings come from CI (the recordings artifact of the pull request's CI run, named `proof-media` unless the project's AGENTS.md names another), never from rerunning the tests. A screen CI recorded nothing for is still shown, as the agent's own screenshots of the running product, said to be its own. It refuses a refactor, optimisation, performance or stability change, which has nothing to show.
when_to_use: Called by the project's ship flow after CI is green and the review is clean; or a developer working by hand asks for the page of a pull request or of the current branch, "pr-proof", "dowód PR", "pokaż przed i po".
argument-hint: "[pull request number | empty for the current branch's] [recordings: folders of the after and before recordings, or run ids]"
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

## What the owner expects of every proof page

Four things, and every rule below serves one of them:

1. **STAR order**: situation, task, action, result, what remains. Always, all visible.
2. **You see how it looks**: the screens before and after, the recordings, the scenario. The
   evidence is shown whole, never trimmed to make the page shorter.
3. **The text is light**: a few short sentences per section, no details.
4. **The rest is a conversation**: the owner asks for more in chat and gets a short answer there.

## Refuse first

Read the kind of change from the diff against the merge-base with `master`:

| The diff | Kind | PR proof |
| :- | :- | :- |
| a spec in `docs/visual/spec/` added | new feature | after only |
| a spec edited | behaviour | one scenario, before and after |
| snapshots of the `visual` step changed, specs not | UI | screenshots and video, before/after |
| neither | refactor, optimisation, performance, stability | none: "behaviour unchanged" |

Code that visibly changes behaviour while no spec changed is a contradiction: say so and stop.
A refactor, optimisation, performance or stability change gets no page: say so in one line,
with the reason ("no spec and no snapshot changed: behaviour unchanged"), and stop.

## How it reads

One story in STAR order (situation, task, action, result, what remains), read top to bottom in
about a minute, in the language of the conversation. The light rule is about TEXT: every prose
paragraph is at most 2 short sentences, every list outside the evidence at most 3 bullets, and
the prose of the whole page at most 250 words. Every sentence is about what a user, a client or
a caller of the product sees, never about the code or the process. The evidence in `result` is
not counted and is not trimmed: the reader should SEE how it looks, so show the screenshots,
recordings, steps or table the kind of change calls for. No details, no collapsed parts, no
lists of tests, no file names, no numbers that are not the evidence, no diffs, no code, no list
of commits, no restating the spec. Anything else the reader wants, they ask for in the
conversation: the last line names what can be asked for. The look is calm: one narrow column,
no cards, no table of contents, colour only on the state marks in the header. `vdoc.py check`
enforces the order and warns when the text runs long or `result` has no evidence.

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
5. `result`: the evidence, by kind of change; each piece is opened by one short sentence
   saying what it shows:
   - UI: a `media-pair` per screen that changed (screenshot, and the video of the e2e test that
     walks it), before and after;
   - behaviour: one real interaction as `steps`, the same steps before and after, and the
     `media-pair` of its video;
   - a model's behaviour (a prompt, an agent, a writer): a `table` of the evaluation before and
     after (the setup and the number of runs in one line above it), then the checks that guard
     exactly the promised behaviour, run by run; a hand count of real answers when one exists;
   - new feature: the scenario and its video after only.
   A new feature with a screen also gets a screenshot of each state the scenario passes through.
   Numbers only from runs that happened; name the runs on request, never invent one. Evidence is
   looked at, not read: the light rule above does not count it, and the recordings are shown in
   full (see "Where the recordings come from").
6. `remaining`: what is left, at most 3 bullets: partial misses with their counts, and what
   fails for another reason (and whose task it is). One line ("Nic") when nothing remains.
7. The last line: "Szczegóły na pytanie:" followed by what can be asked for (the runs, traces,
   the prompt or the diff before and after, the agent-review page, the exceptions this pull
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

Then the proof is a conversation. When the owner asks about something the page left out (a
refusal case, a number, a file, why), answer in chat in a few lines from what you have: the runs,
the diff, the spec, the review page. Do not rewrite the page to hold the answer, and do not put
the detail on the page next time either; change the page only when the owner asks for that.
