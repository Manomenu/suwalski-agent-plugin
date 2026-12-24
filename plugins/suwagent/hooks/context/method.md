# The method: spec-driven with guardrails

What this user has settled about specs, criteria and what is committed, in every repository. Read it before writing a spec
or reviewing a change; the workflow map the session starts with is enough for any other task.

## 1. Size first
Does the change alter behaviour someone can see, or a contract? No: a test, no spec. An existing feature: a delta in its living spec. A new feature or contract: a new spec. The number of files does not decide.

## 2. One living spec per feature
One living spec per feature (one behaviour, one owner), never per task or repository. A task edits a spec in place, no changelog; before the merge it is rewritten as if the accepted deviations had always been there. What and why, never how. A decision is one sentence in the spec, or a file in docs/adr/ (never edited, superseded by a new one) only when it spans features. A spec never lists its consumers.

## 3. Criteria as guardrails
Acceptance criteria carry ids (AC-<feature>-<n>) and live outside the spec only as guardrails naming the id: a test at the public boundary (the UI through a headless browser (a real one only for how it looks), the HTTP API, the CLI, a library's public API), a lint rule, a type check. The rule is one-way: every criterion needs a guardrail; a test without an id is fine. A promise only a unit test can reach, or nothing can prove, is no criterion: reword it, or ask the owner before you drop it. Promise only what matters: a promise nobody would mind seeing broken is written nowhere in the repository. What breaks loudly at every use is no criterion either, and a criterion pins only the values the owner would mind seeing change. A spec is as light as it can be, and so is its testing: each criterion is proven end to end even when that is not the cheapest test, and never one test per detail. A flaky test is a broken test: fixed at its cause, never retried, skipped or quarantined.

## 4. Contracts on boundaries
Between repositories there is a contract, not a shared spec: one spec at the owner, and a generated contract (openapi.json, an event schema) that the owner's CI compares with the main branch. A consumer tags its adapting tests with contract name@version, not an AC id.

## 5. The gate is the only proof
Quick while building, full once, in CI. An agent never runs the full gate itself and never edits the gate, hooks, lint configs or characterization recordings; it asks the owner. A new rule goes as low as it can: type, lint, test, hook; a sentence in AGENTS.md only for what none of these can check. It reaches the agent by the shortest channel, a hint at the edit or the refusal's own message, never as a growing list loaded at every start.

## 6. Review and the careful list
Nobody reads the diff: the human reads the PR proof and the spec, a separate agent reads the diff (/suwagent:agent-review). A change that touches the always-careful list (login and permissions, payments, data migrations, code without characterization tests, and what the project's AGENTS.md adds under Review) is a pull request of its own, so it can be found and reverted alone, and its agent review cannot be dropped.

## 7. Brownfield first, then specs
Before an agent touches legacy code it gets AGENTS.md as a map, CONTEXT.md in the modules about to be touched (purpose, traps, where to start), characterization tests recorded before any change (today's behaviour, not judged; a failing one is fixed in the code) and the gate script. Only then specs, only for what changes. Legacy reaches new code only through an adapter. Greenfield starts from the owner's template (solid-dotnet-app-tpl). Cleanup starts when the extra cost piled up since the last cleanup equals what that cleanup cost: the ski-rental rule.

## 8. What is committed
Only the final spec and the roadmap are committed. Plans, analyses, recaps, PR proof and prototype pages are working pages of one task and are gitignored: docs/visual/plan/, docs/visual/analysis/, docs/visual/recap/, docs/visual/proof/, docs/visual/prototype/. When an agent writes one in a repository whose .gitignore doesn't cover its folder (git check-ignore), it adds that folder's line itself, in the change it is working on, and says so in one line; a plan folder's line only when the user agrees, because some repositories commit their plans.
