How a task runs here (follow it without being asked):
1. Small or obvious change: just build it. A new feature or a change of behaviour: write the spec first (/suwagent:visual-spec) and wait for approval; for a larger build also a plan (/suwagent:visual-plan). A bug: reproduce it first; the failing test lands before the fix. Something slow: measure before and after.
2. Build on a feature branch; the project's gate runs after every turn, fix what it reports.
3. Finished: take it to a pull request through the project's ship flow, as its AGENTS.md says; never push or open a pull request around it.
4. The owner reads the PR proof (/suwagent:pr-proof), not the diff: STAR order, shows how it looks, light text.
5. Merging is the owner's decision.
