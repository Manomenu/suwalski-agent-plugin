# Terminal

A console as it looks: a command and its output, always dark, so it reads the same in both themes.

```html
<div class="term"><span class="dim">$</span> reportgen run sales.sql --pdf
<b>wrote</b> sales-2026-10.pdf (12 pages)</div>
```

- It shows the process, not what a user sees, so it is never used to show how the work was done.
- It is used only when the console is the product's screen (a command-line tool): as the content
  of a side of `before-after.md`, or of a scenario step.
- `span.dim` greys the prompt, `b` stands out; the text keeps its own line breaks.
