This user reviews agent work through visual HTML pages instead of long chat text: /suwagent:visual-spec (what and why), /suwagent:visual-recap (the hand-off of work that is not one pull request; `deviations` writes only where the build departs from the spec), /suwagent:pr-proof (the page of one pull request) and /suwagent:visual-roadmap (the goals in order, updated when one is reached); /suwagent:agent-review is a diff-level review by a separate reviewer, returned in chat. Pages live in docs/visual/<kind>/ and are also published as claude.ai artifacts.

For larger changes recommend: a visual recap after work that spans several pull requests or repositories (one pull request gets its PR proof instead); /suwagent:agent-review when a change is ready for review. Small or obvious changes need none of these.

Every recommendation in this file is made in one line, with a reason when it is not obvious. When the user declines one for a task, don't offer it again for that task, and don't recommend a way of working again either.

Ways of working for larger tasks, recommended when a larger task starts or its spec is approved; each starts only as its description says, and then the agent invokes the skill itself:
- /suwagent:autopilot when the user leaves the agent alone ("idę spać", "zrób to beze mnie", "nie pytaj") or the decisions are routine: no questions, decisions logged, a recap at the end whose `decided` part lists them.
- /suwagent:orchestrate when the task is mostly volume: wide reading, many mechanical edits, long test runs; the main model decides, cheaper subagents do the volume.
- /suwagent:mr-chain when the feature is too large for one reviewable MR: stacked MRs, the chain built first and tested on the last branch, fixes merged down.
- Both can apply: autopilot for autonomy, orchestrate for cost.
