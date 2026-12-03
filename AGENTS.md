# Praca nad ZSP6

- Język projektu i komunikacji: polski. Wdrożenie robocze nie zmienia produkcji WordPressa.
- Rejestr 30 stron i 13 wpisów: `content/inventory.json`. Każdy rekord ma własny WP ID,
  zadanie, katalog `redesign/items/<key>/` i osobny PR do `codex/redesign`.
- Przed rozpoczęciem treści przeczytaj `docs/WORKFLOW.md`, jej zadanie i brief.
- Wpisy WP obejmują zbiorcze działy; nie zakładaj, że są pojedynczymi wiadomościami.
  Starsze i nowsze strony kierunków pozostają osobne do świadomej decyzji użytkownika.
- Akceptacja dotyczy dokładnego SHA i podglądu. Nie oznaczaj treści jako zatwierdzonej
  bez rzeczywistej decyzji użytkownika. Zmiana projektu wymaga nowej akceptacji.
- Obecne `oficjalna.html`, `kreatywna.html`, `index.html`, `assets/site.*` i `dodatki/`
  zachowaj jako istniejące materiały. Źródła dodatków są w repo `Dodatki-ZSP6`.
  Demonstracje nie oznaczają zamówienia ich wdrożenia do WordPressa.
- Kierunek: zatwierdzony jasny układ, ciemna zieleń i pomarańcz `#e76415`.
  Motto: „Atmosfera Rozwój Pasja”, bez kropek. Zdjęcia zastępuj opisanymi ramkami
  z tematem i wymaganą rozdzielczością do czasu dostarczenia materiałów.
- Nigdy nie commituj backupów, bazy, wp-config, danych dostępowych, danych uczniów,
  wewnętrznych dokumentów ani niezatwierdzonych fotografii. Repo i Pages są publiczne.
- Po zmianie rejestru uruchom `python scripts/build-project.py`, następnie
  `python scripts/check-project.py`. `python scripts/build-review.py` tworzy artefakt,
  nie wdraża strony. CI nie jest dowodem akceptacji ani testem WordPressa.
- Integrację, migrację i usuwanie wtyczek testuj na osobnej kopii WordPressa.
  Nie nadpisuj aktualnej produkcyjnej bazy starszą kopią. Zachowuj adresy i WP ID.
- Całe wydanie wymaga wspólnych testów i końcowej zgody użytkownika przed produkcją.

## Stała preferencja redakcyjna

- W nowych i aktualnie redagowanych tekstach interfejsu nie stosuj myślników ani łączników jako ozdobników lub skrótów myślowych. Pisz pełne, naturalne zdania. Wtrącenia rozdzielaj przecinkami, a etykiety rozwijaj do zrozumiałych nazw.
- Zakresy w tekstach autorskich zapisuj słownie, na przykład „od 23 do 31 grudnia 2026 roku”. Nie usuwaj znaku z zakresu mechanicznie, ponieważ mogłoby to zmienić znaczenie daty.
- Oficjalnych tytułów i danych w rejestrach nie nadpisuj dla potrzeb wyglądu. Przyjazne etykiety twórz w formatterze prezentacji. Zachowuj możliwość wyszukiwania surowych skrótów.
- Nie zmieniaj adresów URL, adresów poczty, kodów pocztowych, ID WordPressa, slugów, nazw plików i gałęzi, SHA ani innych identyfikatorów. Pokazuj je jako kod lub pod czytelną etykietą z nienaruszonym adresem.
- W cytatach i dokumentach urzędowych zachowuj oryginalną pisownię. W opisie własnymi słowami można przebudować zdanie, ale nie wolno zmieniać sensu danych ani treści wymagań.
- Preferencja dotyczy bieżącej pracy redakcyjnej. Nie jest poleceniem masowej publikacji, zmiany statusów akceptacji ani nadpisania historycznych podglądów. Zmiany aktualnych widoków przechodzą zwykłe testy i otrzymują nowe wersje zgodnie z zasadami projektu.
