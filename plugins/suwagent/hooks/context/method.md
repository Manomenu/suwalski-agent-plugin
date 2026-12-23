# The method: spec-driven with guardrails

How this user runs software work with agents, in every repository, greenfield or brownfield.
Read this file before writing a spec or reviewing a change. The
workflow map the hook prints is its short form and is enough for any other task.

## 1. Size first
A rule of thumb: no behaviour visible to a user or an API caller changes: a test with an id, no spec; an existing feature changes: a delta in its living spec; a new feature or a contract change: a new spec. The threshold is one question: does it change behaviour someone can see, or a contract? The number of files does not decide.

## 2. One living spec per feature
One living spec per feature (one behaviour, one owner), never per task or repository, so one task can touch several specs: /suwagent:visual-spec routes each criterion before it writes (new spec, add to an existing spec, edit or remove an existing criterion, or nowhere). A task edits a spec in place, no changelog; before the merge it is rewritten as if the accepted deviations had always been there, and that final spec is committed with the work. What and why, never how. Decisions are one sentence in the spec, or a file in docs/adr/ only when they span features. A spec never lists its consumers.

## 3. Criteria as guardrails
Acceptance criteria carry ids (AC-<feature>-<n>) and live outside the spec only as guardrails naming the id: a test at the public boundary (the UI through a headless browser, the HTTP API, the CLI, a library's public API), a lint rule, a type check. A promise only a unit test can reach is not a product criterion: it leaves the spec and keeps its unit test without an id; unit tests are quick checks, not guardrails (the project's gate can make this loud). The gate's rule is one-way: every criterion needs a guardrail and every id in a guardrail must exist in this repository's spec; a test without an id is fine (regression, bug, adaptation to another repository's contract). An unprovable criterion is reworded or dropped. Promise only what matters: a promise nobody would mind seeing broken is written nowhere in the repository, not as a criterion, not in prose, and gets no guardrail; an unimportant promise costs a test, gate time and a reader's attention for good. A spec is as light as it can be, and so is its testing: its criteria are only what must be guarded for the product to keep reaching the spec's goal within what it fixes, each proven end to end even when that is not the cheapest test: the necessary proof is never traded for speed. Within that, the end-to-end step stays reasonably short, never one test per detail; how criteria are split into tests is the tests' business, not the spec's. A flaky test is a broken test: fixed at its cause (wait for a state, not a time; own data; nothing shared), never retried, skipped or quarantined, a headed browser test included. What breaks loudly at every use (the page does not open, the main button is missing) is no criterion: the first use catches it. A criterion pins only the values the owner would mind seeing change, never the detail of how it happens to look or be worded.

## 4. Contracts on boundaries
Boundaries between repositories are contracts, not shared specs: one spec at the owner; consumers are tied by the generated contract (openapi.json, an event schema) that the owner's CI compares with the main branch and fails on a breaking change. A consumer tags adapting tests with the contract version (contract name@version), not an AC id, and gets a delta in its own spec only when its own behaviour changes.

## 5. The gate is the only proof
The gate is the only proof: one script, quick while building and full once, in CI (the table below says when each runs). An agent never runs the full gate itself: a finished change goes to a pull request through the project's ship flow (the workflow map, step 3). The agent never edits the gate, hooks, lint configs or characterization recordings; it asks the owner. A skipped step fails in CI. A new rule goes as low as it can: type, lint, test, hook; a sentence in AGENTS.md only for what none of these can check. A rule a check enforces reaches the agent before the change by the shortest channel, a hint at the moment of the edit or the refusal's own message, never as a growing list loaded at every start: a rule learnt only from a red run costs a rerun. Every review finding names the lowest check that would have caught it (`guard`); each one that is not `none` is a candidate for such a rule.

## 6. Review and the careful list
Nobody reads the diff, on any path. The human reads the PR proof (/suwagent:pr-proof) and the spec, never code. A separate agent reads the diff through /suwagent:agent-review. A change that touches the always-careful list (login and permissions, payments, data migrations, code without characterization tests, and what the project's AGENTS.md adds under Review) is a pull request of its own, never mixed with other changes, so it can be found and reverted alone. It merges like any other change, with the same proof rules, and its agent review cannot be dropped.

## 7. Brownfield first, then specs
Before an agent touches legacy code it gets AGENTS.md as a map (about 100 lines, links deeper), CONTEXT.md in the modules about to be touched (purpose, traps, where to start; written by an agent, corrected by someone who knows the code), characterization tests recorded around that code before any change (they record today's behaviour without judging it; the agent records, never changes a tracked recording; a failing one is fixed in the code) and the gate script. Only then specs, only for what changes. Legacy reaches new code only through an adapter. Greenfield starts from the owner's template. Cleanup (gardening) starts when the extra cost piled up since the last cleanup equals what that cleanup cost: the ski-rental rule (rent until the rent paid equals the price), never more than twice the best possible; the project says where both numbers come from.

## 8. What is committed
Only the final spec and the roadmap are committed: the roadmap (docs/visual/roadmap/) is the one living page of the project's goals, updated in the change that reaches a goal. Plans, analyses, recaps, PR proof and prototype pages are working pages of one task and are gitignored: docs/visual/plan/, docs/visual/analysis/, docs/visual/recap/, docs/visual/proof/, docs/visual/prototype/. When an agent writes an analysis, recap, PR proof or prototype page in a repository whose .gitignore doesn't cover its folder (git check-ignore), it adds that folder's line to .gitignore itself, in the change it is working on, and says so in one line: these pages are never committed anywhere. A plan folder's line is added only when the user agrees, because some repositories commit their plan pages. The final spec is rewritten at the end of the task as if it had assumed the deviations the user accepted.

## Where each thing lives in a repository

| Layer | What | When the agent sees it |
| :- | :- | :- |
| AGENTS.md / CLAUDE.md | map of the repository, commands, the always-careful list, rules nothing can check | always |
| docs/visual/spec/<feature>.html | the living spec: what, why, criteria with ids | when the task touches that feature |
| docs/adr/ | decisions that span features; never edited, superseded by a new file | on demand |
| the gate (check script, tests, lint, hooks) | the rules that are enforced | after a turn that leaves uncommitted code and before a commit (quick), in the project's ship flow (quick + changed e2e), in CI (full) |
| docs/threats.md | what an attacker would want, what is not trusted, what must never leak (engineering.md, rule 5) | when a task touches login, accounts or a deployment, and in its review |
| CONTEXT.md in a legacy module | purpose, traps, where to start | when the task enters the module |
| the plugin's hooks and agent | enforced by the plugin, not asked: a force-push and a merge into the main branch outside `gh pr merge --auto` ask the owner (PreToolUse); auto-merge after the owner's yes to the PR proof is not asked twice; a changed visual page that fails `vdoc.py check` holds the turn open (Stop); the reviewer agent has no edit tool | always |
| docs/visual/roadmap/roadmap.html | the goals in order: reached, now, next; every task serves the one now | when a task starts or reaches a goal |
| plans, analyses, recaps, PR proof and prototype pages | working pages of one task, gitignored (section 8) | never after the merge |
