# Screenshot with notes

A screenshot that explains itself: a frame around each thing worth seeing, and an arrow from its note. The page draws
the frames, the numbers and the arrows; on a phone, or in a narrow column, the numbers stay on the picture and the
notes stand under it in the page's text size.

```html
<figure class="noted">
  <img src="img/2026-10-25-export-csv-after.png" alt="Lista raportów z przyciskiem Eksportuj CSV">
  <ol>
    <li data-at="612 24 150 36"><b>Nowe:</b> pobierasz listę, a kod zapisuje ją jako CSV.</li>
    <li data-at="20 90 742 40"><b>Zmiana:</b> filtr działa też na pobierany plik.</li>
  </ol>
  <figcaption>Lista raportów po zmianie</figcaption>
</figure>
```

- `data-at` is `x y width height` of the thing, in the picture's own pixels, read from the picture or measured in the
  browser that shot it (times its scale). Look at the page after: every frame sits on what its note is about.
- An arrow comes from the right edge of the picture. When it would cross out a button, make the frame reach past that button.
- Show the part of the screen the notes are about, not the whole window: `vdoc.py crop <in> <out> "x y w h"`. `check` refuses
  a note about something under 14 px high on a phone, a picture under 600 px wide (blurred) and frames that cover each
  other (one may lie inside another). A before/after pair with notes stands one under the other.
- One to six notes, in the order they are met, each at most 12 words after its bold lead, in the reader's words: how it
  works, who does it (the user, the code or an AI model) and why, as far as the picture does not say it. An icon gets
  its meaning said.
- The bold lead says what the note is: "Nowe:", "Zmiana:", "Było:", "Znikło:".
- `noted` also goes on the figure of another block: `class="media after noted"`, `class="variant noted"`.
- More than six things to say: show a smaller part of the screen, or two pictures.
- A picture that needs no notes says why: `<img data-plain="ekran bez zmian, dla porównania" …>`. `vdoc.py check`
  refuses a picture with neither.
