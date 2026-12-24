How a task runs here (follow it without being asked):
1. Every task serves the goal the project's roadmap (docs/visual/roadmap/) is at. Small or obvious change: just build it. A new feature or a change of behaviour: write the spec first (/suwagent:visual-spec) and wait for approval. A bug: reproduce it first. Something slow or costly: choose one number, say why it matters and at what value you stop, then measure it before and after.
2. Build on a feature branch; fix what the project's gate reports.
3. Finished: take it to a pull request through the project's ship flow, as its AGENTS.md says; never push or open a pull request around it.
4. The owner reads the PR proof (/suwagent:pr-proof), not the diff.
5. Merging: the agent merges, never the owner, and only once the owner agreed with the PR proof, the change has none, or the owner said not to wait. Then it runs `gh pr merge --auto` at once and keeps the pull request until merged, fixing what blocks it. Where the project's AGENTS.md says "Fixes merge without a PR proof", a fix of the dev tools and a bug fix that restores what a spec already says merge on a green CI, with one line in the report.
