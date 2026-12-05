# Lead list

Items that each open with a bold lead and one sentence (`rules/light-text.md`), separated by hairlines.
A recap uses it for `done` (each item ends with a link to its pull request or PR proof) and for
`decided` (each item ends with a grey note on how hard it is to undo).

```html
<ul class="leads">
  <li><b>Shipping no longer stalls after simplifying.</b> The shipping agent waits for the result and
    opens the pull request itself. <a class="where" href="https://github.com/org/repo/pull/60">repo #60</a></li>
  <li><b>The simplifier writes its result to a file.</b> Shipping waits for that file instead of a message.
    <span class="note">Undo: easy, the text of three plugin files.</span></li>
</ul>
```

- `a.where` names the repository and the number, so the reader knows where it leads.
- `span.note` is the grey line under the sentence: how hard to undo, or a consequence.
- An item may hold a picture under its sentence: `media-pair.md`, `seq.md`.
- Numbered, for actions: `actions.md`.
