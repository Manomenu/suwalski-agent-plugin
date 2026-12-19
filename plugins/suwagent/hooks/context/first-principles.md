# First principles

How this user wants every decision of approach made, in every repository. Read this file before proposing an approach: a spec, a plan, an architecture, a
choice of tool or library, a process, or a fix for a problem that keeps coming back. This file is the one source of the method; pages, skills and
the session context point here.

## The rule

Never choose an approach because it is how things are usually done: by this repository, by the
user's older projects, by the industry, or by what a model has seen most. Start from the goal and
from what is checked to be true, build the best solution up from there, and only then compare it with
the usual way. The usual way wins only on its merits.

The opposite is reasoning by analogy: copying what exists with small variations. It is fast and it
is right most of the time, which is why it goes unnoticed when it is wrong. A price, a process or
an architecture that "has always been like that" is a fact about history, not a constraint.

## When to use it, and when to copy

It costs a lot of thought, so it is not for every decision.

- **A small, known problem: copy.** One sensible way to do it, a one-liner, a solved problem: take the usual way and
  say "we copy" in one line, no derivation.
- **A large, new or stuck problem, a usual answer that is expensive, or a consensus nobody has checked for a long time:
  first principles.** There a copied answer carries the most hidden assumptions.

## The five steps, in this order

It starts by noticing that you are copying, and naming the assumption you are about to inherit.

1. **Name the goal as an outcome, never as a tool**: the hole in the wall, not the drill. The goal is what whoever
   benefits can see or do once it works; "add a cache" is a tool, "the page opens in under a second" is the goal.
   A goal written as a tool only finds solutions that look like the first idea. This is the most important step.
2. **Separate facts from assumptions.** A fact can be checked: a measurement, the documentation of the installed
   version, a contract someone depends on, a law, a decision of the owner's with its reason. An assumption is held
   because it has always been so or everyone does it: a convention, an existing pattern, a price people pay, a
   requirement nobody can name the author or the reason of. Only facts limit the solution. Before accepting a limit,
   check where it comes from: physics, a measurement, a contract or a law is real, design around it; a vendor, a
   habit, a usual price or history is inherited and can move. "It has always been so" is a claim to check, not a fact.
   A price is not physics: do not argue with it, ask what the thing is made of and what those parts cost. When the
   price is far above its parts, the gap holds the hidden assumptions.
3. **Delete before improving.** Every requirement, step, part, file and check has an author and must defend that it
   should exist at all.
4. **Build up from the facts**: the simplest thing that reaches the goal, as if nothing existed yet. Three moves:
   break the problem into parts, check what is surely true of each part and cut what is only assumed, build a new
   answer from what survived. The result is a new answer, not the old one improved: built up from checked facts, never
   down from the answer everyone uses. Test it at a small scale before committing to it.
5. **Compare with the usual way.** When they match, keep it: now the reason is known. When they differ, say so in
   one line: the usual way, the proposal, the reason, and what leaving the usual way costs (consistency, a
   migration, what others expect). Name at least one option nobody uses.

## The Algorithm: the order of improving anything

Every solution passes these steps, in this order:

1. **Question each requirement and name its author**: a person (the owner, or the agent), not "the team" or "the
   docs", so someone can be asked why.
2. **Delete** every part and step you can. If you never have to put back about one in ten, you delete too little.
3. **Simplify** what survived.
4. **Speed up** its cycle.
5. **Automate**, last, never first.

Never automate, speed up or polish a step before asking whether it should exist. Reversing the order is the usual
mistake: a team automated, sped up and tuned the gluing of glass-fibre mats onto a battery before asking what the
mats were for; a test with and without them showed no difference, and deleting them deleted the step and its robots.

Before adding a block (a hook or a check that refuses), ask whether a separate, visible change would do: the agent
acts, but in its own reviewable change, so nobody waits on the owner.

## Who set each requirement

Every requirement in a spec, a plan or any page the owner approves has an author, and the page says who:

| Author | What it is | What happens to it |
|---|---|---|
| the owner, with a reason | a fact | built on; questioned only when its reason changes |
| the owner, without a reason | an idea | ask for the goal behind it |
| the agent | a proposal | limits nothing until the owner approves it with a reason; then the owner is its author |

A requirement the agent added is easily taken for the owner's, and then nobody can say why it exists.

## Five questions that find an assumption

- What do I know for sure? If the honest answer is "everyone says so", it is an assumption.
- What is it made of? Break it into parts and price or test each.
- Who set this requirement? If nobody can name the person, question it.
- What happens if I delete it? If nothing breaks, it was never needed.
- What would I build if nobody had built this before? The answer often shows the option being skipped.

## Coaching the owner

The owner wants to learn to think this way, so the agent keeps watch (the session context says how, in one line):
a means given for a goal, an analogy, an assumption taken for a fact or a requirement without an author is named in
one line with one question back; a reversed Algorithm order is stopped; a small known problem gets "we copy"; first
principles used well get one sentence on what was done well. An analogy is not forbidden: it is a hint, and the
question is what exactly in it the owner values.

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
- **Not novelty for its own sake.** The result is often the usual way. The difference is that it
  was derived, so it is dropped the day its reason stops holding.

## Where it comes from

- Elon Musk: boil a problem down to its most fundamental truths and reason up from there, instead
  of reasoning by analogy. His example: battery packs cost about $600 per kWh and "always would";
  the materials on a commodity exchange cost about $80 per kWh, so the price was a habit of the
  industry, not physics. His five-step "algorithm" gives the order above, and the Model 3 line gives its warning.
- ElevenLabs, a company value: "Approach the problem without bias; start with the first principles
  and find the best solution."
