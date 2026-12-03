# Kontakt — osobny projekt do akceptacji

[Zadanie #14](https://github.com/dobrestronynl-hub/ZSP6/issues/14) ·
[Źródłowa strona szkoły](https://zsp6tom.pl/?page_id=318) ·
[Panel projektu](https://dobrestronynl-hub.github.io/ZSP6/projekt/)

- WordPress: `page`, ID `318`, obecny slug `kontakt`.
- Gałąź: `codex/page-318-kontakt`; baza PR: `codex/redesign`.
- Status: projekt przygotowany do osobnej oceny; **brak akceptacji użytkownika**.
- Dokładny SHA i niezmienny adres opublikowanego podglądu zapisujemy w zadaniu, PR oraz `content/inventory.json` na `main`. Nie wpisujemy SHA commitu wewnątrz samego commitu.
- WordPress, adresy produkcyjne i obecna zapowiedź pozostają bez zmian.

## Cel i układ

Ułatwić uczniom, rodzicom i kandydatom kontakt ze szkołą oraz odnalezienie jej siedziby.
Jasny układ rozwija zatwierdzony kierunek wizualny: papierowe tło, ciemna zieleń,
pomarańcz `#e76415`, czytelna typografia i motto „Atmosfera Rozwój Pasja”.

1. Nagłówek szkoły i oznaczenie, że oglądany jest projekt do akceptacji.
2. Wyraźny kontakt z sekretariatem: telefon i e-mail.
3. Adres szkoły, odnośnik do wyznaczenia trasy oraz ramka na fotografię wejścia.
4. Adres do e-Doręczeń i odsyłacze do istniejących informacji szkoły.
5. Stopka z nazwami szkół w zespole i odnośnikami informacyjnymi.

Linki prowadzą do rzeczywistych, obecnych adresów. Projekt nie udaje działającego
formularza wysyłającego wiadomości. Wybranie telefonu lub e-maila otwiera właściwą
aplikację użytkownika; nie wykonywano połączeń ani nie wysyłano wiadomości podczas testów.

## Dane i materiały

[SOURCES.md](SOURCES.md) dokumentuje publiczne źródła sprawdzone 3 grudnia 2026.
Użytkownik potwierdził pozostawienie wyłącznie telefonu sekretariatu **44 723 77 19**.
Nie dodajemy niepotwierdzonych godzin, numerów ani informacji o parkingu.

Fotografia do dostarczenia: wejście do szkoły z widoczną elewacją i oznaczeniem,
minimum **2400 × 1600 px**, kadr poziomy. Ramka pozostaje pusta do wyboru materiału.

## Adres docelowy

Propozycja: `https://zsp6tom.pl/kontakt/`, przy zachowaniu WordPress ID 318.
Stary `?page_id=318` ma po migracji prowadzić do właściwej treści przez sprawdzone
przekierowanie. Jest to **plan do późniejszego wdrożenia**, nie zmiana konfiguracji.
Szczegóły: [plan czytelnych adresów](../../../docs/URL-PLAN.md).

## Podgląd i testy

Uruchom serwer z katalogu repozytorium i otwórz `/redesign/items/page-318/index.html`.
Zasoby wizualne znajdują się wewnątrz tego katalogu, dlatego eksport do
`projekt/podglady/page-318/<SHA>/` nie wymaga zmiany kodu strony.

Wyniki kontroli tej wersji opisuje [QA.md](QA.md). Statyczny projekt nie potwierdza jeszcze
działania finalnego motywu, cache, edycji treści ani przepisywania adresów na serwerze WP.
Po akceptacji projekt dołączymy do składanej witryny; publikacja całej strony nastąpi
po testach integracji i osobnej zgodzie na wspólne wydanie.
