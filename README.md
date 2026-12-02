<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/visual/board/img/readme/hero-dark.png">
  <img alt="suwagent, a Claude Code plugin: review your coding agent's work on visual pages, not walls of text. Spec → plan → recap, a 🟢🟡🔴 status line, hooks that ask before a merge, docs before code. 6 kinds of page, 15 skills, 3 hooks, 0 accounts or API keys." src="docs/visual/board/img/readme/hero-light.png" width="100%">
</picture>

**New here, or lost? Read the one-page guide first:** [docs/guide.md](docs/guide.md): how a person works with suwagent and suwgate in five steps, and what the agent actually sees, what stops it and what is only a request. The same page in the browser: <https://claude.ai/artifact/DYhKHcTSKcTCosorShCWNs> (the owner's private artifact); its source is [docs/visual/board/guide.html](docs/visual/board/guide.html).

## Install

In a Claude Code session:

```
/plugin marketplace add Manomenu/suwalski-agent-plugin
/plugin install suwagent@suwalski-agent-plugin
```

Pick a scope (user scope gives it to you in every project), then type `/suwagent:` to see the skills.
Requirements: `git` and `python3` (standard library only).

> [!NOTE]
> **The working agreement is the owner's.** Replies come in the language you write in, Polish or
> English, short, with pictures over prose. To change any of it, fork the repository and edit
> [`working-with-user.md`](plugins/suwagent/hooks/context/working-with-user.md)
> ([Make it yours](#make-it-yours)).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/visual/board/img/readme/why-dark.png">
  <img alt="Why. Without: the plan is 200 lines of chat; 'Done!' after code nobody ran; you read a diff to learn what changed; API calls from memory; every session starts from zero. With suwagent: a plan page approved with one button; every answer ends with 🟢 🟡 🔴; a recap with roles, a real scenario and the spec's criteria; official docs of the installed version; a session hook with the same working agreement everywhere." src="docs/visual/board/img/readme/why-light.png" width="100%">
</picture>

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/visual/board/img/readme/flow-dark.png">
  <img alt="One larger task: Spec (one living spec per feature: what and why, each criterion routed to a new spec, an existing spec or nowhere, criteria with ids, decisions and rejected approaches; approve) → Plan (how, approve) → Build (only after approval, docs first, optionally autopilot or orchestrate, limit-guard) → Recap (what was built, criteria checked, the guardrails page: does each criterion have a check that fails), or recap deviations (only what differs) → Review and ship (agent-review reads the diff and names a guard per finding, pr-proof shows before and after, ship is the only way to a pull request, you approve and merging asks you). On every page: comment, answer questions, Approve or Request changes, Copy feedback for the agent. In git: plan, recap, guardrails, review and proof pages in .gitignore, only the final spec committed. Answers end with a status line: 🟢 done, 🟡 pending, 🔴 waiting for you." src="docs/visual/board/img/readme/flow-light.png" width="100%">
</picture>

You don't have to remember any command: the agent offers each page in one line when a task is big
enough. Every page is a self-contained HTML file in `docs/visual/<spec|plan|recap|guardrails|review|proof>/`, and by
default also a private claude.ai artifact you can open and comment on from any device.

`/suwagent:visual-spec` first reads the living specs and routes each acceptance criterion on its own (a new spec, an existing spec, an edit or removal of an existing criterion, or nowhere), in a line of chat, so a feature's criteria don't all land in one new file by default; it waits only when a criterion would change or remove an existing promise. When `/suwagent:visual-spec` has written a spec, it checks it before the hand-off:
are the guardrails of its criteria at the public boundary and worth their cost, does its prose repeat a
criterion. The PR proof (`/suwagent:pr-proof`) is a short, calm story in STAR order (situation, task, action, result, what remains), with the gate, the review path and what remains as state marks under the title and the evidence (before/after screenshots and recordings, steps or a table) as the result. It tells a reviewer which of two paths a finished change
takes: ordinary (read the spec, the guardrails page and the recap; a separate agent reads the diff) or
careful (read the diff too), decided by a short always-careful list, not by a ladder of trust levels.
A reviewer reads what a task changed in the specs from the spec files' diff in the merge request, never a link to the living spec, which also
holds whatever other tasks added.

`/suwagent:agent-review` is that separate reviewer: the `reviewer` agent, which has no tool that edits
files, reads the diff against the spec; the session writes `docs/visual/review/` from its report,
findings with `file:line`, a severity and a `guard` (the lowest check that would have caught it), scope
beyond the spec included, and never re-judges the concept.

`/suwagent:ship` takes a finished change to a pull request in a subagent of its own: simplify,
`suwgate ship`, push, CI, `agent-review`, then `/suwagent:pr-proof`. It is the only way to a pull
request, and it never merges.

`/suwagent:visual-recap deviations` is the short alternative to a full recap: only where the build departs
from the spec, each difference with what was promised, what was built, why, and keep / fix / decide.
Use it when you know the spec and don't need the whole story.

`/suwagent:visual-guardrails` checks that the code can't drift away from the spec unnoticed: for every
acceptance criterion it finds the guardrail on your gate (CI, check script, pre-commit) that would fail
if the criterion broke — a unit, integration or e2e test, a lint rule, a type check — and then checks
that it is a good one: it asserts what the criterion promises, and for the key criteria the agent
breaks the behaviour in a throwaway worktree to see the guardrail go red. The page is a criterion → guardrail matrix (guarded, weak, off the gate, none,
manual only), and each gap gets a proposed guardrail with its kind, place and cost; you tick the ones
to add. `/suwagent:visual-guardrails all` checks every spec in `docs/visual/spec/` at once.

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
`/suwagent:visual-guardrails` checks before a merge.

**What goes into git.** Recommended: only the final spec is committed; plans, recaps,
guardrails, review and PR proof pages are working pages of one task and go in `.gitignore`. When the task is finished, the spec
is rewritten as if it had assumed the accepted deviations from the start, so the committed spec
describes what was built, with no history of how it got there.

```gitignore
# suwagent: working pages of one task
docs/visual/plan/
docs/visual/recap/
docs/visual/guardrails/
docs/visual/review/
docs/visual/proof/
```

The agent offers to add these lines when it writes a plan, recap, guardrails, review or PR proof page in a repository that doesn't
ignore them yet.

This is what one looks like — [the recap of this repository](docs/visual/recap/2026-10-25-suwagent-plugin.html), in Polish:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/recap-dark.png">
  <img alt="A real visual recap page: TL;DR, stats, a diagram of the plugin, and the feedback bar" src="docs/assets/recap-light.png" width="100%">
</picture>

## The skills

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/visual/board/img/readme/skills-dark.png">
  <img alt="Visual documents: visual-spec (what and why), visual-plan (how), visual-recap (what was built; deviations: only the differences from the spec), pr-proof (what changes for a user, before and after), visual-guardrails (criterion → guardrail matrix, judged by a separate agent that did not write the code), agent-review (a separate reviewer reads the diff; you read this page, not the diff). Ways of working: ship (simplify, suwgate ship, pull request, CI, review, PR proof; the only way to a pull request; never merges), mr-chain (you start it; stacked merge requests), autopilot (you start it), orchestrate (you start it; the main model decides, cheaper subagents do the volume), limit-guard (pauses near the plan's limits), mandatory-docs (automatic; official docs of the installed version), visual-readme (you start it), garden (you or a schedule start it; a weekly run over docs, the gate's own numbers and unused guard candidates), update (you start it)." src="docs/visual/board/img/readme/skills-light.png" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/visual/board/img/readme/choose-dark.png">
  <img alt="Which one, when: a typo or question → just done; details still open → visual-spec; requirements clear → visual-plan; 'do it without me' → autopilot; mostly reading, tests, mechanical edits → orchestrate; a long run on Pro/Max → limit-guard; work finished → visual-recap; only what differs from the spec → visual-recap deviations; is the spec really guarded on the gate → visual-guardrails; a change is ready for review → agent-review; the change is built and committed → ship, then pr-proof; once a week → garden; a feature too big for one merge request → mr-chain; the README is a wall of text → visual-readme." src="docs/visual/board/img/readme/choose-light.png" width="100%">
</picture>

All skills are invoked as `/suwagent:<name>`. The agent starts `autopilot`, `orchestrate`, `mr-chain`, `garden`, `visual-readme` and `update` only when you ask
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

Some of the working agreement is code, not a request to the model. Two hooks and a read-only agent
(`hooks/hooks.json`, `scripts/`, `agents/`), each with unit tests:

| Mechanism | What it does |
| :- | :- |
| `guard-merge.py`, PreToolUse on Bash | `gh pr merge`, `glab mr merge`, `git merge` on `master`/`main`, a push to `master`/`main` and any force-push (`--force`, `-f`, `--force-with-lease`, `+ref`) make Claude Code **ask you**, with one sentence of reason. Reads (`git log`, `gh pr view`) and everything else pass untouched. |
| `stop-visual-check.py`, Stop | A page in `docs/visual/<kind>/` that is new or changed and fails `vdoc.py check` does not end the turn: the problems and the fix go back to the agent, once per stop. Nothing happens outside a git repository or when no page changed. |
| `reviewer` agent | The subagent of `agent-review` has an allowlist of tools without Edit, Write and NotebookEdit. It can only report. |
| Tests of this repository | A rule stated in two plugin files, and a README that names a skill that is gone, misses one or counts wrong, fail the build. |

**Review to guard.** Every `agent-review` finding names the `guard` that would have caught it before
review: a type, a lint rule, a test at the public boundary, a hook, a suwgate guard, or none. The page
lists the candidates and the hand-off counts them; `ship` hands the list back to you, and you decide
which become rules. A new rule goes as low as it can.

**`/suwagent:garden`** is a weekly run you start or schedule, never the agent on its own: it finds
documentation that drifted from the repository, reads `suwgate stats` and `suwgate doctor`, and collects
guard candidates nobody acted on. It fixes documentation in small pull requests through `ship` and
lists the rest, ten lines at most. It never touches code, tests, the gate, hooks or specs. To schedule it
weekly, in Claude Code Desktop: **Code** → **Scheduled** → **New task**, instructions
`Run /suwagent:garden in this repository.`, **Only on this computer**, **Weekly**. The cloud
alternative (`/schedule weekly on Monday at 9:07, run /suwagent:garden`) needs the plugin in the cloud
session; the exact steps are in [`garden`](plugins/suwagent/skills/garden/SKILL.md).

**What `suwgate` offers besides the gate** (the agent is told in `method.md`, section 9):

| | |
| :- | :- |
| `guardSets` in `suwgate.yml` | guards of no set are the mechanism and always run; the set `stack` holds your stack rules; no key means every set, `guardSets: []` only the mechanism. The agent never edits `suwgate.yml`. |
| `suwgate stats [--days n]` | what the gate caught and how long it took, from a local history of runs; read before proposing a guard or calling one useless |
| `suwgate doctor` | checks that the main branch only takes a change whose gate passed in CI; read-only, you fix what it reports |
| holdout scenarios | tests outside the repository that run only in CI (step `holdout`); the agent sees only the names of the failed ones and fixes the behaviour, never asks to see the scenario |

## Settings and privacy

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/visual/board/img/readme/settings-dark.png">
  <img alt="Settings in /plugin → Installed → suwagent → Configure options: 'How to work with me' is always on; switches for Suggest spec → plan → recap, Status line, Read the docs before coding (all on by default); Where visual documents go: artifact (default: local HTML plus a private claude.ai artifact) or local (nothing leaves the machine, for client repositories)." src="docs/visual/board/img/readme/settings-light.png" width="100%">
</picture>

- An artifact is private until you share it; its link is recorded in `docs/visual/<kind>/claude-artifacts.md`.
- Pages load Mermaid and highlight.js from public CDNs; offline they still read, with diagram source in place of diagrams.
- `limit-guard` keeps a usage snapshot in `~/.claude/suwagent/rate-limits.json`. No accounts or API keys.

## Make it yours

The working agreement is plain Markdown that a `SessionStart` hook adds to every session
(on start, `/clear` and compaction):

| File | Part |
| :- | :- |
| [`working-with-user.md`](plugins/suwagent/hooks/context/working-with-user.md) | language, length, pictures over prose, no raw code, honest status (always on) |
| [`visual-workflow.md`](plugins/suwagent/hooks/context/visual-workflow.md) | when to offer each page, which way of working to recommend, and a pointer to the method |
| [`method.md`](plugins/suwagent/hooks/context/method.md) | the method, read by the agent when a task needs it (not printed at session start, which Claude Code caps at 10,000 characters): sizing, one living spec per feature, criteria as guardrails, contracts on boundaries, the gate, two review paths, brownfield order, where each thing lives in a repository |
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
| Diagrams show as source text | the page couldn't reach the Mermaid CDN (offline or blocked) |
| limit-guard says `UNKNOWN` | run `/suwagent:limit-guard setup` once; until then the agent works without the guard |
| A page looks broken | `python3 plugins/suwagent/scripts/vdoc.py check <page.html>` lists what is wrong |

</details>

## Develop

<details>
<summary>Commands and repository layout</summary>

```bash
claude --plugin-dir ./plugins/suwagent        # try local changes without installing
claude plugin validate .                      # check the marketplace and the plugin
python3 plugins/suwagent/scripts/vdoc.py check docs/visual/recap/2026-10-25-suwagent-plugin.html
python3 plugins/suwagent/scripts/vdoc.py render docs/visual/board/readme.html   # redraw the README pictures
```

After editing the plugin in a running session, run `/reload-plugins`.

```
.claude-plugin/marketplace.json     the catalog: lists the plugins in this repository
plugins/suwagent/
  .claude-plugin/plugin.json        manifest: name, description, userConfig
  skills/visual-{spec,plan,recap,guardrails}/  the visual document skills (SKILL.md each)
  skills/visual-readme/             the README told in pictures, from a board page
  skills/mandatory-docs/            docs-before-code procedure
  skills/agent-review/ ship/ pr-proof/   the method around the pages
  skills/garden/                    the weekly gardening run
  agents/shipper.md reviewer.md     the subagents of ship and agent-review (the reviewer cannot edit)
  skills/autopilot/ orchestrate/ limit-guard/   ways of working
  skills/mr-chain/                  a feature delivered as stacked MRs
  skills/update/                    updates the installed plugin
  shared/template.html              the page: CSS + JS that render every block
  shared/authoring.md               rules shared by the visual skills
  shared/components.md              the block catalog (HTML snippets)
  scripts/vdoc.py                   new / check / open / links / register / refresh / shot / render
  scripts/limits.py                 status line tap and usage check for limit-guard
  scripts/session-context.sh        prints the working agreement, part by part
  scripts/guard-merge.py            PreToolUse: ask before a merge or a force-push
  scripts/stop-visual-check.py      Stop: a failing visual page does not end the turn
  hooks/hooks.json                  SessionStart, PreToolUse, Stop
  hooks/context/*.md                the working agreement
docs/visual/                        visual documents of this repository (a real recap example)
docs/visual/board/readme.html       the source of the README pictures → img/readme/<panel>-light/dark.png
```

To change a README picture, edit its section in `docs/visual/board/readme.html` and run the
`render` command above (Firefox or Chrome; `--only <id>` redraws one).

A `CLAUDE.md` inside a plugin is **not** loaded: always-on instructions go in a hook like the one
above, and instructions for a task go in a skill.

</details>

## Credits

Inspired by [BuilderIO/skills](https://github.com/BuilderIO/skills) (MIT, © Builder.io):
`/visual-plan` and `/visual-recap` gave the idea for the visual documents, and the status line
and `mandatory-docs`, `autopilot`, `orchestrate` and `limit-guard` are adapted from
their `quick-recap`, `read-the-damn-docs`, `plow-ahead`, `efficient-frontier` and
`stay-within-limits`. Their visual skills need Builder's hosted Plans app; suwagent writes plain
HTML into the repository and publishes it as a claude.ai artifact, or keeps it local.

[MIT](LICENSE) © 2026 Piotr Gugnowski
