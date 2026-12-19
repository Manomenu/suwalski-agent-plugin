# Goal and the facts

The first part of a plan, a spec and a prototype (`rules/goal-first.md`): the goal in one sentence, the facts
as leads whose grey note opens with its kind (`rules/goal-first.md`: fact, your decision, assumption, agent's
proposal) and says where it comes from, and, when something was dropped, one grey line.

```html
<section data-role="goal">
  <h2>Cel i fakty</h2>
  <p><b>Cel:</b> w kilka minut wiesz, czy teza każdej z 20 spółek nadal stoi.</p>
  <ul class="leads">
    <li><b>Masz minuty dziennie na 20 spółek.</b> Każdy element musi skracać czytanie.<span class="note">Twoja decyzja: liczysz uwagę, nie ilość informacji</span></li>
    <li><b>Decyzję o akcjach podejmujesz sam.</b> Produkt odsiewa sygnał, nie doradza.<span class="note">Twoja decyzja: produkt nie zna Twojego portfela</span></li>
    <li><b>Lista kończy się po 5 pozycjach.</b> Więcej nie przeczytasz rano.<span class="note">Propozycja agenta: 5 pozycji to ok. 3 minuty czytania</span></li>
    <li><b>Dane kursów z darmowego planu, 25 zapytań dziennie.</b> Wystarcza dla 20 spółek.<span class="note">Założenie: limit dostawcy; płatny plan to sprawdzić przy 25 spółkach</span></li>
  </ul>
  <p class="muted">Usunięte: feed newsów, bo więcej nagłówków to więcej czytania.</p>
</section>
```

- On a recap the part judges the goal instead: `<p><b>Cel:</b> …</p>`, then one sentence whether it is reached, closer or not
  closer, then the fixed rules and decisions as `checks.md` items with `data-status` `pass` (held) or `fail`
  (broken) and their `evidence`.
- A PR proof puts it in its task part: the goal and the facts the change touches, as leads. Its result then opens
  with one sentence whether the goal is reached and the facts held, naming one that broke.
