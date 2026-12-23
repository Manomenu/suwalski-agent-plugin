# Show it

How a suwagent page shows instead of telling. Where a kind takes its recordings from in detail is
in its skill.

- **What is said to have changed visibly is shown, before and after**, as screenshots or
  recordings. The reader should see how it looks, not read about it.
- **A spec shows no screens: no screenshot, recording or sketch of one.** It says what, and a picture of a
  screen answers how. The look is settled on a prototype page, which the spec may link to.
- **What is new is shown after only.** It has no before.
- **Sources: the project's own recorder, else the author's own screenshots of the running
  product**, said in one line to be the author's own. Never the recordings of CI's tests: nothing
  can be seen in them.
- **What a screenshot shows is explained on it, not beside it.** Each one is a `blocks/noted.md`: frames, arrows and short
  notes on the picture, and the text around it does not repeat them. The reader sees at once what is meant and
  where. A picture that needs no notes says why (`vdoc.py check` refuses one with neither).
- **A recording explains itself too: it stops before each click that matters and shows a note with an arrow**, long
  enough to read, saying how the thing works, who does it and why. The notes are part of the video, so they are there
  on every player and phone. The project's recorder draws them; one without that step gets it before its recordings
  are shown.
- **A recording only where something moves; a still state is a screenshot.** A video of one
  screen makes the reader wait for nothing (`vdoc.py check` refuses a recording in which nothing
  changes once it has loaded).
- **An explanatory film is offered only when all three hold: the user decides about something that
  happens over time, has not seen it work, and one picture cannot show it.** Proof is no such film.
- **A recording that reaches a page longer than the screen scrolls to what it is meant to show, at
  a reading pace.** A recorder without that step gets it before its recordings are shown.
- **Never an invented picture.** A sketch only when the product cannot be run, labelled as a
  sketch: a picture that looks real is believed.
- **Each thing a page says was changed gets a before/after picture of what it is about**, or one
  sentence saying nothing visible or conceptual changed. The frame is `blocks/before-after.md`; its
  sides hold whatever shows it best: a screen, an order of events between actors, a console of a
  command-line product, a short example. The reader sees what it is about before reading how.
- **A comparison is a table, not a paragraph.** Rows and columns compare at a glance.
- **Every number stands next to what it is compared with: its own trend or zero.** A bare number or a
  threshold nobody can give the reason of cannot be judged.
- **Evidence is never trimmed and not counted by the text limits.** It is looked at, not read.
- **A picture built from page blocks keeps the page's text size: a wide one stacks, it never
  shrinks; a drawn diagram is shown whole and the reader zooms and drags it.** A shrunk picture
  cannot be read, and a diagram cut off at the edge cannot be followed.
