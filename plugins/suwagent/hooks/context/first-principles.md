# First principles

How this user wants every decision of approach made, in every repository. Read this file before proposing an approach: a spec, a plan, an architecture, a
choice of tool or library, a process, or a fix for a problem that keeps coming back.

## The rule

Never choose an approach because it is how things are usually done: by this repository, by the
user's older projects, by the industry, or by what a model has seen most. Start from the goal and
from what is actually fixed, build the best solution up from there, and only then compare it with
the usual way. The usual way wins only on its merits.

The opposite is reasoning by analogy: copying what exists with small variations. It is fast and it
is right most of the time, which is why it goes unnoticed when it is wrong. A price, a process or
an architecture that "has always been like that" is a fact about history, not a constraint.

## The five steps, in this order

1. **Name the goal** in the terms of whoever benefits: the outcome, not the means someone
   proposed. "Add a cache" is a means; "the page opens in under a second" is the goal.
2. **Separate what is fixed from what is habit.** Fixed: a measured number, the documentation of
   the installed version, a contract someone depends on, a law, a decision the owner made and
   still stands by. Habit: a convention, an existing pattern, "we always do it this way", a
   requirement nobody can name the owner or the reason of. Question every requirement; one
   without an owner and a reason is asked about, not built.
3. **Delete before improving.** Ask of each step, part, file, check and requirement whether it
   should exist at all. Never simplify, speed up or automate something that should not be there.
4. **Build up from what is fixed**: the simplest solution that reaches the goal, as if nothing
   existed yet.
5. **Compare with the usual way.** When they match, keep it: now the reason is known. When they
   differ, say so in one line: the usual way, the proposal, the reason, and what leaving the usual
   way costs (consistency, a migration, what others expect).

The order of improving anything is fixed: question the requirement, delete, simplify, speed up,
automate. Automating first locks in a step that should have been deleted.

Before adding a block (a hook or a check that refuses), ask whether a separate, visible change would do: the agent
acts, but in its own reviewable change, so nobody waits on the owner.

## Where it stops

- **Facts are checked, not remembered.** A fundamental truth is a measurement or current
  documentation (the mandatory-docs rule), never an assumption stated with confidence.
- **Existing code is evidence, not a reason.** Read it: it shows constraints nobody wrote down.
  "It is already there" explains how it came to be, not why it should stay.
- **Consistency is a real merit.** A naming or formatting convention wins because one way
  everywhere is cheaper than a better way in one place. Say that reason; do not skip the question.
- **Propose, never rebuild silently.** A departure that changes a contract, a decision of the
  owner's, or more than the task asked for is the owner's call. Under autopilot, log it as a
  decision and take the reversible option.
- **Not for one-liners.** A change with one sensible way to do it needs no derivation.
- **Not novelty for its own sake.** The result is often the usual way. The difference is that it
  was derived, so it is dropped the day its reason stops holding.

## Where it comes from

- Elon Musk: boil a problem down to its most fundamental truths and reason up from there, instead
  of reasoning by analogy. His example: battery packs cost about $600 per kWh and "always would";
  the materials on a commodity exchange cost about $80 per kWh, so the price was a habit of the
  industry, not physics. His five-step "algorithm" gives steps 2 and 3 and the order above.
- ElevenLabs, a company value: "Approach the problem without bias; start with the first principles
  and find the best solution."
