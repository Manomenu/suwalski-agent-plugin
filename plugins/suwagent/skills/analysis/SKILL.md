---
name: analysis
description: Write an analysis of a topic, an idea or a problem as one visual page. A verdict on top says whether it is worth reasoning from first principles or whether a known solution is good enough to copy; then come the goals (who set each and why) with the facts, decisions, requirements and constraints under each. A first-principles verdict takes the idea through The Algorithm and compares the result with the usual way; an analogy verdict skips that and only judges whether the copied solution reaches each goal. Start it only when the user asks for it, by name or in plain words, never as a step of the usual work.
when_to_use: The user says "analysis", "analiza", "zrób analizę", "przeanalizuj od first principles", "ustal cele i stałe", "the algorithm", "czy to w ogóle ma sens", or asks whether an idea should exist, what its goals are, or whether to copy a known solution.
argument-hint: "[the topic, idea or problem]"
---

# Analysis

Answers **whether and what** should exist, before anyone asks how to build it: a spec says what to build once that is
settled. The method is `first-principles.md`; this skill only says how its result reads on a page.

## Read before writing

- `${CLAUDE_PLUGIN_ROOT}/hooks/context/first-principles.md`: the method, the whole of it
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/light-text.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/linear-page.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/show-it.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/details-on-request.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/goal-first.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/authoring.md`: the page workflow (create, check, publish, register, hand off) and the review loop
- `${CLAUDE_PLUGIN_ROOT}/shared/kinds/analysis.html`: the skeleton `vdoc.py new analysis <slug>` starts the page
  from; its comments name the block files of `${CLAUDE_PLUGIN_ROOT}/shared/blocks/` that fit each part

Publishing mode: **${user_config.publish_mode}** (`artifact` or `local`; see authoring.md; if a placeholder shows, use `artifact`).

What to analyse: $ARGUMENTS (if empty, what the conversation is about).

## Work it out first, in this order

1. **Find the goals that are already set**: the conversation, the specs, the roadmap, the ADRs, the project's rules. Note
   who set each, when and why. Where none is set, or one is a tool, propose the outcome behind it as the agent's proposal.
   Keep one to three goals, the main one first; an idea that serves none of them is a finding, not a reason to invent one.
2. **Collect what is fixed under each goal**, and check it now: open the source, measure, read the current documentation.
   What cannot be checked is an assumption, whoever said it.
3. **Give the verdict** by "When to use it, and when to copy" of the method. The cost of a wrong answer and how far the known solution is
   from the goals decide, not how interesting the topic is.
4. **Take one path**, never both:
   - **First principles**: the assumptions that did not hold, the idea through The Algorithm, the comparison.
   - **Analogy**: name the known solution and where it is copied from, then judge it against each goal and each fixed
     point. No Algorithm, no other options.
5. **Let the evidence turn the verdict.** A copied solution that misses a goal, with no small change that closes the gap,
   means the verdict was wrong: change it and take the other path. A derivation that ends at the usual way keeps its
   verdict and says so in the comparison.

## The page

Create it with `vdoc.py new analysis <slug>` and replace the skeleton's placeholders:

1. **Header**: the conclusion in one line as the title, the question under it, the state marks.
2. `verdict`: first principles or analogy, in bold, and why in one or two sentences; one grey line says what would turn it.
3. `goal`, titled "Cele i stałe": every goal with its author and reason, and what is fixed under it (`blocks/goals.md`).
4. One path:
   - first principles: `assumptions` (optional: what was believed and what refutes it), `algorithm` (all five steps, in order; a
     step with nothing to do says "Nic" and why), `compare` (the options, among them the usual way and one nobody uses,
     and the smallest trial);
   - analogy: `analogy`, one row per goal: reached, partly or not, and what shows it; then what is copied unchanged and
     what must differ here.
5. `open` (optional): the questions that wait on the owner, as one form.
6. The last line: what can be asked for.

`vdoc.py check` holds the order, refuses both paths or none, a goal without an author and an Algorithm with a step missing.

## Hand-off

Follow the hand-off step in authoring.md; say the verdict first. The page is a working page: what the owner settles on it
goes to where it lives (the spec, the roadmap, an ADR), in the same turn, and the page is updated to say it is settled.
