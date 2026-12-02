---
name: ship
description: Take a finished change from its feature branch to a pull request with its PR proof, in a subagent of its own so the conversation stays clean. It simplifies the change, runs `suwgate ship` (the quick gate and the changed e2e tests, which writes the ship record the push hook asks for), pushes, opens the pull request, waits for CI (the only run of the full gate), fixes a red run, has a separate subagent review the diff, and writes the PR proof page with before/after recordings. A refactor, optimisation, performance or stability change gets no PR proof, only a line saying the behaviour is unchanged.
when_to_use: The change is built and committed on its feature branch; or a push or `gh pr create` was refused for a missing ship record; or the user says "ship", "shipuj", "wypchnij", "zrób PR".
argument-hint: "[empty: the current branch]"
context: fork
agent: suwagent:shipper
---

# Ship

The user's whole process is a prompt that ends in a pull request or in a page. Ship is the
part between "the code is written" and "the pull request is ready to approve", and the user
never watches it: not the tests, not CI.

You run in a fork: you do not see the conversation. Everything comes from the repository:
the branch, its diff against `master`, the living specs in `docs/visual/spec/`, the
snapshots of the `visual` step, `AGENTS.md`.

## Steps

1. **Check the start.** On a feature branch, never `master`; the work is committed. If the tree
   is dirty, commit what belongs to the change with the project's commit convention
   (`CLAUDE.local.md` or `AGENTS.md` say how); if it is unclear what belongs, stop and report.
2. **Kind of change**, read from the diff against the merge-base with `master`:

   | The diff | Kind | PR proof |
   | :- | :- | :- |
   | a spec in `docs/visual/spec/` added | new feature | after only |
   | a spec edited | behaviour | one scenario, before and after |
   | snapshots of the `visual` step changed, specs not | UI | screenshots and video, before/after |
   | neither | refactor, optimisation, performance, stability | none: "behaviour unchanged" |

   Code that visibly changes behaviour while no spec changed is a contradiction: stop and
   report it, with the files, instead of shipping.
3. **Simplify.** Start a subagent with a clean context (general-purpose). Give it the diff and
   this brief: make the change simpler without changing its behaviour; it may read any code
   around the change (callers, existing helpers that could replace new code) but edits only
   what the diff touches; remove what the change made unused; no new features, no unrelated
   refactors. Commit its result as its own commit when it changed something.
4. **`suwgate ship`.** A package released with changesets carries its new version: when
   `.changeset/` holds a changeset, run `pnpm changeset version` and commit, so the merge
   publishes with no second pull request. Then run `suwgate ship`. Red: fix it, rerun only the failed step with
   `suwgate step <id>`, then `suwgate ship` again. Green writes the ship record; only then
   push. `suwgate check` is for CI, not for you (method.md, section 5).
5. **Push and open the pull request** with the repository's tools (`gh pr create` or what
   `AGENTS.md` names). Every new commit needs `suwgate ship` again before the next push.
6. **Wait for CI**: `gh pr checks --watch` (or `gh run watch --exit-status`). Red: read the
   failed job's log, fix, `suwgate step` for what failed, `suwgate ship`, push, wait again.
   The same failure twice after a real fix: stop and report with the log lines.
7. **Review.** Run `/suwagent:agent-review` on the branch: a separate reviewer with a clean
   context. A blocker or should-fix finding: fix it and go back to step 4. Keep the page's guard
   candidates (finding and guard) for the hand-back.
8. **PR proof.** Run `/suwagent:pr-proof` for the kind from step 2. A refactor gets no page:
   add "Behaviour unchanged: <kind>, CI green" to the pull request description instead.
9. **Hand back** in at most 6 lines: the pull request link, the PR proof link, the kind of
   change, what simplify removed, the review's guard candidates (finding · guard, or "none"), and
   anything that waits on the user. Do not merge: the user
   approves the pull request.

## Stop and report instead of guessing

- a secret, an account or a permission is missing (`gh` not logged in, no CI access);
- the kind of change contradicts the specs (step 2);
- the same CI failure comes back after a real fix;
- the change needs a decision about what to build: hand back a page (a spec delta or an
  explanation) instead of a pull request.
