---
name: prototype-ui
description: Show three to five real looks of one screen on one page, for the owner to look at and pick one. Each variant is built in a throwaway copy of the app from its own components, stylesheet and data, and shot as the app renders it, never drawn as a sketch. The page is a prototype page in the style of the spec and the PR proof (the goal, the facts and what was removed, the screen as it is now, the variants one under another, one question to pick), published as an artifact; the pick then goes into the spec or the build.
when_to_use: The owner asks to see versions of a screen, "prototype-ui", "pokaż kilka wersji", "zaproponuj wygląd", "jak to mogłoby wyglądać", or says a screen looks wrong or unintuitive without saying how it should look.
argument-hint: "[which screen, and what is wrong with it]"
---

# Prototype UI

A few real looks of one screen, for the owner to pick from by looking. Real means the app renders it: its components,
its stylesheet, its fonts, the data the screen gets. A sketch of boxes is not a look, and the owner cannot judge one.

## Read before writing

- `${CLAUDE_PLUGIN_ROOT}/shared/rules/light-text.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/linear-page.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/show-it.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/details-on-request.md`
- `${CLAUDE_PLUGIN_ROOT}/shared/rules/goal-first.md`
- `${CLAUDE_PLUGIN_ROOT}/hooks/context/first-principles.md`: how the variants are derived from the goal
- `${CLAUDE_PLUGIN_ROOT}/shared/authoring.md`: the page workflow (create, check, publish, register, hand off) and the review loop
- `${CLAUDE_PLUGIN_ROOT}/shared/kinds/prototype.html`: the skeleton `vdoc.py new prototype <slug>` starts the page
  from; its comments name the block files of `${CLAUDE_PLUGIN_ROOT}/shared/blocks/` that fit each part

Publishing mode: **${user_config.publish_mode}** (`artifact` or `local`; see authoring.md; if a placeholder shows, use `artifact`).

Which screen: $ARGUMENTS (if empty, the screen the conversation is about).

## 1. The goal and the facts

Say in one sentence what the reader of the screen must see or do there; every variant is judged by it. Fixed: the
data the screen gets (its contract) and the app's components and look. An idea the owner named is not fixed: it
becomes a variant as the owner said it, and the goal behind it is asked about when it is not clear. Everything else is open: the layout, the order, what stands out. Ask of each part of the
screen as it is now whether it serves the goal; what does not is removed from every variant, and said so.

## 2. Three to five really different ideas

Each variant puts something else first (the time, the newest event, the verdict, a comparison), never a recolour of
another. The screen as it is now is not a variant: it stands in the goal, as the before. Choose the one that serves the
goal best as the recommended one.

## 3. Build each in the app, in a throwaway copy

- **A copy of its own**: a scratch worktree of the branch that has the screen, never a branch that gets merged and
  never the owner's running app. Nothing of it is committed.
- **The app's own parts**: its components, its stylesheet, its formatting of dates and numbers, its texts. A dev-only
  page of that copy renders the screen with one variant at a time, picked by a query parameter, beside the current one.
- **The data the screen really gets**: the shape of its API. Use the app's test data, or sample data of a made-up
  company or person said once on the page to be sample data; never real customer data on a published page.
- **Its own dev server**, on a free port, started in the background; it and the throwaway copy are gone when the task ends.

## 4. Shoot each the same way

Every variant and the current screen are shot with the same data, width and theme, so they compare at a glance: the
project's own screenshot tool when its frame fits the screen, otherwise
`vdoc.py shot <url> <png> --size <width>x<height>` with the width the screen really has and a height that fits it
(no `--crop` on an app's screen). The `suwagent:recorder` agent shoots them all in one brief, from the addresses and
the notes you give it; look at what it returns. A variant whose idea is a movement or a click gets a short recording from the
project's recorder.

## 5. The page

Create it with `vdoc.py new prototype <slug>` (the slug of the spec of this work when there is one) and replace the
skeleton's placeholders:

1. **Header**: the question as the title ("Oś czasu wątku: która wersja?"), the state marks.
2. `goal`, titled "Cel i fakty": the goal, the facts and what was removed (`goal-first.md`), then the screen
   now and one line saying which data is shown.
3. `variants`: three to five figures of `blocks/variant.md`, the recommended one first. The notes on each picture
   (`blocks/noted.md`) show where it differs from the screen of today; above it stay only the name and the idea in one sentence.
4. `pick`: one question with one radio per variant, the recommended one marked.
5. The last line: what can be asked for (another variant, a mix, the dark theme, the narrow width).

Then check, publish and register as authoring.md says. The page is a working page of one task (`hooks/context/method.md`,
section 8).

## 6. After the pick

Follow the hand-off step in authoring.md, naming the recommended variant in one sentence. The owner's pick (or a mix
of two) goes into the work: when there is a spec, what it settles becomes a criterion and the spec links to this page; then the build on the feature branch.
