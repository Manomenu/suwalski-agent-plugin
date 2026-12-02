---
name: task-triage
description: The single step before a spec. Sizes a task (S: ticket plus a test with an id, M: a delta in the existing spec of the feature, L: a new spec and a plan) and, on M and L, routes each acceptance criterion in the same answer: a new spec, an addition to an existing spec, an edit or a removal of an existing criterion, or nowhere, plus a sweep for promises the change would break. Reads the task, the living specs in docs/visual/spec/ and the code it would touch. The user confirms in one word; nothing is written. Use at the start of every task whose size is not obvious, before visual-spec writes any criterion, and when the user asks how big a change is, whether it needs a spec, or where a criterion belongs.
when_to_use: A task is starting and it is not obvious whether it needs a spec; a proposed feature or change has criteria that may belong in more than one place; visual-spec is about to write criteria; or the user says "czy to potrzebuje specki", "jaki to rozmiar", "task-triage", "triage", "S, M czy L", "gdzie te AC", "do której specki", "nowy spec czy istniejący".
argument-hint: "[the task or the draft criteria, in plain words, or a ticket id]"
---

# Task triage

One step before a spec, one answer: the tier, and on M and L where each criterion goes. The tier
decides how much of the workflow the task gets, so nobody skips the spec silently and nobody writes
a spec for a typo. The routing decides where the criteria land, so a feature's spec doesn't collect
criteria that belong elsewhere and old promises aren't left contradicting new ones.

| Tier | When | What the task gets |
| :- | :- | :- |
| **S** | a bug, a typo, a change with no new behaviour visible to a user or to a caller of the API | a ticket and, where behaviour is guarded, a test naming the existing criterion's id; no spec |
| **M** | the behaviour of an existing feature changes, inside its contract | a delta in that feature's living spec: criteria added, changed or dropped; then build |
| **L** | a new feature, or a change of a contract on the boundary (an API record, an event, a file format) | `/suwagent:visual-spec` (new or heavily changed), then `/suwagent:visual-plan` |

The threshold between S and the rest is one question: **does it change behaviour a user or a
caller can see, or a contract?** Yes: M or L. No: S. The number of files does not decide:
a one-line fix can change behaviour, a 40-file rename changes none.

## What to read

Read-only. Change nothing.

1. The task: $ARGUMENTS (if empty, the task discussed in the conversation). When it has no draft
   criteria yet and is M or L, write the candidates yourself: each an observable result, without an id.
2. Every living spec: `docs/visual/spec/*.html` (or the folder the project's AGENTS.md names). Read
   the acceptance criteria of all of them, not only the spec the feature's name suggests: a new
   feature often breaks a promise made by a feature with another name. The spec whose feature the
   task touches is the one that gets the delta. Too many to read in one go: a subagent reads the
   criteria, you make every routing decision.
3. The code the task would touch: enough to tell whether the change stays inside the feature's
   contract (M) or crosses a boundary (L), and who owns a behaviour a spec doesn't settle. A project
   with `criteria.json` lists the guardrails of each criterion with `vdoc.py criteria`; use it to see
   which criteria the change can break, and which guardrails an edit or a removal affects.
4. The project's contract, when it has one (a generated `openapi.json`, an event schema): a task
   that changes it is L, even when the code change is small.

## How to route (M and L)

One criterion at a time. Take the first answer that fits:

| Verdict | When | What happens to the spec |
| :- | :- | :- |
| **Nowhere** | not a criterion, or already promised | written in no spec; the reason is named, with the id when already promised |
| **Edit** | an existing criterion stays the same promise, details change | reworded in place, keeping its id |
| **Remove** | the change ends an existing promise | dropped from its spec; the id is never reused |
| **Add** | the behaviour belongs to a feature that already has a spec | a new criterion in that spec |
| **New spec** | a behaviour no existing feature owns | goes into the named new spec |

1. **Is it a criterion at all?** It must be observable and checkable, and survive a refactor that
   changes no behaviour. A chosen library or an internal structure fails this: nowhere.
2. **Is it already promised?** The same promise in an existing criterion: nowhere.
3. **Does it change an existing promise?** The same promise with other details: edit. A different
   promise in the old one's place: remove the old one and route the new one as a new criterion, so a
   guardrail of the old id can't silently guard the new text.
4. **Who owns the behaviour?** Ask: *if the proposed feature were removed later, would this
   criterion go with it?* Yes: new spec. No: add it to the spec of the feature that owns it. Judge by
   the behaviour, never by the task that brought it up. A criterion that moves to another feature's
   spec is a removal plus a new criterion, so the guardrails get renamed to the new id on purpose.

A new spec is one behaviour with one owner. When the candidates for a new spec describe two
behaviours that could change or disappear independently, propose two specs.

**The sweep.** Candidates show only what the proposal says out loud. For every existing criterion
the change touches, ask: *is this still true once the proposal is built?* No: an edit or a removal,
even when no candidate mentioned it. Report these as their own rows; a draft spec never surfaces them.

**Another repository's behaviour** is not routed: a spec holds only its own repository's criteria,
and boundaries are contracts. Name it as a contract change for the owner.

## Answer

In chat, short, in the user's language:

- **Tier** with one sentence of reason, tied to the threshold question.
- **Spec**: the living spec this belongs to (title and path), or "new feature", or "none (S)".
- **The routing** (M and L), one table grouped by destination, sweep findings included: the criterion
  (proposed text, or the id and its new wording), the verdict, the destination (spec title and path, or
  the name for a new spec), a reason of a few words. An edit shows the old and new wording; a removal
  names the guardrails it leaves behind, when the project lists them. A row you can't settle carries
  your recommendation and the question that decides it.
- **Next step**: for S the ticket and the test to touch; for M and L `/suwagent:visual-spec` with this
  routing. When every row is "nowhere", no spec work is needed: the task is then S (a regression test
  without an id is still fine). When several tasks are pasted, one row each in a table.

Then wait for the user's word: "ok", "S", "M", "L" or corrections to single rows. Take a correction
without arguing; when the tier changes, say in one line what that means for the next step. Do not
start the next step on your own. Nothing is written and no id is assigned here: `vdoc.py ids`
numbers new criteria when `/suwagent:visual-spec` writes them. Under `/suwagent:autopilot`, take the
recommended tier and routing and log them as decisions.

## Edge cases

- The task touches two features: name both specs; the delta goes into each, or the task is split.
  Say which you recommend.
- No specs in the repository yet: tier by the threshold question alone, and say that an M becomes L
  (the first spec of the feature); there is nothing to add to, edit or remove, but nowhere and the
  split into separate behaviours still apply.
- A "small" change to code with no characterization tests in a brownfield project: still S by
  behaviour, but say that the first step is recording the behaviour it touches.
