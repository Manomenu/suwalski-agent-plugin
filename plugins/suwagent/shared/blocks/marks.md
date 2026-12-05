# State marks

A row of short marks right under the title of a proof or a recap, as `rules/linear-page.md` says.
Each mark is a count or a state the reader can act on, never a description.

```html
<ul class="marks">
  <li class="mark holds">5 of 5 merged</li>
  <li class="mark holds">CI green</li>
  <li class="mark waits">1 unverified</li>
  <li class="mark waits">3 wait for you</li>
</ul>
```

- `holds` (green): done and true. `waits` (orange): something is unverified or waits on the owner.
  `broken` (red): something fails. No class (grey): a plain fact, such as `nothing remains`.
- Three or four marks. A page where nothing waits shows only green and grey.
- It goes inside `<header class="doc-head">`, after the `<h1>`.
