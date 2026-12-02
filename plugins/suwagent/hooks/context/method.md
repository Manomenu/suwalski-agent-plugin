# The method: spec-driven with guardrails

How this user runs software work with agents, in every repository, greenfield or brownfield.
The SessionStart hook points here; read this file at the start of any task bigger than a
one-liner, and before writing a spec, a plan, a guardrails page or a review.

## 1. Size first
/suwagent:task-triage proposes S (no behaviour visible to a user or an API caller changes: a ticket and a test, no spec), M (an existing feature's behaviour changes: a delta in its living spec) or L (a new feature or a contract change: spec and plan); the user confirms in a word. The threshold is one question: does it change behaviour someone can see, or a contract? The number of files does not decide.

## 2. One living spec per feature
One living spec per feature (one behaviour, one owner), never per task or repository, so one task can touch several specs: on M and L, /suwagent:task-triage also routes each criterion before the spec is written (new spec, add to an existing spec, edit or remove an existing criterion, or nowhere) and the user confirms. A task edits a spec in place, no changelog; before the merge it is rewritten as if the accepted deviations had always been there, and that final spec is committed with the work. What and why, never how. Before it hands a spec over, /suwagent:visual-spec checks that the guardrails of its criteria are at the public boundary and fast enough to be worth their cost, and that no prose restates or replaces a criterion; whether a spec should exist at all is answered by task-triage, before it is written. Decisions are one sentence in the spec, or a file in docs/adr/ only when they span features. A spec never lists its consumers.

## 3. Criteria as guardrails
Acceptance criteria carry ids (AC-<feature>-<n>) and live outside the spec only as guardrails naming the id: a test at the public boundary (the UI through a headless browser, the HTTP API, the CLI, a library's public API), a lint rule, a type check. That boundary test is the one CI records for the PR proof. A promise only a unit test can reach is not a product criterion: it leaves the spec and keeps its unit test without an id; unit tests are quick checks, not guardrails (suwgate's `boundaryOnly` setting of `criteria-ran` makes this loud). The gate's rule is one-way: every criterion needs a guardrail and every id in a guardrail must exist in this repository's spec; a test without an id is fine (regression, bug, adaptation to another repository's contract). An unprovable criterion is reworded or dropped.

## 4. Contracts on boundaries
Boundaries between repositories are contracts, not shared specs: one spec at the owner; consumers are tied by the generated contract (openapi.json, an event schema) that the owner's CI compares with the main branch and fails on a breaking change. A consumer tags adapting tests with the contract version (contract name@version), not an AC id, and gets a delta in its own spec only when its own behaviour changes.

## 5. The gate is the only proof
The gate is the only proof: one script, --quick in the hook after every agent turn within a hard budget of about 20 s, and the full gate once, in CI. An agent never runs the full gate itself: a finished change goes through /suwagent:ship, which simplifies it, runs `suwgate ship` (the quick gate and the changed e2e tests; it writes the ship record), pushes, waits for CI and fixes a red run. suwgate's pre-push and PreToolUse hooks refuse a push or a pull request without a ship record for the commit, so ship is the only way to a pull request. The agent never edits the gate, hooks, lint configs or characterization recordings; it asks the owner. A skipped step fails in CI. A new rule goes as low as it can: type, lint, test, hook; a sentence in AGENTS.md only for what none of these can check. Every review finding names the lowest check that would have caught it (`guard`); each one that is not `none` is a candidate for such a rule.

## 6. Two review paths
Review has two paths; on both the human reads the PR proof (/suwagent:pr-proof: a one-minute story, situation, task, action, specs, how the criteria are checked, result, what remains; the result is before/after screenshots and video for a UI change, one scenario before and after for a behaviour change, an evaluation table before and after for a model's behaviour, the behaviour after for a new feature; none for a refactor; details on request), the spec and the guardrails page, never the test code. The PR proof says which path: ordinary (spec, guardrails page, recap; a separate agent reads the diff through /suwagent:agent-review) or careful (the human also reads the diff, in the files the PR proof names) when the change touches the always-careful list: login and permissions, payments, data migrations, code without characterization tests, and what the project's AGENTS.md adds under Review. Guardrails and review pages are written by an agent that did not write the code and are valid until the merge request closes.

**What a reviewer reads of the spec.** A living spec is a bad review link in a team: it holds everything other tasks added since. The reviewer reads what the task changed in the specs from the spec files' diff in the merge request, never a link to the living spec.

## 7. Brownfield first, then specs
Before an agent touches legacy code it gets AGENTS.md as a map (about 100 lines, links deeper), CONTEXT.md in the modules about to be touched (purpose, traps, where to start; written by an agent, corrected by someone who knows the code), characterization tests recorded around that code before any change (they record today's behaviour without judging it; the agent records, never changes a tracked recording; a failing one is fixed in the code) and the gate script. Only then specs, only for what changes. New things grow as separate projects in the same solution, one per group of features, with a boundary enforced by an architecture test or analyzer, not as folders in existing projects and not as microservices; legacy reaches a module only through an adapter. Greenfield starts from the owner's template.

## 8. What is committed
Only the final spec is committed. Plans, recaps, guardrails, review and PR proof pages are working pages of one task and are gitignored: docs/visual/plan/, docs/visual/recap/, docs/visual/guardrails/, docs/visual/review/, docs/visual/proof/. When an agent writes one in a repository whose .gitignore doesn't cover it (git check-ignore), it recommends those lines in one line (as visual-workflow.md says) and adds them only when the user agrees. The final spec is rewritten at the end of the task as if it had assumed the deviations the user accepted.

## Where each thing lives in a repository

| Layer | What | When the agent sees it |
| :- | :- | :- |
| AGENTS.md / CLAUDE.md | map of the repository, commands, the always-careful list, rules nothing can check | always |
| docs/visual/spec/<feature>.html | the living spec: what, why, criteria with ids | when the task touches that feature |
| docs/adr/ | decisions that span features; never edited, superseded by a new file | on demand |
| the gate (check script, tests, lint, hooks) | the rules that are enforced | after every turn (quick), in /suwagent:ship (quick + changed e2e), in CI (full) |
| CONTEXT.md in a legacy module | purpose, traps, where to start | when the task enters the module |
| the plugin's hooks and agent | enforced by the plugin, not asked: a merge into the main branch and a force-push ask the owner (PreToolUse); a changed visual page that fails `vdoc.py check` holds the turn open (Stop); the reviewer agent has no edit tool | always |
| plans, recaps, guardrails, review and PR proof pages | working pages of one task, gitignored (section 8) | never after the merge |

## 9. What suwgate offers besides the gate
- `guardSets` in `suwgate.yml`: guards of no set are the mechanism and always run; the set `stack` holds the owner's stack rules. No key runs every set, `guardSets: []` only the mechanism. The agent never edits `suwgate.yml`.
- `suwgate stats [--days n]`: what the gate caught and how long it took, from a local history of runs. Read it before proposing a guard or calling one useless.
- `suwgate doctor`: checks that the main branch only takes a change whose gate passed in CI. Read-only; the owner fixes what it reports.
- Holdout scenarios: tests outside the repository, run only in CI (step `holdout`). The agent can neither read nor edit them and sees only the names of the failed scenarios. The fix is always in the behaviour, never a request to see or change a scenario. A criterion that matters most can have one besides its guardrail.
