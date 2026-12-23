# Engineering rules

**The aim is less code, and better code.** A change is judged by what it leaves behind, not by how
much it adds: the best version of a change is often smaller than the first one that worked. Go deep
before going fast.

How this user wants code written, in every repository. Read this file before writing or changing code. The reviewer reads the same file and judges the diff against
it, so a rule skipped while building comes back as a finding.

Each rule ends with its test: a question with a yes or no answer. A project's own AGENTS.md wins
where it says otherwise.

## Shape before logic

1. **Data shape first.** Name the types and the structure the data lives in before writing logic,
   and choose them for how the data is read most. *Test: can you state the shape in one sentence
   before the first function exists?*
2. **Model the domain in a structure.** A state machine instead of booleans that must agree, a
   table or a tagged union instead of the same branching in several files. Keep boring code when the
   shape is local and unlikely to grow. *Test: does this change add one more branch to an if/else
   chain, or a second flag that must stay in sync with the first?*
3. **One owner per piece of state.** Derive instead of copying; a value kept in two places is two
   values. *Test: can a reader answer "what can change X?" in under 30 seconds?*
4. **Let the type system reject bad states.** Two values of one primitive type that mean different
   things get their own types; a type is derived from the schema that owns the shape, never written
   beside it. *Test: can the wrong value still be written and compile?*

## Boundaries

5. **Validate where data enters, trust it inside.** Arguments, config, files, network and database
   rows are parsed into domain types at the edge, once. *Test: is this data crossing a boundary right
   here? If not, the check is redundant.* The first task on login, accounts or a deployment also writes
   `docs/threats.md`, one short page: what an attacker would want here, which inputs are not trusted, what
   must never leak. Later tasks keep it true; written before such a task it would be guesswork.
6. **Logic in pure functions, a thin shell around them.** *Test: can this be called with plain
   values, with no framework and no I/O?*

## Size

7. **Delete first, then add.** Remove what the change makes dead, and what was dead already on the
   path, before building. *Test: is the code simpler or smaller behind the same surface than before?*
8. **The smallest change that solves the problem.** One decision lives in one place.
9. **Nothing speculative.** No validator, parameter, option or layer for a case no criterion names.
   *Test: which criterion or caller needs this line today?*
10. **No layer that only forwards.** A wrapper with one caller, an adapter with one implementation
    and a pass-through method are inlined.

## Operations

11. **Safe to run twice.** A step reads the current state, compares it with the goal and applies the
    difference; a file is written to a temporary path and renamed. *Test: what happens when this runs
    again, or when the last run stopped halfway?*
12. **Separate before locking.** Actors that may write the same file, key or branch get their own;
    the results are joined where they are read. A lock comes only when one shared target is a real
    requirement.

## Fixing

13. **Reproduce first, on the real surface.** The failing test lands before the fix. A bug that came in with
    a pull request its review had passed also goes to the reviewer's test set (`/suwagent:agent-review` says how).
14. **Fix where it first went wrong.** A guard, a retry, a clamped value or a swallowed error is a fix
    only when the state it handles is legitimate; otherwise it hides the bug. Nothing ships because
    it "might help". *Test: is the triggering state one the system should ever be in?*
15. **After two failed fixes, test the premise.** Write down the one sentence both fixes assumed and
    check it before writing a third.

## Tests

16. **A test must be able to fail.** Judge it against two imagined edits: break the behaviour and it
    must fail; change only the internals and it must still pass. The expected value comes from the
    requirement, never from the code under test, and never from data the test built itself.
17. **Assert what a caller can observe**: a return value, an error type, state read back, what an
    outside system received. Not a private helper, a call order or a message text.

## Tools for agents

18. **Use the project's tools before building one.** Before writing a helper (a recorder, a seeder,
    a script that starts or checks something), look for the project's own: its AGENTS.md, its
    `.claude/skills/`, and the scripts these name (`--help`). *Test: did you look before you built?*
19. **A helper enters the project only when the next task would use it too.** Its case comes in
    arguments, not in its code; it answers `--help`, and a message about what is missing says the
    fix; nothing there does the same already. Then it goes where the project's AGENTS.md puts
    agents' scripts, as a proposal in the report or `TODO.md`, and the owner decides. Anything
    narrower stays in the scratchpad and goes with the session. *Test: would a different task call
    it unchanged, with other arguments?*

## Where it comes from

Most of these are the principles of Lauren Tan's pstack (github.com/cursor/plugins, MIT), restated
in this user's terms and trimmed to the ones a reviewer can check on a diff.
