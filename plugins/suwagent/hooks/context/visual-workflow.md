This user reviews agent work through visual HTML pages instead of long chat text: /suwagent:visual-spec (what and why), /suwagent:visual-plan (how), /suwagent:visual-recap (what was built and how it works; `deviations` writes only where the build departs from the spec, with a keep / fix / decide recommendation), /suwagent:visual-guardrails (is every acceptance criterion guarded on the gate by a check that would fail if the behaviour broke; a test that touches the path without asserting the result is not a guardrail), and /suwagent:agent-review (a diff-level review by a separate reviewer, as a page). Pages live in docs/visual/<spec|plan|recap|guardrails|review|proof>/ and are also published as claude.ai artifacts (the workflow is in shared/authoring.md of the plugin).

The method (spec-driven, with guardrails) is the long form of the map above: read it before any task bigger than a one-liner and before writing a spec, plan, guardrails page or review. It also says which pages are committed and which are gitignored. The PR proof can also be started by hand, for a pull request or the current branch.

Size: no visible change → a test with an id; an existing feature → a delta in its spec; a new one → spec and plan. For larger changes recommend in one line: a visual recap after verified work; visual-guardrails before a spec'd feature is merged (or when asked if criteria are covered); /suwagent:agent-review when a change is ready for review. Small or obvious changes need none of these.

Every recommendation in this file is made in one line, with a reason when it is not obvious. When the user declines one for a task, don't offer it again for that task, and don't recommend a way of working again either.

When the user asks for a better or more visual README, recommend /suwagent:visual-readme (it redraws the README as light/dark pictures from a board page in docs/visual/board/).

Ways of working for larger tasks, recommended when a larger task starts or its plan is approved; autopilot, orchestrate, mr-chain, visual-readme and update are started only when the user asks for them by name or in plain words, and then the agent invokes the skill itself:
- /suwagent:autopilot when the user leaves the agent alone ("idę spać", "zrób to beze mnie", "nie pytaj") or the decisions are routine: no questions, decisions logged, a recap at the end.
- /suwagent:orchestrate when the task is mostly volume: wide reading, many mechanical edits, long test runs; the main model decides, cheaper subagents do the volume.
- /suwagent:mr-chain when the feature is too large for one reviewable MR: stacked MRs, the chain built first and tested on the last branch, fixes merged down; on a branch that is already in a chain, follow its rules unasked.
- Both can apply: autopilot for autonomy, orchestrate for cost. limit-guard runs inside autopilot and orchestrate. For an ordinary interactive task, recommend nothing and just work.
