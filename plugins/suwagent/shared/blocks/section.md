# Section

Every part of a page is a `<section>` with an `<h2>` first. `data-role` names the part: `vdoc.py check`
reads it, and on a spec or a plan the page adds a quiet comment button to each section from it. The
roles of a kind and their order are in its skeleton (`kinds/<kind>.html`).

```html
<section data-role="approach">
  <h2>Podejście</h2>
  <p>…</p>
</section>
```

- Write only plain HTML with the classes of `blocks/`; never `<style>` or colours of your own. The
  template draws every block in both themes.
- Labels such as "Decyzja" come from the page language (`vdoc.py new --lang`).
