# The method: spec-driven with guardrails

How this user runs software work with agents, in every repository, greenfield or brownfield.
The SessionStart hook points here; read this file at the start of any task bigger than a
one-liner, and before writing a spec or reviewing a change.

## 1. Size first
A rule of thumb: no behaviour visible to a user or an API caller changes: a test with an id, no spec; an existing feature changes: a delta in its living spec; a new feature or a contract change: a new spec. The threshold is one question: does it change behaviour someone can see, or a contract? The number of files does not decide.

## 2. One living spec per feature
One living spec per feature (one behaviour, one owner), never per task or repository, so one task can touch several specs: /suwagent:visual-spec routes each criterion before it writes (new spec, add to an existing spec, edit or remove an existing criterion, or nowhere). A task edits a spec in place, no changelog; before the merge it is rewritten as if the accepted deviations had always been there, and that final spec is committed with the work. What and why, never how. Before it hands a spec over, /suwagent:visual-spec checks that the guardrails of its criteria are at the public boundary and fast enough to be worth their cost, and that no prose restates or replaces a criterion. Decisions are one sentence in the spec, or a file in docs/adr/ only when they span features. A spec never lists its consumers.

## 3. Criteria as guardrails
Acceptance criteria carry ids (AC-<feature>-<n>) and live outside the spec only as guardrails naming the id: a test at the public boundary (the UI through a headless browser, the HTTP API, the CLI, a library's public API), a lint rule, a type check. That boundary test is the one CI records for the PR proof. A promise only a unit test can reach is not a product criterion: it leaves the spec and keeps its unit test without an id; unit tests are quick checks, not guardrails (the project's gate can make this loud). The gate's rule is one-way: every criterion needs a guardrail and every id in a guardrail must exist in this repository's spec; a test without an id is fine (regression, bug, adaptation to another repository's contract). An unprovable criterion is reworded or dropped. Promise only what matters: a promise nobody would mind seeing broken is written nowhere in the repository, not as a criterion, not in prose, and gets no guardrail; an unimportant promise costs a test, gate time and a reader's attention for good.

## 4. Contracts on boundaries
Boundaries between repositories are contracts, not shared specs: one spec at the owner; consumers are tied by the generated contract (openapi.json, an event schema) that the owner's CI compares with the main branch and fails on a breaking change. A consumer tags adapting tests with the contract version (contract name@version), not an AC id, and gets a delta in its own spec only when its own behaviour changes.

## 5. The gate is the only proof
The gate is the only proof: one script, --quick in the hook after every agent turn within a hard budget of about 20 s, and the full gate once, in CI. An agent never runs the full gate itself: a finished change goes to a pull request through the gate tool's own ship flow when the project has one, as the project's AGENTS.md says: simplify, every step of the gate but the e2e tests that did not change, push, wait for CI, fix a red run. The agent never edits the gate, hooks, lint configs or characterization recordings; it asks the owner. A skipped step fails in CI. A new rule goes as low as it can: type, lint, test, hook; a sentence in AGENTS.md only for what none of these can check. Every review finding names the lowest check that would have caught it (`guard`); each one that is not `none` is a candidate for such a rule.

## 6. Two review paths
Review has two paths; on both the human reads the PR proof (/suwagent:pr-proof: a one-minute story in STAR order, situation, task, action, result, what remains; the result is before/after screenshots and video for a UI change, one scenario before and after for a behaviour change, an evaluation table before and after for a model's behaviour, the bug before and the fix after for a bug fix, the behaviour after for a new feature; none for a refactor; details on request) and the spec, never the test code. The PR proof says which path: ordinary (the spec; a separate agent reads the diff through /suwagent:agent-review) or careful (the human also reads the diff, in the files the PR proof names) when the change touches the always-careful list: login and permissions, payments, data migrations, code without characterization tests, and what the project's AGENTS.md adds under Review. The review is done by an agent that did not write the code, returns its findings in chat, and the findings not fixed go into the PR proof's remaining part.

**What a reviewer reads of the spec.** A living spec is a bad review link in a team: it holds everything other tasks added since. The reviewer reads what the task changed in the specs from the spec files' diff in the merge request, never a link to the living spec.

## 7. Brownfield first, then specs
Before an agent touches legacy code it gets AGENTS.md as a map (about 100 lines, links deeper), CONTEXT.md in the modules about to be touched (purpose, traps, where to start; written by an agent, corrected by someone who knows the code), characterization tests recorded around that code before any change (they record today's behaviour without judging it; the agent records, never changes a tracked recording; a failing one is fixed in the code) and the gate script. Only then specs, only for what changes. New things grow as separate projects in the same solution, one per group of features, with a boundary enforced by an architecture test or analyzer, not as folders in existing projects and not as microservices; legacy reaches a module only through an adapter. Greenfield starts from the owner's template.

## 8. What is committed
Only the final spec and the roadmap are committed: the roadmap (docs/visual/roadmap/) is the one living page of the project's goals, updated in the change that reaches a goal. Plans, recaps, PR proof and prototype pages are working pages of one task and are gitignored: docs/visual/plan/, docs/visual/recap/, docs/visual/proof/, docs/visual/prototype/. When an agent writes a recap, PR proof or prototype page in a repository whose .gitignore doesn't cover its folder (git check-ignore), it adds that folder's line to .gitignore itself, in the change it is working on, and says so in one line: these pages are never committed anywhere. A plan folder is only recommended in one line (as visual-workflow.md says) and added when the user agrees, because some repositories commit their plan pages. The final spec is rewritten at the end of the task as if it had assumed the deviations the user accepted.

## Where each thing lives in a repository

| Layer | What | When the agent sees it |
| :- | :- | :- |
| AGENTS.md / CLAUDE.md | map of the repository, commands, the always-careful list, rules nothing can check | always |
| docs/visual/spec/<feature>.html | the living spec: what, why, criteria with ids | when the task touches that feature |
| docs/adr/ | decisions that span features; never edited, superseded by a new file | on demand |
| the gate (check script, tests, lint, hooks) | the rules that are enforced | after every turn (quick), in the project's ship flow (quick + changed e2e), in CI (full) |
| CONTEXT.md in a legacy module | purpose, traps, where to start | when the task enters the module |
| the plugin's hooks and agent | enforced by the plugin, not asked: a merge into the main branch and a force-push ask the owner (PreToolUse); a changed visual page that fails `vdoc.py check` holds the turn open (Stop); the reviewer agent has no edit tool | always |
| docs/visual/roadmap/roadmap.html | the goals in order: reached, now, next; every task serves the one now | when a task starts or reaches a goal |
| plans, recaps, PR proof and prototype pages | working pages of one task, gitignored (section 8) | never after the merge |
