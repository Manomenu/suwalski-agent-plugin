# Diagram (Mermaid)

A picture from the page's own blocks comes first: a sequence (`seq.md`), links between repositories
(`links.md`), steps (`steps.md`), a before/after (`before-after.md`). Mermaid is for what those can't
draw: states, a graph with branches, a sequence of many actors. At most about a dozen nodes; a bigger
one is split into two diagrams, each with its own question.

```html
<script type="text/x-mermaid" data-caption="Stany zadania eksportu">
stateDiagram-v2
  [*] --> Czeka
  Czeka --> Trwa: worker bierze zadanie
  Trwa --> Gotowe: plik zapisany
  Trwa --> Błąd: wyjątek
  Błąd --> Czeka: ponowienie (max 3)
</script>
```

- The source is raw inside the script tag, with no HTML escaping. `<pre class="mermaid">` is read too,
  its source HTML-escaped.
- Then draw it into the page: `vdoc.py diagrams <page>`. It draws every diagram to SVG with a pinned
  Mermaid in a headless Chrome or Firefox, light and dark, and keeps the source inside the figure. A
  diagram Mermaid can't read stops it with Mermaid's message, and nothing is written. Running it again
  draws only what changed. `check` fails while a diagram is not drawn or changed after drawing.
- The reader's page loads nothing for it. The diagram is shown whole, fitted to the column. Zoomed or
  clicked, the figure becomes the viewport, full width and at least 60% of the window high (or the
  whole window, opened large); the reader zooms (wheel after a click, Ctrl+wheel, pinch, the buttons
  above it, + − 0 keys) and drags it, up to four times its natural size, with the text sharp. A page drawn before this keeps working after
  `vdoc.py refresh`, without drawing again.
- Pick the type by the question it answers: `stateDiagram-v2` (states), `sequenceDiagram` (who calls
  whom), `flowchart` (structure, data flow), `erDiagram` (data model). Short labels, real names.
