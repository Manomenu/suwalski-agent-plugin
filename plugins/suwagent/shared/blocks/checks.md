# Criteria

The acceptance criteria of a spec, grouped by situation under an `<h3>`. A criterion is its id, a
bold lead and one sentence (`rules/light-text.md`).

```html
<h3>Gdy eksportujesz</h3>
<ul class="checks">
  <li><code>AC-export-csv-1</code> <b>Eksport widzi tylko analityk i wyżej.</b> Przycisk „Eksportuj CSV” jest dla ról <code>analyst</code> i <code>admin</code>.</li>
</ul>
```

- Write the criteria without ids; `vdoc.py ids <spec>` gives each its `AC-<feature>-<n>`.
- On a spec the page adds, in the browser only, a button per criterion that copies a prompt asking
  how its tests check it. Never write such buttons into the file.
- Outside a spec an item may carry `data-status` (`pass`, `fail`, `partial`, `skipped`) and a
  `<span class="evidence">` with the test, command or file:line that shows it.
