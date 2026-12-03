# page-13211 — Docelowa strona główna

Projekt pełnego wydania, [zgłoszenie #28](https://github.com/dobrestronynl-hub/ZSP6/issues/28). **Nie zastępuje obecnej zapowiedzi i nie jest zgodą na wdrożenie.** `content.html` do `<main class="z6">`, `style.css` po `base.css`, bez JS i pop-upu. Ankieta obecnej zapowiedzi nie została automatycznie przeniesiona do przyszłego homepage.

Źródła odczytane 3 grudnia 2026:

- [Homepage](https://zsp6tom.pl/), `dist/series/sources/page-13211.json` (modyfikacja 9 września 2026): dwie szkoły, motto, adres i cztery kierunki.
- Rekordy ofert page-3467,3520,23255,23259: specjalizacje, kwalifikacje, social media i profil kosmetyczny.
- [Aktualności](https://zsp6tom.pl/?p=23120), `dist/series/sources/post-23120.json`: rozstrzygnięcie „Portret bez twarzy” **24 listopada 2026** i konkurs „Akcja Kreacja” **23 listopada 2026**. Linki prowadzą do rzeczywistych galerii zawierających prace/relację, nie fikcyjnych nowych newsów.
- `content/inventory.json`: istniejące adresy działów dla ucznia, rodzica, maturzysty, biblioteki i wsparcia.
- Audyt Rekrutacji page-2537: oferta 2026/27 i zakończony nabór.

Układ: motto i wejście w ofertę → codzienne sprawy ucznia → cztery kierunki → dwie rzeczywiste wiadomości → galerie → kontakt i wsparcie. Pomarańcz #e76415; motto i końcowy nagłówek bez kropek. Dwie ramki po 2400 × 1600 px. Brak nazwisk uczniów, fotografii, niezweryfikowanych rankingów, faxu i gwarancji stypendiów. „Młodzi zawodowcy” oraz wzmianki historyczne z dotychczasowego homepage pozostają w źródle do dalszej redakcji, nie są zastępowane nowymi obietnicami.

## Integracja

1. Zachować ID 13211 i adres `/`. Mylący slug `aktualnosci` nie zmienia faktu, że rejestr przypisuje ten rekord do homepage. Aktualności są osobnym **post-23120**, z adresem `?p=23120`, nie `?page_id=23120`.
2. Wszystkie linki prototypu kierują dziś do istniejącego WP. Docelowe przyjazne ścieżki wymagają zatwierdzonej mapy i przekierowań; żadnych fikcyjnych URL tutaj nie ma.
3. Wiadomości są redakcyjnym snapshotem do projektu, nie automatycznym feedem. Integracja musi uzgodnić model aktualności: obecny wpis 23120 zawiera wiele relacji. Nie da się bez migracji udawać, że każda jest już osobnym wpisem. Zachować pełny zbiór i nadać zaakceptowanym relacjom trwałe adresy przed podłączeniem dynamicznej listy. Data modyfikacji zbioru nie jest datą wydarzenia.
4. Bieżące ogłoszenia powinny być uzupełnione z aktualnego WP tuż przed produkcją. Odświeżyć status rekrutacji, nie przenosić automatycznie roku 2026/27 do przyszłego naboru.
5. Zachować dotychczasową treść homepage w archiwum redakcyjnym przed podmianą. Ocenić osobno przydatność informacji o stypendiach, rankingach i social media na podstawie aktualnych potwierdzeń szkoły.
6. Obecna zapowiedź, adapter i ankieta działają do uzgodnionego wspólnego wydania. Nie wyłączać ich przy publikacji podglądu. Konieczne wspólne testy wszystkich zaakceptowanych pozycji i osobna zgoda na produkcję.

Wymagane sprawdzenie wrappera, 320 px/desktop, klawiatury i wszystkich odsyłaczy oraz osobna akceptacja tej wersji.

## Pliki do integracji

Treść dla WordPressa znajduje się w pliku `content.html`. Plik `index.html` służy do przeglądu na GitHub Pages. Wersję do wdrożenia wyznacza osobna akceptacja w zadaniu [#28](https://github.com/dobrestronynl-hub/ZSP6/issues/28).

Powiązanie z obecną witryną to `page-13211` i slug `aktualnosci`. Przy integracji motyw ładuje style w kolejności base.css, style.css. Nagłówek, stopka i pasek recenzji podglądu nie należą do treści edytora. Pełne archiwa, dokumenty oraz stare adresy wymagają sprawdzenia na kopii szkoły przed podmianą.
