# Goal and what is fixed

The first part of a plan, a spec and a prototype (`rules/goal-first.md`): the goal in one sentence, what is fixed
as leads whose grey note says where it comes from (a checked source, or the owner with the reason), a requirement the
agent added tagged as its proposal, and, when something was dropped, one grey line.

```html
<section data-role="goal">
  <h2>Cel i stałe</h2>
  <p><b>Cel:</b> w kilka minut wiesz, czy teza każdej z 20 spółek nadal stoi.</p>
  <ul class="leads">
    <li><b>Masz minuty dziennie na 20 spółek.</b> Każdy element musi skracać czytanie.<span class="note">Ty: liczysz uwagę, nie ilość informacji</span></li>
    <li><b>Decyzję o akcjach podejmujesz sam.</b> Produkt odsiewa sygnał, nie doradza.<span class="note">Ty: produkt nie zna Twojego portfela</span></li>
    <li><b>Lista kończy się po 5 pozycjach.</b> <span class="tag note">propozycja agenta</span> Więcej nie przeczytasz rano.<span class="note">Pomiar: 5 pozycji to ok. 3 minuty czytania</span></li>
  </ul>
  <p class="muted">Usunięte: feed newsów, bo więcej nagłówków to więcej czytania.</p>
</section>
```

- On a recap the part judges the goal instead: `<p><b>Cel:</b> …</p>`, then one sentence whether it is reached, closer or not
  closer, then the fixed rules and decisions as `checks.md` items with `data-status` `pass` (held) or `fail`
  (broken) and their `evidence`.
- A PR proof puts it in its task part: the goal and the fixed points the change touches, as leads. Its result then opens
  with one sentence whether the goal is reached and the fixed points held, naming one that broke.
