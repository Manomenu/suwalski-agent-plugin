# Flow (boards)

Stages of a process left to right with arrows between them, top to bottom on a phone. `alt` colours
a stage differently, such as the one a person does.

```html
<div class="flow">
  <div><span class="tag accent">import</span><h4>Read</h4><p class="when">CSV, Excel, SQL</p><ul><li>types detected</li></ul></div>
  <div class="alt"><span class="tag note">you</span><h4>Review</h4><p class="when">in the browser</p><div class="foot"><span class="btn ok">✅ Approve</span></div></div>
  <div><span class="tag accent">export</span><h4>Publish</h4><p class="when">PDF and a link</p></div>
</div>
```

- At most five stages, a phrase per line.
