# Wireframe

A low-fidelity sketch of a screen, with real labels and real data. It is a sketch: say so where it
stands in for a screen that cannot be shown running (`rules/show-it.md`).

```html
<div class="wire after"><span class="wf-label">Po</span>
  <div class="wf-bar"><b>Raporty</b><span class="wf-grow"></span><span class="wf-input">Szukaj…</span></div>
  <div class="wf-body">
    <div class="wf-card wf-row"><span class="wf-grow">Sprzedaż Q3</span><span class="wf-muted">12 400 wierszy</span><span class="wf-btn wf-new">Eksportuj CSV</span></div>
  </div>
</div>
```

- Pieces: `wire` (the frame; `after` for the new state), `wf-label`, `wf-bar`, `wf-body`, `wf-row`,
  `wf-grow`, `wf-card`, `wf-btn` (`primary`), `wf-input`, `wf-muted`, `wf-line` (a line of text).
- `wf-new` marks what is new, `wf-gone` what goes away.
- Before and after: one `wire` in each side of `before-after.md`.
