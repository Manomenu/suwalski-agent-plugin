How a task runs here (follow it without being asked):
1. Small or obvious change: just build it. A new feature or a change of behaviour: write the spec first (/suwagent:visual-spec) and wait for approval. A bug: reproduce it first; the failing test lands before the fix. Something slow: measure before and after.
2. Build on a feature branch; the project's gate runs after every turn, fix what it reports.
3. Finished: take it to a pull request through the project's ship flow, as its AGENTS.md says; never push or open a pull request around it.
4. The owner reads the PR proof (/suwagent:pr-proof), not the diff: STAR order, shows how it looks, light text.
5. Merging: the agent merges; the owner never has to click it. A merge is allowed once the owner agrees with the PR proof, when the change has no PR proof, or when the owner said not to wait for them. Once allowed, the agent runs `gh pr merge --auto` (the repository's merge method) at once, so GitHub merges on a green CI, and says so; a pull request whose PR proof the owner has not agreed with never gets it. The project's AGENTS.md wins where it says otherwise.
