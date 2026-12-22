---
name: interactive-annotated-prototype
description: Build a clickable prototype of a screen or a flow as one page, from the app's own components and sample data, with short notes and arrows on it that the reader turns on and off with one button. The notes point at elements, so they follow the clicks, the scrolling and a phone's width, and keep off the controls where there is room. Published as an artifact to click through before anything is built.
when_to_use: The owner wants to click through an idea before it is built, or asks for "interactive annotated prototype", "klikany prototyp", "prototyp z opisami", "prototyp ze strzałkami", "chcę to przeklikać", or a clickable version of a prototype page. To pick one of several looks of a screen, use prototype-ui instead.
argument-hint: "[which screen or flow, and what is new in it]"
---

# Interactive annotated prototype

One page the owner clicks through as if the change were built, with notes on it that say what is new and what each thing
does. A picture shows a state; this shows what happens between the states.

What to prototype: $ARGUMENTS (if empty, the screen or flow the conversation is about).

Publishing mode: **${user_config.publish_mode}** (`artifact` or `local`; see `${CLAUDE_PLUGIN_ROOT}/shared/authoring.md`; if a
placeholder shows, use `artifact`).

## 1. Choose what can be clicked

Say in one sentence what the owner should be able to judge after clicking. Only the path that answers it works: its
buttons, fields and windows really change the screen. A control outside that path is shown as the app shows it and does
nothing; say so when handing over.

## 2. Build it from the app

Build it as section 3 of `${CLAUDE_PLUGIN_ROOT}/skills/prototype-ui/SKILL.md` says (a throwaway copy, the app's own parts,
sample data). It looks like the app of today from the first version the owner sees: never a sketch to be dressed up later.
With these differences:

- **The state lives in the page**: no server, no network. Every state is reached by clicking, as in the app.
- **More than one starting screen** gets a small switch at the bottom centre, outside the app's own look.
- **Mark what a note will point at** with `data-note="budget"` in the prototype's code, unless a stable label or id is there.
- **Leave room beside it**: the screen sits in `<main>` or in a dialog, not full width, so on a computer the notes stand
  next to it. With no 210 px free of controls on a side, the reader steps through the notes one at a time, as on a phone.
- **One HTML file**: build with the scripts, styles, fonts and images inlined, into
  `docs/visual/prototype/<date>-<slug>-click.html`, with a `<title>` of 2-5 words and a viewport meta.

## 3. Write the notes

A JSON list in the order a person meets the things; the order gives the numbers, which stay the same on every screen:

```json
[
  {"at": "[data-note=budget]", "text": "Wybierasz, ile najwyżej wyda badacz. Kod zatrzymuje go na tej kwocie, żeby koszt Cię nie zaskoczył."},
  {"at": "[data-note=goals]", "text": "Cele proponuje badacz AI, Ty odznaczasz zbędne. Dzięki temu runda szuka tylko tego, co Ci potrzebne."}
]
```

- `at` is a CSS selector. The note shows whenever its element is on the screen; of several matches, at the first.
- Every element that does something, or shows something someone made, gets a note. A heading or a plain label gets none.
- The note answers three things, in two or three short sentences of the reader's language: **how it works** (what happens
  on a click, where the content comes from), **who does it** (the user, the code or an AI model, by the name the app
  gives it) and **which goal it serves**. The owner judges the idea from the notes, so nothing is left to guess: a note
  that only names the element says nothing. What is new or changed is said to be so.
- About six on one screen: elements that work as one get one note, on the group. A note whose element
  is on several screens is true on each of them.

## 4. Put them on and look

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vdoc.py" annotate docs/visual/prototype/2026-10-25-export-csv-click.html notes.json --lang pl
```

It adds the notes, the arrows and the button that hides them, and replaces them when run again. Never draw arrows
yourself. Then click through every state in a real browser, at 1280 and at 390 px, with a screenshot of each, and look:

- every note appears on its screen; one that never does has a wrong selector, and an
  invalid selector shows with ✗ at the top;
- no arrow, frame or note covers a button, an icon or a text the reader needs; when one does, point the note at a
  smaller or a larger element, or drop it;
- with the notes off, the page is the prototype alone, and every click of the path still works.

## 5. Hand over

Publish the file as an artifact (`icon` `layout`) and register it as authoring.md says; a change goes to the same artifact.
In chat: the link, one sentence on what to click first, and what does nothing yet. The owner's remarks name a note's
number. What the owner settles goes into the spec or the build, as after a prototype page.
