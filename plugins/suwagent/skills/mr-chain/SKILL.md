---
name: mr-chain
description: Deliver a feature as a stacked chain of merge requests, where branch N is built on branch N-1 and each MR targets the previous branch. Put every change on the earliest branch that has its code, merge down instead of rewriting, build the whole chain first and test only on the last branch, and push only when the user says so. Start a new chain only when the user explicitly asks for one; when the work is already on such a chain, follow these rules without being asked.
when_to_use: The user says "mr-chain", "MR-chainem", "stacked MRs", "rozbij to na MR-y", or names branches like SR-108-01-…; or the current branch is part of a chain (an -NN- index in its name, a parent that is another feature branch, an MR that targets a feature branch).
argument-hint: "[the feature or ticket, e.g. SR-108, or a path to an approved plan]"
---

# MR chain

A chain is an ordered list of branches `B1 → B2 → … → Bn`. Each `Bk` was branched from `Bk-1`, later
changes reach it by merge, and its MR targets `Bk-1`. A reviewer reads each MR on its own and asks
"does this do its part?". So **every MR shows its own final shape**, and none redoes an earlier one.

Task: $ARGUMENTS

Phases: split (the user approves), build MR by MR without tests, test and fix on the last branch,
hand over. On an existing chain, start from section 4. Intermediate states rarely work, so testing each MR
wastes time on failures a later MR removes.

## 1. Split the feature into MRs

Get the user's approval of the MRs before any branch exists. Split the steps of an approved plan in
`docs/visual/plan/`; with none and a large feature, suggest `/suwagent:visual-spec` or
`/suwagent:visual-plan` in one line first. Ask for the ticket id if the project uses one.

A good MR:

- **Asks one question of the reviewer**: one contract, data change, mechanism, or feature built on
  it. "While I'm here" changes go elsewhere (section 6).
- **Is complete, not proven**: its final shape, passing the project's cheap static checks (build,
  lint, scenario validation); tests wait for the end (section 7).
- **Comes after its dependencies**: tests that pin the behaviour first when the project works
  test-first (they may fail until later MRs land); renames and contracts; data; the core mechanism;
  features, simplest first; removal of what the chain replaces, early if possible (section 5).
- **Keeps data apart from code**: a big content or data change is its own MR.
- **Is small enough for one sitting**: up to about 400 changed lines of code, not counting generated
  files and data; larger means another split, unless the user prefers fewer MRs.
- **Contains nothing a later MR rewrites**: otherwise the split is wrong, or MR k should already
  have the final shape (section 3).

**Branch names:** `<TICKET>-<NN>-<kebab-slug>` (`SR-108-01-hurricane-scenarios`: two-digit index, 2-4
word slug), or the project's own pattern. The base is the default branch unless the user says otherwise.

**Show the split** as a table: index, branch, what it does, done-when (checked at the end, on the
last branch): in the visual plan as a section `data-role="chain"` (the `flow` block, at most three
MRs per row, and the table) if one exists, otherwise in chat. Branches only after the user approves.

## 2. Create the branches one at a time

Create each branch when its work starts, from the previous one. Empty branches made in advance turn
every fix on an early MR into a round of merges through branches that hold nothing yet.

## 3. Build MR by MR

- One branch at a time; commit with the project's prescribed tool and ticket prefix.
- **Do it the final way the first time.** If a later MR will change what you write in MR k, write the
  final version now. Churn to avoid: names or paths renamed later; a test replaced instead of
  extended; a file copied instead of `git mv`; docs edited in two MRs.
- **Good enough, not perfect.** Move on once the MR looks done and its static checks pass; no tests
  per MR. Tell the user in a line what landed and which MR is next.

## 4. Where a change goes: the earliest branch that has the code

Confirm the chain order from git, not memory (`git merge-base --is-ancestor B1 B2`). Every fix, rename, simplification or redesign is a **new commit on the earliest
branch that introduced the code it touches**, and travels down by merge. It never piles up in the
newest MR.

- Find that branch with `git log --oneline <base>..Bn -- <path>` or `git log -S'<symbol>' <base>..Bn`:
  the oldest chain commit that added the code decides.
- Code in the base is outside the chain: fix it on the first chain branch only if the chain needs
  the fix; otherwise it is a separate task.
- New usages of a renamed or moved thing that appear only in a later branch are fixed on that branch.
- A dependency bump, config scheme, naming convention or layout that earlier MRs should have used
  moves to the earliest MR where it first matters.

**Propagate by merging down, never by rewriting:** `git checkout B(k+1) && git merge --no-ff Bk`, to
the end of the chain.

- Never rebase, reset or force-push a pushed chain branch unless the user asks; fix mistakes with new
  commits.
- Resolve conflicts in favour of the new design, keeping everything the later branch added.
- Go down in one pass (fix on k, merge into k+1, fix what k+1 itself introduced, merge on) to keep
  merge commits few.
- A merge commit may not compile when the next commit adapts the branch: say so; don't rewrite history.

## 5. Code a later MR deletes: leave it alone

When the chain ends by deleting an old system (better deleted early, section 1), earlier MRs **don't
edit files that will be deleted**: no patches to keep it working, no temporary markers in it. It may
stay broken between those MRs. Agree on this with the user once, after checking that nothing else (CI,
the build, another bot or tenant) needs it meanwhile.

Temporary markers (`TEMPORARY … <ticket> MR NN`) are only for a placeholder in code that stays, which
a named later MR fills in and removes (`git grep -n TEMPORARY Bk`: none outlives its MR).

## 6. New work that comes up during the chain

Something new (a helper, a follow-up, an unrelated bug) is not slipped into the open MR. It goes to
the earliest MR it belongs to (when that MR doesn't work without it), to a **new MR at the end of the
chain**, or to a separate task. Ask the user which, once.

## 7. Test at the end, fix in place

- Tests, end-to-end and evaluation runs start only **when the whole chain exists**, and run **on the
  last branch**, never on intermediate ones.
- For each failure find the owning MR (section 4), commit the fix there, merge down to `Bn`, rerun on
  `Bn`; repeat until the chain passes. Never patch the newest MR to make a failure go away. Test every
  branch only when the user asks, or before the first push.
- Expensive runs use a subset (a tag, a filter) while fixing, the full set once at the end.
- Report each MR's net size before (`git diff --shortstat origin/Bk-1 origin/Bk`) and after (`Bk-1 Bk`).

## 8. Several agents, one chain

One agent at a time works on the chain's branches in one working tree, and one at a time restarts
shared infrastructure (docker stacks, test databases); parallel work is fine across repositories,
read-only against refs, or in a separate git worktree. Give every subagent the chain order, the
earliest-branch rule, `--no-ff` merging down, no rebase, force or push, what it may restart, and to
report its commits per branch. Under `/suwagent:orchestrate` the main session merges.

## 9. Pushing and handing over

- **Files later branches ignore.** Early branches lack the `.gitignore` entries a later MR adds: put
  such paths in `.git/info/exclude` so a tool that commits the whole tree doesn't commit secrets or
  generated files.
- **Push only when the user says so**, the **whole chain** at the end of a round, never half-way
  through a merge pass, with the project's tool (if it refuses a branch with nothing to commit, check
  its flags; plain `git push` only with the user's consent). Then `git rev-list --count origin/Bk..Bk`
  is 0 for every branch.
- **Give the MR table** (branch, MR number, target). Tooling often targets the default branch: tell
  the user to set each target to the previous chain branch.
- **One recap:** `/suwagent:visual-recap` of the whole chain (base to `Bn`), with a per-MR table.

## 10. git-town for the mechanics

[git-town](https://www.git-town.com) remembers each branch's parent. Use it when installed; plain git
works too. Flags change: check `git town <command> --help`. It never commits your work. Switch off
its pushing: the chain is pushed only when the user says so.

One-time setup per repository:

```bash
git config git-town.sync-feature-strategy merge     # merge down, never rebase
git config git-town.push-new-branches false         # new branches stay local
git config git-town.forge-type gitlab               # or github
git town set-parent <parent>                         # per existing chain branch, B1 to Bn
```

`B1`'s parent is the base the chain targets; sync the whole stack only when the base's new commits
are meant to come in. `git town append <branch>` on `Bn` adds an MR at the end; `git town sync --stack
--no-push` propagates a fix made on `Bk` down; after a conflict, resolve, `git add`, `git town
continue` (`undo` reverts the sync); `git town propose` opens an MR, then check its target.

## 11. Reviewing the finished chain

Before the user merges a complete chain, offer one read-only hindsight review against remote refs
(`git diff origin/Bk-1 origin/Bk`), never by checking out. Four dimensions suit
parallel read-only subagents: **churn** (introduced in one MR, changed in a later one), **wasted edits** (code a later MR deletes),
**unneeded code** (confirm with `git grep` on the last branch) and **overcomplication**. Each finding
names the MR that introduced it, the simpler shape, the lines saved and a confidence. Rank them in one list with a recommended action each;
the user decides before anything changes.

## 12. Reporting

After each round: what landed where, conflicts and their resolution, each MR's size before and after,
the checks and where they ran, what was skipped, what is not pushed. Put decisions as explicit questions.
