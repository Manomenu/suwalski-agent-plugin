---
name: pr-proof
description: Write the PR proof of a pull request, the one page the user reads instead of the diff, showing what changes for a user of the product. For a UI change it shows screenshots and video before and after; for a behaviour change one interaction scenario before and after; for a new feature the behaviour after. The recordings come from CI (the proof-media artifact of suwgate's gate.yml), never from rerunning the tests. A footer gives the CI result, new exceptions in suwgate.yml with their reasons, the agent-review verdict and what simplify removed. It refuses a refactor, optimisation, performance or stability change, which has nothing to show.
when_to_use: Called by /suwagent:ship after CI is green and the review is clean; or the user asks for a PR proof, "pr-proof", "dowód PR", "pokaż przed i po" for an open pull request.
argument-hint: "[pull request number | empty for the current branch's]"
---

# PR proof

Before writing, read `${CLAUDE_PLUGIN_ROOT}/shared/authoring.md` and
`${CLAUDE_PLUGIN_ROOT}/shared/components.md`, especially "Before / after media" and "Steps".

Publishing mode: **${user_config.publish_mode}** (`artifact` or `local`; see authoring.md;
a placeholder here means `artifact`).

Pull request: $ARGUMENTS (if empty, the open pull request of the current branch).

## Refuse first

Read the kind of change as `/suwagent:ship` does (the table in its step 2). A refactor,
optimisation, performance or stability change gets no page: say so in one line, with the
reason ("no spec and no snapshot changed: behaviour unchanged"), and stop.

## Where the recordings come from

Nothing is run again: the tests already ran once, in CI.

- **After**: the `proof-media` artifact of the pull request's last green run
  (`gh run list --branch <branch>`, then `gh run download <id> -n proof-media`).
- **Before**: the `proof-media` artifact of the run that stamped the tree of `master`'s head:
  read the `ci/tree` commit status of that commit (`gh api repos/{owner}/{repo}/commits/<sha>/statuses`),
  whose target URL names the run. A test that is new in this pull request has no before.
- Copy the files you show into `media/` next to the page, named after the page, and pass each
  in `files` when publishing.
- No artifact (a repository without e2e tests or before suwgate kept them): say it in the
  page's `gate` section and show the behaviour from the spec's scenarios in words and a
  wireframe instead. Never invent a recording.

## Sections, in order

Create the page with `vdoc.py new proof <spec-slug>` (the slug of the living spec the change
belongs to; a UI change without a spec takes the branch name).

1. **Header**, `doc-kind` "PR proof", status `done`, the pull request number, the branch and
   the commit, the nav links `vdoc.py links` prints.
   **Review path.** If the change touches the always-careful list (login and permissions, payments, data migrations, code without characterization tests, and what the project's AGENTS.md adds under Review), the page opens with a `callout warn`: "Careful path: read the diff of <files>" naming those files; otherwise the ordinary path needs no note.
2. `tldr`: what a user of the product sees change, in 1-3 sentences, and the kind of change.
3. One of, by kind:
   - `ui`: a `media-pair` per screen that changed (screenshots, and the video of the e2e test
     that walks it), marks on what changed;
   - `behaviour`: `scenario`: one real interaction as `steps`, the same steps before and after,
     and the `media-pair` of its video; the acceptance criteria it guards (`checks` with ids);
   - new feature: `behaviour`: the scenario and its video after only.
4. `gate`: the CI run (link, green, how many steps), and `exceptions`: every exception this pull
   request added to `suwgate.yml`, with its reason.
5. `review`: the agent-review verdict and its link; `simplify`: what it removed, in one line.

## Hand-off

Publish, `register`, add the link to the pull request description (`gh pr edit --body`,
keeping the rest of the body), and return the link.
