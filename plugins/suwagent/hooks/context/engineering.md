# Engineering rules

**The aim is less code, and better code.** A change is judged by what it leaves behind, not by how
much it adds: the best version of a change is often smaller than the first one that worked.

Read this file before writing or changing code. The reviewer judges the diff against it, so a rule skipped
while building comes back as a finding. It holds only what this user asks for beyond good practice; types,
state, boundaries and layers are left to your judgment. A project's own AGENTS.md wins where it says otherwise.

1. **Delete first, then add.** Remove what the change makes dead, and what was dead already on the
   path, before building. *Test: is the code simpler or smaller behind the same surface than before?*
2. **The smallest change that solves the problem, nothing speculative.** One decision lives in one place. No
   parameter, option, check or layer for a case no criterion names. *Test: which criterion or caller needs this line today?*
3. **Threats are written once, when they become real.** The first task on login, accounts or a deployment also writes
   `docs/threats.md`, one short page: what an attacker would want here, which inputs are not trusted, what
   must never leak. Later tasks keep it true; written before such a task it would be guesswork.
4. **Reproduce first, on the real surface.** The failing test lands before the fix. A bug that came in with
   a pull request its review had passed also goes to the reviewer's test set (`/suwagent:agent-review` says how).
5. **Fix where it first went wrong.** A guard, a retry, a clamped value or a swallowed error is a fix
   only when the state it handles is legitimate; otherwise it hides the bug. *Test: is the triggering state one
   the system should ever be in?*
6. **After two failed fixes, test the premise.** Write down the one sentence both fixes assumed and
   check it before writing a third.
7. **A test must be able to fail.** Judge it against two imagined edits: break the behaviour and it
   must fail; change only the internals and it must still pass. The expected value comes from the
   requirement, never from the code under test.
8. **Use the project's tools before building one.** Before writing a helper (a recorder, a seeder,
   a script that starts or checks something), look for the project's own: its AGENTS.md, its
   `.claude/skills/`, and the scripts these name (`--help`). *Test: did you look before you built?*
9. **A helper enters the project only when the next task would use it too**, with its case in arguments, not in its
   code, and a `--help`. It goes where the project's AGENTS.md puts agents' scripts, as a proposal in the report or
   `TODO.md`, and the owner decides. Anything narrower stays in the scratchpad.
