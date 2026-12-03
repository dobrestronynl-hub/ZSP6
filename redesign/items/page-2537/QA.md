# Rekrutacja — kontrola podglądu

Sprawdzone 3 grudnia 2026 r. dla plików objętych tym commitem. Pełny SHA i niezmienny
publiczny URL są zapisane w PR, zadaniu #18 i rejestrze na `main`.

## Treść i źródła

- Publiczna Rekrutacja, cztery strony kierunków i pięć plakatów zostały sprawdzone;
  szczegóły i granice ustaleń zawiera [SOURCES.md](SOURCES.md).
- Oznaczenie 2026/2027 pozostaje zgodne ze źródłem. Zakończenie naboru potwierdzone
  również bezpośrednio w przeglądarce VULCAN; link prowadzi do `/kandydat/`.
- Pięć lat nauki, specjalizacje LSP, egzamin praktyczny i ustny oraz wyróżniki
  kierunków technikum mają oparcie w źródłach. Nie nadano im nowych dat.
- Linki Aktualności, Kontakt, Deklaracja dostępności i Informacja administratora:
  HTTP 200 oraz zgodne tytuły. Kotwica `#kierunki` na stronie głównej istnieje.
- Telefon sekretariatu i e-mail zgodne ze źródłem; sprawdzono `tel:` i `mailto:`,
  bez inicjowania połączenia ani wysyłania wiadomości.
- Brak wymyślonych dokumentów, terminów, progów punktowych i formularzy zgłoszeń.
  Zdjęcie zastępuje opisana ramka 2400 × 1600 px, 3:2, do wykonania przez uczniów.

## Układ i obsługa

- Przegląd w przeglądarce: komputer 1280 px oraz emulowane szerokości 320, 390
  i 768 px. Brak przewijania poziomego; logo i lokalny CSS wczytane.
- Obejrzano układ główny, podział szkół, dokumenty, rozwinięte menu telefonu
  i końcową sekcję kontaktu. Nie jest to test na fizycznych urządzeniach.
- Skip link działa klawiszami Tab/Enter i przenosi fokus do treści głównej.
  Widoczny fokus sprawdzony także na rozwijanych informacjach i menu.
- Menu oraz sekcje `details` działają klawiszami Enter i Spacja.
  Linki do oferty, dokumentów i kontaktu przewijają do właściwych sekcji.
- Jedno H1, logiczna hierarchia H2/H3, unikalne ID, prawidłowe kotwice i etykiety.
  Logo ma opis; ozdobne znaczniki są pomijane przez czytniki ekranu.
- Obliczone kontrasty: pomarańcz #e76415 na papierze 3,09:1 (duży nagłówek);
  ciemny tekst na pomarańczowym przycisku 4,68:1; tekst pomocniczy na papierze
  6,25:1; jasny tekst pomocniczy na zieleni 9,44:1. Pozostałe sprawdzone pary
  tekstów w ramkach przekraczają 5,7:1. To kontrola projektu, nie pełny audyt WCAG.
- Motto i końcowy nagłówek bez kropek. Akcent #e76415 zachowany.
- Brak JavaScriptu, formularzy, cookies i analityki w tym projekcie. Natywne
  interakcje HTML działają bez skryptów. Konsola przeglądarki bez błędów.

## Kontrole techniczne i zakres

- `python scripts/check-project.py` — PASS: 43 tożsamości, rejestr, wygenerowane
  pliki, powiązanie wersji podglądu i akceptacji oraz walidacja URL.
- `python scripts/build-review.py` — PASS: zbudowany statyczny artefakt z Rekrutacją.
- `git diff --check` — PASS.
- Podgląd ma `noindex,nofollow`; jest publiczny i nie zawiera danych prywatnych.
- Zmiany źródłowe obejmują wyłącznie `redesign/items/page-2537/`.
  Kontakt oraz jego demonstracyjna pomoc nie zostały zmienione.

## Ograniczenia i dalszy etap

Nowa oferta, harmonogram, dokumenty i procedura kolejnego naboru wymagają materiałów
szkoły. Nie testowano konta kandydata ani składania wniosków w systemie zewnętrznym.
Nie zmieniono WordPressa, wtyczek, ID, slugów ani ustawień adresów. Edycja treści,
PHP, nawigacja całej witryny i cache będą sprawdzane na etapie integracji.

Publikacja na GitHub Pages służy wyłącznie ocenie. Zielone sprawdzenia nie stanowią
akceptacji użytkownika i nie upoważniają do scalenia ani wdrożenia do WordPressa.
