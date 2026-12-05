# Links: how things connect

Rows of "A —does→ B", for work spread over several repositories or packages: what was released and
who uses it now. A recap puts it in the optional `links` part, only when things connect.

```html
<div class="links">
  <div class="row">
    <div class="node"><b>reportkit 0.16.2</b><span>history with a fixed place for pages</span></div>
    <span class="edge">used by</span>
    <div class="node"><b>admin app</b><span>the history screens</span></div>
  </div>
  <div class="row">
    <div class="node"><b>backkit 0.6.0</b><span>log entries carry the exception text</span></div>
    <span class="edge">used by</span>
    <div class="node"><b>service template</b><span>the leak test</span></div>
  </div>
</div>
```

- A `node` is a name in bold and one grey line of what it is or holds.
- The `edge` is a short verb; the arrow is drawn by the page. On a phone a row stacks
  top to bottom and the arrow points down; the text never shrinks.
