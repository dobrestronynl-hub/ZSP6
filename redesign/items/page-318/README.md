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
2. Telefon i e-mail zasłonięte przyciskami otwierającymi demonstrację pomocy przed kontaktem.
3. Adres szkoły, odnośnik do wyznaczenia trasy oraz ramka na fotografię wejścia.
4. Adres do e-Doręczeń i odsyłacze do istniejących informacji szkoły.
5. Stopka z nazwami szkół w zespole i odnośnikami informacyjnymi.

Linki prowadzą do rzeczywistych, obecnych adresów. Projekt nie udaje działającego
formularza wysyłającego wiadomości. Otwarcie pomocy ani ujawnienie kontaktu nie uruchamia
telefonu lub poczty. Dopiero osobne wybranie ujawnionego odnośnika otwiera właściwą
aplikację użytkownika; nie wykonujemy połączeń ani nie wysyłamy wiadomości podczas testów.

## Demonstracja pomocy przed kontaktem

Na prośbę użytkownika z 3 grudnia 2026 telefon i e-mail otwierają okno z lupką,
wyszukiwaniem i przykładowymi tematami. Można wybrać pytanie i zobaczyć demonstracyjną
odpowiedź. W każdej chwili dostępne jest ujawnienie kontaktu, bez konieczności szukania
lub wyboru pytania. Nie jest to blokada kontaktu ani ochrona danych przed pobraniem.

Treści są oznaczone jako demonstracyjne. Lista właściwych pytań i zatwierdzone odpowiedzi
zostaną dostarczone później. Nie wymyślamy terminów, opłat, godzin ani procedur szkoły.
Wyszukiwanie działa lokalnie w przeglądarce; nie wysyła zapytań i niczego nie zapisuje.

Docelowo każde pytanie otrzyma słowa kluczowe, krótką zatwierdzoną odpowiedź oraz
powiązanie z istniejącym WP ID przygotowanej podstrony zawierającej obszerniejsze
wyjaśnienie. Podpięcie tych treści nastąpi po ich osobnej akceptacji. Demonstracja nie
wymaga instalowania wtyczki i nie przeszukuje jeszcze automatycznie całej witryny.

Dane demonstracyjne są oddzielone od interfejsu w `assets/contact-help.js`.
Wpis ma `id`, `title`, `keywords`, `answer` oraz opcjonalne `link` z polami
`label`, `url`, `wp_id`. `contact.js` odpowiada za wyszukiwanie i okno pomocy.
Obecne linki prowadzą do istniejących stron szkoły i są tak opisane. Przed produkcją
zastąpimy próbki zatwierdzonymi odpowiedziami oraz adresami przygotowanych podstron;
wdrożenie wymaga też usunięcia oznaczeń demo i dostosowania trybu danych.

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
