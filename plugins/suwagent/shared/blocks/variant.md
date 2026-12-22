# Variant

One look of a screen on a prototype page: its idea first, read before looking, then the real screen as the app
renders it. A sketch is not a variant (`rules/show-it.md`): build it in the app and shoot it.

```html
<figure class="variant noted">
  <figcaption><b>A · Linia z kropkami.</b> Każde zdarzenie to kropka na pionowej linii, w kolorze oceny.<span class="note">Kosztem: zajmuje najwięcej miejsca.</span></figcaption>
  <img src="img/2026-12-05-thread-timeline-a.png" alt="Wątki jako pionowa linia z kropkami">
  <ol>
    <li data-at="40 60 24 320"><b>Nowe:</b> linia łączy zdarzenia w kolejności.</li>
    <li data-at="40 120 24 24"><b>Nowe:</b> kolor kropki to ocena zdarzenia.</li>
  </ol>
</figure>
```

- A letter and a short name in the bold lead, so the pick can name it: "A · Linia z kropkami".
- The idea in one sentence, what it gives up in the grey `note`.
- The notes on the picture (`noted.md`) say where it differs from the screen of today; the caption does not repeat them.
- One `<img>`, or a `<video controls preload="metadata">` when the idea is a movement or a click. Every variant is
  shot the same way (the same data, width and theme), so they compare at a glance.
