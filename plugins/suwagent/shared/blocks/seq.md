# Sequence: who does what, in order

A small picture of an order of events between several actors, drawn from page text. Use it when a
change altered that order: one `seq` before and one after, in the two figures of `media-pair.md`.

```html
<div class="media-pair">
  <figure class="media before"><ol class="seq">
    <li><span class="who">Shipping agent</span>starts the simplifier in the background</li>
    <li><span class="who">Shipping agent</span>says "I'll wait for the report" and ends its turn</li>
    <li class="bad"><span class="who">Nobody</span>resumes shipping; no pull request</li>
  </ol><figcaption>Before: the result goes to the wrong conversation</figcaption></figure>
  <figure class="media after"><ol class="seq">
    <li><span class="who">Shipping agent</span>starts the simplifier in the background</li>
    <li><span class="who">Simplifier</span>writes the result to a file</li>
    <li class="ok"><span class="who">Shipping agent</span>reads the file and opens the pull request</li>
  </ol><figcaption>After: the result waits in a file</figcaption></figure>
</div>
```

- One step per item: the actor in `span.who`, then what it does, in plain words.
- `bad` marks the step where it went wrong, `ok` the step that is now reached. Three to five steps.
- Plain HTML at the page's text size: it never loads late and never shrinks.
