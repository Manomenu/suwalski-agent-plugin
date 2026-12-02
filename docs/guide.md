# Ściąga: jak pracować z suwagentem i suwgate

Jedna strona dla człowieka i dla agenta. To samo w przeglądarce: <https://claude.ai/artifact/DYhKHcTSKcTCosorShCWNs> (prywatny artefakt właściciela). Źródło obrazków: [`visual/board/guide.html`](visual/board/guide.html); po zmianie `python3 plugins/suwagent/scripts/vdoc.py render docs/visual/board/guide.html`.

## Ty

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="visual/board/img/guide/dzien-dark.png">
  <img alt="Twój dzień w 5 krokach: opisz zadanie, zatwierdź spec, agent buduje z bramką po każdej turze, shipuj (większa zmiana: też upraszczanie i recenzent), czytasz PR proof i mergujesz. Mała zmiana: tylko kroki 1, 3, 4." src="visual/board/img/guide/dzien-light.png" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="visual/board/img/guide/co-piszesz-dark.png">
  <img alt="Co wpisujesz: nowa funkcja albo zmiana zachowania: zrób spec; zmiana gotowa: shipuj (/suwgate:ship); stan repozytorium: /suwgate:dashboard-open; rób beze mnie: autopilot; dużo czytania: orchestrate; raz w tygodniu: garden (/suwgate:garden)." src="visual/board/img/guide/co-piszesz-light.png" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="visual/board/img/guide/samo-dark.png">
  <img alt="Co dzieje się samo: szybka bramka po każdej turze, push bez ship odrzucony, pełna bramka w CI (suwgate); pytanie przed merge, osobny recenzent (mała zmiana go pomija), strony zamiast ścian tekstu (suwagent)." src="visual/board/img/guide/samo-light.png" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="visual/board/img/guide/gdzie-patrzec-dark.png">
  <img alt="Gdzie patrzysz: spec (co agent chce zbudować), PR proof (co zbudował i czy działa), dashboard (co się psuje, czy mur stoi). Reszty nie musisz znać." src="visual/board/img/guide/gdzie-patrzec-light.png" width="100%">
</picture>

## Dwa pluginy

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="visual/board/img/guide/kto-co-dark.png">
  <img alt="Kto co robi. suwagent: strony do przeglądu (spec, plan, recap, PR proof, przegląd diffu) i sposoby pracy (autopilot, orchestrate); nie wie o suwgate. suwgate: bramka, haki, ship z upraszczaniem i przeglądem, garden, dashboard i dane dla agenta; korzysta ze stron suwagenta." src="visual/board/img/guide/kto-co-light.png" width="100%">
</picture>

## Agent

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="visual/board/img/guide/agent-widzi-dark.png">
  <img alt="Co dociera do agenta. Zawsze: mapa pracy w 5 krokach, umowa i skrót metody (około 6 KB na start sesji), żywy stan repozytorium (wersja suwgate, brakujące haki, ostatnia bramka), lista umiejętności, reguły repozytorium. Dopiero gdy sam otworzy: pełna metoda, treść umiejętności, dane z dashboardu przez umiejętność insights, specyfikacje i dokumentacja suwgate. Nigdy sam: ochrona gałęzi na GitHubie, wynik CI, poprzednie sesje." src="visual/board/img/guide/agent-widzi-light.png" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="visual/board/img/guide/agent-haki-dark.png">
  <img alt="Co zatrzyma agenta, nawet gdy nic nie przeczytał: zmiana bramki albo pliku generowanego: odmowa; koniec tury z czerwoną szybką bramką: tura się nie kończy; commit z sekretem albo przy czerwonej bramce: odrzucony; push albo pull request bez ship: odrzucone (suwgate); merge do głównej gałęzi albo force-push: pyta Ciebie; koniec tury z błędną stroną wizualną: tura się nie kończy (suwagent)." src="visual/board/img/guide/agent-haki-light.png" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="visual/board/img/guide/agent-prosby-dark.png">
  <img alt="Co jest tylko prośbą i może zostać pominięte: spec i plan przed kodem, upraszczanie i recenzent wewnątrz ship, strona PR proof, przeczytanie pełnej metody, sprawdzenie aktualnej dokumentacji. Czego agent nie pominie: szybka bramka po każdej turze, ship przed pull requestem, pełna bramka w CI, zakaz zmiany bramki, Twoja zgoda na merge." src="visual/board/img/guide/agent-prosby-light.png" width="100%">
</picture>

Wniosek: to, co ma się dziać zawsze, musi mieć hak albo strażnika.
