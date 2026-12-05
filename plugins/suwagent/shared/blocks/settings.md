# Settings (boards)

Options as they look in a settings screen: a `toggle` (`off` for a switch that is off), a `seg` with
the `on` choice, or a `tag` such as "always on". `fixed` marks one that cannot be changed.

```html
<div class="settings" style="--cols:2">
  <div class="setting"><h4>Email the link</h4><p>after every scheduled run</p><span class="toggle"></span></div>
  <div class="setting"><h4>Format</h4><p>the default output</p><span class="seg"><span class="on">PDF</span><span>CSV</span></span></div>
</div>
```

- `--cols` works as in `cards.md`.
