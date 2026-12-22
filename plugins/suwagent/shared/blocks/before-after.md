# Before / after

The one frame for "what this is about": the state before a change on the left, after it on the
right, as `rules/show-it.md` says. Wide screens show both side by side; at 700px and below a
"Przed"/"Po" toggle (labels follow the page language, built by the script, never written by hand)
shows one at a time, "after" first. With only the `after` side it takes the full width.

```html
<div class="media-pair">
  <figure class="media before">
    <video controls preload="metadata" src="media/2026-10-25-export-csv/before.webm"></video>
    <figcaption>Przed: przycisk nic nie robi</figcaption>
  </figure>
  <figure class="media after noted">
    <img src="img/2026-10-25-export-csv-after.png" alt="Lista raportów z przyciskiem Eksportuj CSV">
    <ol><li data-at="612 24 150 36"><b>Nowe:</b> pobierasz listę jako CSV.</li></ol>
    <figcaption>Po: plik CSV pobiera się od razu</figcaption>
  </figure>
</div>
```

- The frame is fixed, the content is not. A side holds one of: a screenshot with its notes (`noted.md`), a recording
  (`<video controls preload="metadata">`), a sequence (`seq.md`), a sketch (`wireframe.md`, said to
  be a sketch), a console (`terminal.md`, only for a command-line product)
  or a short text example (a `<p>` or a small `<table>`: an input and what came out).
- Both sides hold the same kind of content, so they compare at a glance. Each has a
  `<figcaption>` saying what it shows.
- Files go under `img/` or `media/` next to the page; `vdoc.py check` lists them for publishing.
