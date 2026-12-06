# Road

The goals of a roadmap one under another on a vertical line, each an outcome for the user written as a sentence they
would say once it holds. No tasks: they run in parallel and live in the project's threads, issues or pull requests.

```html
<ol class="road">
  <li class="done"><span class="dot"></span><span class="state">Osiągnięty · grudzień 2026</span>
    <h3>Prowadzę tezę jednej spółki od początku do końca.</h3>
    <p class="refs"><a href="https://claude.ai/artifact/…">Żywa teza</a></p></li>
  <li class="now"><span class="dot"></span><span class="state">W toku</span>
    <h3>Każdego ranka w kilka minut wiem, które założenia się ruszyły.</h3>
    <p><span class="lbl">Po czym poznasz:</span> 5 minut dziennie na 20 spółek.</p>
    <p><span class="lbl">Jak daleko:</span> wątki są przypięte do założeń; przebieg co rano w budowie.</p></li>
  <li class="next"><span class="dot"></span><span class="state">Następny</span>
    <h3>Przed wynikami kwartalnymi wiem, na co czekam.</h3>
    <p><span class="lbl">Po czym poznasz:</span> tydzień przed wynikami lista tego, co ma paść.</p></li>
  <li class="later"><span class="dot"></span><span class="state">Później, bez kolejności</span>
    <h3>Pomysły, które czekają.</h3>
    <ul class="ideas"><li>O zmianie tezy dowiaduję się bez otwierania aplikacji.<small>E-mail.</small></li></ul></li>
</ol>
```

- `vdoc.py check` holds the order `done`, `now`, `next`, `later` and exactly one `now`.
- Each goal states how the user knows it holds ("Po czym poznasz"); the one we are at also says how far it is.
- `refs` link the specs or pages that carry the goal; a reached goal keeps only them.
