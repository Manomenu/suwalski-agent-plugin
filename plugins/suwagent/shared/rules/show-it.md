# Show it

How a suwagent page shows instead of telling. Where a kind takes its recordings from in detail is
in its skill.

- **What is said to have changed visibly is shown, before and after**, as screenshots or
  recordings. The reader should see how it looks, not read about it.
- **What is new is shown after only.** It has no before.
- **Sources, in this order: the CI recordings, the project's own recorder, the author's own
  screenshots of the running product**, the last said in one line to be the author's own. The
  earlier a source, the less it depends on the writer.
- **A recording only where something moves; a still state is a screenshot.** A video that only
  shows one screen makes the reader wait for nothing (`vdoc.py check` refuses one in which nothing
  moves after its first second).
- **A recording that reaches a page longer than the screen scrolls it to its end, at a reading
  pace.** The reader must see all of what it shows, not its top. The recorder guards it: a recording
  that ends on a long page without showing its end fails. A project recorder without that guard gets
  it before its recordings are shown; until then the author watches each recording to its end.
- **Never an invented picture.** A sketch only when the product cannot be run, labelled as a
  sketch: a picture that looks real is believed.
- **Each thing a page says was changed gets a before/after picture of what it is about**, or one
  sentence saying nothing visible or conceptual changed. The frame is `blocks/before-after.md`; its
  sides hold whatever shows it best: a screen, an order of events between actors, a console of a
  command-line product, a short example. The reader sees what it is about before reading how.
- **A comparison is a table, not a paragraph.** Rows and columns compare at a glance.
- **Evidence is never trimmed and not counted by the text limits.** It is looked at, not read.
- **A picture built from page blocks keeps the page's text size: a wide one stacks, it never
  shrinks; a drawn diagram is shown whole and the reader zooms and drags it.** A shrunk picture
  cannot be read, and a diagram cut off at the edge cannot be followed.
