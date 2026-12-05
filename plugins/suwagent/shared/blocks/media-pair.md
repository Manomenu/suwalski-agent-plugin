# Before / after media

One picture of the state before a change and one after it, as `rules/show-it.md` says. Wide screens
show both side by side; at 700px and below a "Przed"/"Po" toggle (labels follow the page language,
built by the script, never written by hand) shows one at a time, "after" first. With only the
`after` figure it takes the full width.

```html
<div class="media-pair">
  <figure class="media before">
    <video controls preload="metadata" src="media/2026-10-25-export-csv/before.webm"></video>
    <figcaption>Przed: przycisk nic nie robi</figcaption>
  </figure>
  <figure class="media after">
    <img src="img/2026-10-25-export-csv-after.png" alt="Lista raportów z przyciskiem Eksportuj CSV">
    <figcaption>Po: plik CSV pobiera się od razu</figcaption>
  </figure>
</div>
```

- A figure holds a `<video controls preload="metadata">`, an `<img>`, a sketch (the wireframe of
  `components.md`, only when the product cannot run, said to be a sketch) or a sequence (`seq.md`),
  and a `<figcaption>` that says what it shows.
- Files go under `img/` or `media/` next to the page; `vdoc.py check` lists them for publishing.
