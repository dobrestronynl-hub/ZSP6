# Rekrutacja — osobny projekt do akceptacji

[Zadanie #18](https://github.com/dobrestronynl-hub/ZSP6/issues/18) ·
[Źródło szkoły](https://zsp6tom.pl/?page_id=2537) ·
[Panel projektów](https://dobrestronynl-hub.github.io/ZSP6/projekt/)

- WordPress: `page`, ID `2537`, slug `rekrutacja`.
- Gałąź: `codex/page-2537-rekrutacja`, baza PR: `codex/redesign`.
- Status: osobny projekt do oceny; brak akceptacji użytkownika.
- Dokładny SHA i niezmienny adres podglądu zapisujemy w zadaniu, PR i rejestrze na `main`.
- Projekt Kontakt pozostaje odrębną demonstracją. Nie jest częścią tego PR.

## Cel projektu

Ułatwić kandydatom i rodzicom wybór między Liceum Sztuk Plastycznych a Technikum nr 5,
poznanie kierunków oraz odnalezienie właściwych informacji o rekrutacji. Jasny układ
rozwija dotychczasowy kierunek: #f7f5ef, ciemna zieleń #202821 i pomarańcz #e76415.
Motto „Atmosfera Rozwój Pasja” pozostaje bez kropek.

Źródło publiczne opisuje sezon 2026/2027. Projekt nie oznacza trwającego naboru
ani nie przenosi starych dat na 2027/2028. Fakty, dokumenty i ograniczenia źródeł
zapisano w [SOURCES.md](SOURCES.md). Przy finalnej redakcji trzeba dostarczyć
zatwierdzone materiały następnego naboru i wymienić oznaczenie sezonu świadomie.

## Zakres

- Wyraźny podział dwóch szkół i powiązanych kierunków.
- Dostępna tekstowo treść zamiast polegania wyłącznie na plakatach.
- Informacje o dokumentach i terminach wyłącznie w zakresie potwierdzonym źródłami.
- Odnośniki do istniejących stron i systemu wskazanego przez szkołę.
- Puste ramki na zdjęcia z opisem kadru i wymaganą rozdzielczością.
- Responsywny układ, nawigacja klawiaturą i jasne oznaczenie projektu do akceptacji.

Nie składamy wniosków, nie zakładamy kont kandydata i nie zbieramy danych uczniów.
Materiały fotograficzne oraz docelowa treść nowego naboru wymagają dostarczenia.

## Podgląd i testy

Uruchom serwer z katalogu repozytorium i otwórz `/redesign/items/page-2537/index.html`.
Zasoby projektu znajdują się wewnątrz tego katalogu. Eksport na GitHub Pages trafia do
`projekt/podglady/page-2537/<SHA>/`; poprzednich eksportów nie nadpisujemy.

[QA.md](QA.md) opisuje wykonane kontrole oraz ograniczenia. Projekt jest statyczny:
nie potwierdza jeszcze edycji treści, finalnego motywu, cache ani działania naboru
w zewnętrznym systemie. Nie testujemy logowania ani składania wniosków.

Docelowy adres `/rekrutacja/` jest propozycją na etap integracji. Istniejące ID,
slug i adresy produkcyjne pozostają zachowane. Dopiero po osobnej akceptacji projektu
można dołączyć go do składanej witryny; wspólne wdrożenie wymaga testów i finalnej zgody.
