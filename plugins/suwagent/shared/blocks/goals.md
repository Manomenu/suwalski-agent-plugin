# Goals, each with what is fixed under it

The `goal` part of an analysis: one to three goals, the main one first. Each is an outcome for the user as an `<h3 class="goal">`, then
one `<p class="by">` that says who set it, when and why, then its fixed points as leads whose grey note opens with their kind.

```html
<section data-role="goal">
  <h2>Cele i stałe</h2>
  <h3 class="goal">W kilka minut wiesz, czy teza każdej z 20 spółek nadal stoi.</h3>
  <p class="by"><b>Ustalił:</b> Ty, 5 grudnia, bo masz minuty dziennie.</p>
  <ul class="leads">
    <li><b>Decyzję o akcjach podejmujesz sam.</b> Produkt odsiewa sygnał, nie doradza.<span class="note">Twoja decyzja: produkt nie zna Twojego portfela</span></li>
    <li><b>Lista się kończy.</b> Bez końca nie wiesz, kiedy przestać.<span class="note">Wymaganie: Ty, bo mierzysz uwagę</span></li>
    <li><b>Darmowy plan daje 25 zapytań dziennie.</b> Wystarcza na 20 spółek.<span class="note">Ograniczenie: umowa dostawcy, cennik z 5 grudnia</span></li>
  </ul>
  <h3 class="goal">Wiesz, skąd wziął się każdy fakt.</h3>
  <p class="by"><b>Zaproponował:</b> agent, bo bez źródła nie da się go sprawdzić.</p>
  <h3>Wspólne dla obu celów</h3>
  <ul class="leads">…</ul>
</section>
```

- `Ustalił:` / `Set by:` is the owner, with the reason; `Zaproponował:` / `Proposed by:` is the agent, until the owner approves it.
- To the kinds of `rules/goal-first.md` an analysis adds two: `Requirement:` (`Wymaganie:`), what the result must do, with its
  author and reason, and `Constraint:` (`Ograniczenie:`), a limit from outside that was checked: a law, a contract, a platform.
- A fixed point two goals share is written once, under a last `<h3>` without the class.
