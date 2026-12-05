# Callout

A short boxed note with a label from the page language. `decision` holds a choice and its reason;
`assumption` marks what was inferred, not read in the code or the runs.

```html
<div class="callout decision"><p>Streamujemy CSV zamiast budować go w pamięci, bo raporty mają do 2 mln wierszy.</p></div>
<div class="callout assumption"><p>…</p></div>  <!-- inferred, not read -->
<div class="callout risk"><p>…</p></div>
<div class="callout warn"><p>…</p></div>
<div class="callout note"><p>…</p></div>
<div class="callout ok"><p>…</p></div>          <!-- a verified fact, e.g. a test that passed -->
<div class="callout note" data-label="Poza zakresem"><p>…</p></div>  <!-- a label of your own -->
```

- One or two sentences inside; a longer note is a section of its own.
