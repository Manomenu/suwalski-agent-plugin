# Cards (boards)

A grid of features or commands, one card each: an `ico` (an emoji), a name, a `when` line, one line
of what it gives and a `foot` with a tag. `group` is a heading that separates two grids.

```html
<div class="group">📄 Commands</div>
<div class="cards" style="--cols:3">
  <div><span class="ico">🚀</span><h4><code>run</code></h4><p class="when">once, now</p><p>runs the query and writes the report</p><div class="foot"><span class="tag accent">manual</span></div></div>
</div>
```

- `--cols:N` is the number of cards or half of it, so no card is left alone in a row.
