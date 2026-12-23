<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/visual/board/img/readme/hero-dark.png">
  <img alt="suwagent, a Claude Code plugin: review your coding agent's work on visual pages, not walls of text. Spec → build → PR proof, a 🟢🟡🔴 status line, hooks that ask before a merge, docs before code. 7 kinds of page, 16 skills, 3 hooks, 0 accounts or API keys." src="docs/visual/board/img/readme/hero-light.png" width="100%">
</picture>

**New here, or lost? Read the one-page guide first:** [docs/guide.md](docs/guide.md): how a person works in five steps, and what the agent actually sees, what stops it and what is only a request. The same page in the browser: <https://claude.ai/artifact/DYhKHcTSKcTCosorShCWNs> (the owner's private artifact); its source is [docs/visual/board/guide.html](docs/visual/board/guide.html).

## Install

In a Claude Code session:

```
/plugin marketplace add Manomenu/suwalski-agent-plugin
/plugin install suwagent@suwalski-agent-plugin
```

Pick a scope (user scope gives it to you in every project), then type `/suwagent:` to see the skills.
Requirements: `git` and `python3` (standard library only).

The same marketplace also holds two mods for Claude Desktop and the Claude Code terminal, each installed on its own:
[kompas](plugins/kompas/README.md), a goal compass above the prompt (`/plugin install kompas@suwalski-agent-plugin`), and
[catppuccin](plugins/catppuccin/README.md), the Catppuccin theme (`/plugin install catppuccin@suwalski-agent-plugin`).

> [!NOTE]
> **The working agreement is the owner's.** Replies come in the language you write in, Polish or
> English, short, with pictures over prose. To change any of it, fork the repository and edit
> [`working-with-user.md`](plugins/suwagent/hooks/context/working-with-user.md)
> ([Make it yours](#make-it-yours)).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/visual/board/img/readme/why-dark.png">
  <img alt="Why. Without: the plan is 200 lines of chat; 'Done!' after code nobody ran; you read a diff to learn what changed; API calls from memory; every session starts from zero. With suwagent: a spec page with the promises, approved with one button; every answer ends with 🟢 🟡 🔴; a PR proof of what changed, before and after, read in a minute; official docs of the installed version; a session hook with the same working agreement everywhere." src="docs/visual/board/img/readme/why-light.png" width="100%">
</picture>

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/visual/board/img/readme/flow-dark.png">
  <img alt="One larger task: Spec (one living spec per feature: what and why, each criterion routed to a new spec, an existing spec or nowhere, criteria with ids, decisions; approve) → Build (only after approval, docs first, optionally autopilot or orchestrate, limit-guard) → Review and ship (agent-review reads the diff and its tests and names a guard per finding, pr-proof shows before and after, the project's ship flow is the only way to a pull request, you approve and merging asks you) → Recap for work that is not one pull request (goal closer?, done, decided without you, left for you), or recap deviations (only what differs from the spec). On a spec: comment on sections, answer questions, Approve or Request changes, Copy feedback for the agent. In git: plan, analysis, recap, proof and prototype pages in .gitignore, only the final spec and the roadmap committed. Every answer ends with a status line: 🟢 done, 🟡 pending, 🔴 waiting for you." src="docs/visual/board/img/readme/flow-light.png" width="100%">
</picture>

You don't have to remember any command: the agent offers each page in one line when a task is big
enough. Every page is a self-contained HTML file in `docs/visual/<kind>/`, and by
default also a private claude.ai artifact you can open and comment on from any device.

Every page opens goal first: the goal as an outcome for you, the facts this work changes, each marked as a fact (a
measurement, the docs, a contract), your decision with its reason, an assumption to check or the agent's proposal, and
what was questioned and removed; only then how. A recap judges whether the work
reached its goal or came closer, and which fixed rules and decisions held; the PR proof does the same in one line
of its result, under the goal and fixed points of its task part.

`/suwagent:visual-spec` first reads the living specs and routes each acceptance criterion on its own (a new spec, an existing spec, an edit or removal of an existing criterion, or nowhere), in a line of chat, so a feature's criteria don't all land in one new file by default; it waits only when a criterion would change or remove an existing promise. When `/suwagent:visual-spec` has written a spec, it checks it before the hand-off:
are the guardrails of its criteria at the public boundary and worth their cost, does its prose repeat a
criterion. The PR proof (`/suwagent:pr-proof`) is a short, calm story in STAR order (situation, goal, action, result, what remains), with the gate, the review path and what remains as state marks under the title and the evidence (before/after screenshots and recordings, steps or a table) as the result. It tells a reviewer which of two paths a finished change
takes: ordinary (read the spec; a separate agent reads the diff) or
careful (the same, as a pull request of its own that nothing else rides on, so it can be reverted alone), decided by a short always-careful list, not by a ladder of trust levels. Nobody reads the diff.
A reviewer reads what a task changed in the specs from the spec files' diff in the merge request, never a link to the living spec, which also
holds whatever other tasks added.

`/suwagent:agent-review` is that separate reviewer: the `reviewer` agent, which has no tool that edits
files, reads the diff against the spec and judges whether the tests of each criterion the diff touches
would go red if the behaviour broke. Its findings come back in chat, blockers first, each with
`file:line`, a severity, how it was proven and a `guard` (the lowest check that would have caught it),
scope beyond the spec included; what is not fixed goes into the PR proof's remaining part. It never
re-judges the concept.

A finished change goes to a pull request through the project's ship flow when it has one, as its `AGENTS.md` says; `/suwagent:pr-proof` is the page you read, and `agent-review` reads the diff for you.

`/suwagent:prototype-ui` shows three to five real looks of one screen on one page, for you to pick one by looking:
each is built in a throwaway copy of the app, from its own components, stylesheet and data, and shot as the app renders
it, never drawn as a sketch. The pick goes into the spec or the build.

`/suwagent:interactive-annotated-prototype` makes one you can click through before anything is built: the app's own components
with sample data, on one page, with short notes and arrows that you turn on and off. The notes follow the clicks, keep off
the controls where there is room, and on a phone come one at a time.

`/suwagent:analysis` asks whether a topic deserves the thinking at all. A verdict on top says first principles or analogy, then come the goals, each with
who set it and why, and what is fixed under it. First principles takes the idea through The Algorithm and compares the result with the usual way; analogy
skips that and judges whether the copied solution reaches each goal.

`/suwagent:visual-roadmap` keeps the project's goals on one living page: the goals only, each an outcome for you and
never a task, in the order you set (reached, the one we are at, the next, later ideas unordered). It is committed and
updated in the change that reaches a goal; every new task serves the goal we are at.

`/suwagent:visual-recap` is the hand-off of work that is not one pull request (an autopilot run across
repositories, a session with several pull requests, an investigation), read after being away: whether the goal is reached or closer, what is
done, what was decided without you (hardest to undo first) and what is left for you, under state marks
that say whether anything waits on you. One pull request gets its PR proof instead.
`/suwagent:visual-recap deviations` writes only where the build departs from the spec, each difference
with what was promised, what was built, why, and keep / fix / decide.

A spec page says what and why only, in the present tense: what the change replaces goes to its Rejected
approaches, so the text stays true after the merge. Each criterion on the page has a button that copies a prompt
asking an LLM how its tests guard it.

### Spec ↔ guardrails sync on the gate

A spec and the code drift apart quietly: a criterion is reworded, a test is deleted, and nothing
fails. suwagent ties them together with ids, so the project's gate fails the moment they drift.

1. **Every acceptance criterion has an id**, `AC-<feature>-<n>`, at the start of its item in the
   spec's `<section data-role="acceptance">`. `vdoc.py ids <spec>` assigns them and never reuses a
   number, not even one of a criterion dropped earlier (it reads the spec folder's git history).
   `vdoc.py check` fails on a criterion without an id, with two, or with an id another spec defines.
2. **Outside the spec, a criterion lives only as a guardrail** that names its id: a test (the id in
   its name or a trait), a lint rule or a config (a comment above the rule). Not as a checklist or
   a note. A criterion that no automated check can prove is reworded into plain description or
   dropped from the spec.
3. **The gate checks the link both ways** with `vdoc.py criteria`: it prints each criterion with every
   guardrail naming its id (kind, file:line) and fails, with the fix, on

   | Problem | Example message |
   | --- | --- |
   | a criterion no guardrail names | `AC-notes-2: no guardrail — name the id in a test, lint rule or config …` |
   | a guardrail naming an id no spec defines | `AC-notes-9 at tests/test_notes.py:4: no spec defines this criterion …` |
   | an id in a file no guardrail kind covers | `AC-notes-1 at src/notes/store.ts:12: not a guardrail …` |
   | a spec without one unique id per criterion | `docs/visual/spec/notes.html: a criterion without an id: "…"` |

   ```text
   $ python3 vdoc.py criteria --config criteria.json
   AC-notes-1       server test (xunit)          Tests/Notes/NoteEndpointsTests.cs:14
   AC-notes-1       e2e test (playwright)        Web/src/notes/NotesScreen.e2e.ts:4
   ```

**Set it up in a project.** The plugin owns the format; the project only says where its guardrails
live, in a `criteria.json` at its root (the first kind whose path globs match a file wins; prose and
files ignored by git are not read):

```json
{
  "specs": "docs/visual/spec",
  "prose": ["docs/**", "**/*.md"],
  "kinds": [
    { "kind": "unit test", "paths": ["tests/**/*.py"], "how": "the id in the test name" },
    { "kind": "lint (eslint)", "paths": ["eslint.config.js"], "how": "// <id> above the rule" }
  ]
}
```

Then the gate runs `vdoc.py criteria` **pinned by commit and SHA-256**: download
`https://raw.githubusercontent.com/Manomenu/suwalski-agent-plugin/<commit>/plugins/suwagent/scripts/vdoc.py`
into a cache, check the sum, run it. The installed plugin's copy changes with every update, and a CI
runner has no plugin, so a pinned file is what gives the same answer on a laptop and in CI.
[solid-dotnet-app-tpl](https://github.com/Manomenu/solid-dotnet-app-tpl) does exactly this in
`scripts/.internal/criteria.sh` (with `just criteria-update` to move the pin) and is the worked example.

What it cannot see: whether a guardrail would really fail when the behaviour breaks. That is what
the reviewer of `/suwagent:agent-review` judges for each criterion a change touches.

**What goes into git.** Recommended: only the final spec and the roadmap are committed; plans, analyses, recaps,
PR proof and prototype pages are working pages of one task and go in `.gitignore`. When the task is finished, the spec
is rewritten as if it had assumed the accepted deviations from the start, so the committed spec
describes what was built, with no history of how it got there.

```gitignore
# suwagent: working pages of one task
docs/visual/plan/
docs/visual/analysis/
docs/visual/recap/
docs/visual/proof/
docs/visual/prototype/
```

The agent offers to add these lines when it writes a recap, PR proof or plan page in a repository that doesn't
ignore them yet.

## The skills

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/visual/board/img/readme/skills-dark.png">
  <img alt="Visual documents: visual-spec (what and why), visual-recap (after work that is not one pull request: is the goal closer, what is done, what was decided without you, what is left for you), pr-proof (what changes for a user, before and after), prototype-ui (three to five real looks of a screen to pick from), interactive-annotated-prototype (a prototype to click through, with notes you turn on and off), visual-roadmap (the goals in order: reached, now, next), analysis (first principles or a known solution, judged against the goals), agent-review (a separate reviewer reads the diff and its tests; findings in chat, not the diff). Ways of working: mr-chain (you start it; stacked merge requests), autopilot (you start it), orchestrate (you start it; the main model decides, cheaper subagents do the volume), limit-guard (pauses near the plan's limits), mandatory-docs (automatic; official docs of the installed version), visual-readme (you start it), update (you start it)." src="docs/visual/board/img/readme/skills-light.png" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/visual/board/img/readme/choose-dark.png">
  <img alt="Which one, when: a typo or question → just done; details still open → visual-spec; 'do it without me' → autopilot; mostly reading, tests, mechanical edits → orchestrate; a long run on Pro/Max → limit-guard; work across several pull requests, finished → visual-recap; only what differs from the spec → visual-recap deviations; an idea nobody has questioned yet → analysis; a screen looks wrong but how it should look is open → prototype-ui; you want to click through an idea before it is built → interactive-annotated-prototype; a change is ready for review → agent-review; a feature too big for one merge request → mr-chain; the README is a wall of text → visual-readme." src="docs/visual/board/img/readme/choose-light.png" width="100%">
</picture>

All skills are invoked as `/suwagent:<name>`. The agent starts `autopilot`, `orchestrate`, `mr-chain`, `visual-readme` and `update` only when you ask
for them, by name or in plain words; you can also type the command yourself.

`/suwagent:mr-chain` delivers a feature as stacked merge requests (`SR-108-01-…`, `SR-108-02-…`, each
targeting the previous one): it splits the work into MRs that review on their own, puts every fix on
the earliest branch that has its code, merges down instead of rebasing, and pushes the whole chain
only when you say so. It builds the whole chain first and runs tests only on the last branch; each
failure is fixed in the MR that owns the code and merged down. On a branch that is already part of a chain, the agent follows the same rules
without being asked.

The pictures in this README were made by `/suwagent:visual-readme`: panels on a board page,
drawn with the same styles as the visual document pages and rendered in both themes.

<details>
<summary><b>orchestrate</b> and <b>limit-guard</b>, inside</summary>

```mermaid
flowchart LR
  M["Main model<br/>plan · decisions · integration · review"]
  subgraph Wave["wave of ≤ 3 in parallel"]
    H1["haiku<br/>search, inventory, logs"]
    S1["sonnet<br/>edits, tests"]
    S2["sonnet<br/>edits, tests"]
  end
  M -->|"brief: goal, scope, commands,<br/>answer format, when to stop"| Wave
  Wave -->|"evidence: file:line, commands, results"| M
  M --> LG["limit-guard<br/>between waves"]
```

```mermaid
flowchart LR
  CC["Claude Code<br/>rate_limits 5h / 7d"] -->|JSON| TAP["status line:<br/>limits.py tap<br/>(your own status line keeps working)"]
  TAP --> F[("~/.claude/suwagent/<br/>rate-limits.json")]
  F --> ST["limits.py status"] --> AG{"agent"}
  AG -->|OK| GO["continues"]
  AG -->|PAUSE| W["finishes the current step,<br/>waits for the reset"]
  AG -->|UNKNOWN| NG["works without the guard<br/>(says so once)"]
```

limit-guard needs a one-time `/suwagent:limit-guard setup`, which adds the status line tap.

</details>

## What is enforced, measured and cleaned

Some of the working agreement is code, not a request to the model. Two hooks, a watch script and a read-only agent
(`hooks/hooks.json`, `scripts/`, `agents/`), each with unit tests:

| Mechanism | What it does |
| :- | :- |
| `guard-merge.py`, PreToolUse on Bash | `gh pr merge` without `--auto`, `glab mr merge`, `git merge` on `master`/`main`, a push to `master`/`main` and any force-push (`--force`, `-f`, `--force-with-lease`, `+ref`) make Claude Code **ask you**, with one sentence of reason. `gh pr merge --auto` is not asked again: you said yes to the PR proof in the conversation, and only Claude Code's permission flow (auto mode) sees it; the hook hands the agent the line that starts `merge-watch.py` in the background. Reads (`git log`, `gh pr view`) and everything else pass untouched. |
| `merge-watch.py`, started by the agent after `gh pr merge --auto` | Watches the pull request until GitHub merged it. A conflict, a red check, auto-merge turned off, or ten minutes with nothing running and no merge end it with one line saying what stops the merge and the fix, so the agent fixes it and watches again instead of leaving it to wait unseen. A branch only behind its base is updated and the watch goes on. |
| `stop-visual-check.py`, Stop | A page in `docs/visual/<kind>/` that is new or changed and fails `vdoc.py check` does not end the turn: the problems and the fix go back to the agent, once per stop. Nothing happens outside a git repository or when no page changed. |
| `reviewer` agent | The subagent of `agent-review` has an allowlist of tools without Edit, Write and NotebookEdit. It can only report. |
| `recorder` agent | Makes all the screenshots and recordings of a page in one go on a cheaper model; the main model chooses what to show and writes the notes. |
| Tests of this repository | A rule stated in two plugin files, and a README that names a skill that is gone, misses one or counts wrong, fail the build. |

**Review to guard.** Every `agent-review` finding names the `guard` that would have caught it before
review: a type, a lint rule, a test at the public boundary, a hook, a guard of the project's gate, or none. The
review counts the candidates; the project's ship flow hands the list back to you, and you decide
which become rules. A new rule goes as low as it can.

**Works well with.** Use suwagent together with [suwgate](https://github.com/Manomenu/suwgate), the quality gate and ship flow.

## Settings and privacy

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/visual/board/img/readme/settings-dark.png">
  <img alt="Settings in /plugin → Installed → suwagent → Configure options: 'How to work with me' is always on; switches for Suggest a spec and a recap, Offer the bigger version, Status line, Read the docs before coding (all on by default); Where visual documents go: artifact (default: local HTML plus a private claude.ai artifact) or local (nothing leaves the machine, for client repositories)." src="docs/visual/board/img/readme/settings-light.png" width="100%">
</picture>

- An artifact is private until you share it; its link is recorded in `docs/visual/<kind>/claude-artifacts.md`.
- Diagrams are drawn into the page when it is written (`vdoc.py diagrams`, which loads a pinned Mermaid from cdn.jsdelivr.net in a headless Chrome or Firefox); the reader's page loads only highlight.js from a public CDN, and offline it still reads.
- `limit-guard` keeps a usage snapshot in `~/.claude/suwagent/rate-limits.json`. No accounts or API keys.

## Make it yours

The working agreement is plain Markdown that a `SessionStart` hook adds to every session
(on start, `/clear` and compaction):

| File | Part |
| :- | :- |
| [`working-with-user.md`](plugins/suwagent/hooks/context/working-with-user.md) | language, length, pictures over prose, no raw code, first principles, honest status (always on) |
| [`first-principles.md`](plugins/suwagent/hooks/context/first-principles.md) | how to reason from first principles instead of "as always": when to copy instead, the five steps (goal as an outcome, facts apart from assumptions), The Algorithm in its order, who set each requirement, five questions that find an assumption, where it stops; read by the agent before it proposes an approach (the rule itself is one line of `working-with-user.md`) |
| [`engineering.md`](plugins/suwagent/hooks/context/engineering.md) | how code is written: 19 rules, each with a yes/no test (data shape first, one owner per state, validate at the boundary, delete first, safe to run twice, a test must be able to fail); read by the agent before it writes code and by the reviewer, which judges the diff against it |
| [`worker.md`](plugins/suwagent/hooks/context/worker.md) | the standing rules every subagent gets when it starts, through a `SubagentStart` hook: read the first-principles and engineering files, never ask the person, stop for what cannot be undone, say how each claim was established |
| [`workflow-map.md`](plugins/suwagent/hooks/context/workflow-map.md) | how a task runs, in five numbered steps; opens the session context |
| [`visual-workflow.md`](plugins/suwagent/hooks/context/visual-workflow.md) | when to offer each page, which way of working to recommend, and a pointer to the method |
| [`method.md`](plugins/suwagent/hooks/context/method.md) | the method, read by the agent when a task needs it (not printed at session start, which Claude Code caps at 10,000 characters): sizing, one living spec per feature, criteria as guardrails, contracts on boundaries, the gate, two review paths, brownfield order, where each thing lives in a repository |
| [`think-bigger.md`](plugins/suwagent/hooks/context/think-bigger.md) | asked for a piece of a larger goal, the agent offers the whole goal in one line |
| [`quick-recap.md`](plugins/suwagent/hooks/context/quick-recap.md) | the 🟢 🟡 🔴 status line |
| [`mandatory-docs.md`](plugins/suwagent/hooks/context/mandatory-docs.md) | docs before code |

Fork the repository, change `working-with-user.md`, and install from your fork with
`/plugin marketplace add <you>/suwalski-agent-plugin`.

## Updates and removal

<details>
<summary>Auto-update, update now, disable, uninstall</summary>

Your installed copy is cached and does not change on its own.

| | |
| :- | :- |
| **Auto-update** | `/plugin` → **Marketplaces** → `suwalski-agent-plugin` → **Enable auto-update** (off by default for third-party marketplaces); the new version loads in the next session or after `/reload-plugins` |
| **Update now** | `/suwagent:update` runs the update commands for you; or `/plugin` → **Installed** → suwagent → **Update now**; or `claude plugin update suwagent@suwalski-agent-plugin` |
| **Turn off** | `claude plugin disable suwagent@suwalski-agent-plugin` |
| **Remove** | `claude plugin uninstall suwagent@suwalski-agent-plugin`; your pages in `docs/visual/` stay |

`plugin.json` has no `version` on purpose, so every pushed commit is a new version.
Plugins installed on your machine are not loaded in cloud sessions (claude.ai/code).

</details>

## Troubleshooting

<details>
<summary>Common problems</summary>

| Symptom | Fix |
| :- | :- |
| `/suwagent:` skills don't show up | `/reload-plugins`; if still missing, see the **Errors** tab in `/plugin` |
| No spec offers or status line | check **Configure options**, then start a new session (the hook runs at session start) |
| Diagrams show as source text | the page was not drawn yet: run `vdoc.py diagrams <page>` (`check` says so) |
| limit-guard says `UNKNOWN` | run `/suwagent:limit-guard setup` once; until then the agent works without the guard |
| A page looks broken | `python3 plugins/suwagent/scripts/vdoc.py check <page.html>` lists what is wrong, text sticking out of its box included (rendered in a headless browser) |
| `check` says `layout not checked` | install Chrome, Chromium, Edge or Firefox; without one the layout is not checked and the page still passes |
| A published page has no "Changes against" button | `check` prints a `PUBLISH` copy only when the page differs in what a reader sees from the base branch; when your changes merge into another branch than the remote's default, run `git config suwagent.diffBase <branch>` once |

</details>

## Develop

<details>
<summary>Commands and repository layout</summary>

```bash
claude --plugin-dir ./plugins/suwagent        # try local changes without installing
claude plugin validate .                      # check the marketplace and the plugin
python3 -m unittest discover -s tests         # the tests CI runs, about ten seconds
git config core.hooksPath .githooks           # once per clone: a push is refused while they are red
python3 plugins/suwagent/scripts/vdoc.py check docs/visual/board/readme.html
python3 plugins/suwagent/scripts/vdoc.py render docs/visual/board/readme.html   # redraw the README pictures
```

After editing the plugin in a running session, run `/reload-plugins`.

```
.claude-plugin/marketplace.json     the catalog: lists the plugins in this repository
plugins/suwagent/
  .claude-plugin/plugin.json        manifest: name, description, userConfig
  skills/visual-{spec,recap}/       the visual document skills (SKILL.md each)
  skills/visual-readme/             the README told in pictures, from a board page
  skills/mandatory-docs/            docs-before-code procedure
  skills/agent-review/ pr-proof/    the method around the pages
  skills/analysis/                  first principles or a known solution, judged against the goals
  skills/prototype-ui/              real looks of a screen to pick from
  skills/interactive-annotated-prototype/   a clickable prototype with notes to turn on and off
  agents/reviewer.md                the subagent of agent-review (it cannot edit)
  agents/recorder.md                makes the screenshots and recordings of a page
  skills/autopilot/ orchestrate/ limit-guard/   ways of working
  skills/mr-chain/                  a feature delivered as stacked MRs
  skills/update/                    updates the installed plugin
  shared/template.html              the page: CSS + JS that render every block
  shared/authoring.md               how a page is made, checked, published and handed over
  shared/rules/                     how every page reads: the words, the layout, the pictures
  shared/kinds/ shared/blocks/      a skeleton per page kind, and one small file per block
  shared/annotate.js                the notes and arrows vdoc.py annotate puts on a clickable prototype
  scripts/vdoc.py                   new / check / open / links / register / refresh / shot / render / diagrams / annotate
  scripts/limits.py                 status line tap and usage check for limit-guard
  scripts/session-context.sh        prints the working agreement, part by part
  scripts/guard-merge.py            PreToolUse: ask before a force-push or a merge that skips your yes
  scripts/merge-watch.py            keeps a pull request with auto-merge on until it is merged
  scripts/stop-visual-check.py      Stop: a failing visual page does not end the turn
  hooks/hooks.json                  SessionStart, PreToolUse, Stop
  hooks/context/*.md                the working agreement
docs/visual/board/                  the boards the README and guide pictures are rendered from
docs/visual/board/readme.html       the source of the README pictures → img/readme/<panel>-light/dark.png
```

To change a README picture, edit its section in `docs/visual/board/readme.html` and run the
`render` command above (Firefox or Chrome; `--only <id>` redraws one).

A `CLAUDE.md` inside a plugin is **not** loaded: always-on instructions go in a hook like the one
above, and instructions for a task go in a skill.

</details>

## Credits

Inspired by [BuilderIO/skills](https://github.com/BuilderIO/skills) (MIT, © Builder.io):
their visual plan and recap skills gave the idea for the visual documents, and the status line
and `mandatory-docs`, `autopilot`, `orchestrate` and `limit-guard` are adapted from
their `quick-recap`, `read-the-damn-docs`, `plow-ahead`, `efficient-frontier` and
`stay-within-limits`. Their visual skills need Builder's hosted Plans app; suwagent writes plain
HTML into the repository and publishes it as a claude.ai artifact, or keeps it local.

[MIT](LICENSE) © 2026 Piotr Gugnowski
