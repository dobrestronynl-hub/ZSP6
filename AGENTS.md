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
