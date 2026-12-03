# Biblioteka — kontrola podglądu

Data kontroli: 3 grudnia 2026 r. Pełny SHA i niezmienny adres ocenianej wersji
są zapisane w PR, zadaniu #19 i rejestrze na `main`.

## Treść i źródła

- Przeczytano publiczną stronę i REST 2775, instrukcję PDF (11 stron) oraz grafiki
  informacyjne. Wyniki i ograniczenia: [SOURCES.md](SOURCES.md).
- Godziny obowiązujące według źródła od 1 września 2026 zachowują dwa oddzielne
  przedziały w poniedziałek i piątek. Nie określono wyjątków i zamknięć sezonowych.
- Katalog MOL NET+ odpowiada HTTP 200; dodatkowo w przeglądarce potwierdzono
  rzeczywistą wyszukiwarkę, zestawienia i przycisk logowania.
- PDF instrukcji i formularz propozycji książek odpowiadają HTTP 200. Formularz
  wymaga e-maila; instrukcja jest starszym dokumentem, a nie potwierdzeniem
  aktualnego interfejsu systemu.
- Nie testowano kont czytelników, rezerwacji i wysyłania ankiety. Nie wprowadzano
  danych ani nie składano żadnych zgłoszeń.
- Nieaktualnego kalendarza listopadowego nie przedstawiamy jako bieżących wydarzeń.
  Historyczne relacje zachowują daty i oznaczenie archiwum. Dawny adres e-mail
  z ogłoszenia 2022 nie został uznany za potwierdzony kontakt bieżący.

## Układ i obsługa

- Sprawdzono w przeglądarce widok komputera 1280 px oraz emulowane szerokości
  320, 390 i 768 px. Brak przewijania poziomego; tabela zachowuje wszystkie godziny.
  To emulacja rozmiarów, nie test fizycznych telefonów.
- Obejrzano hero, tabelę, katalog, instrukcję, propozycje, ramkę fotografii i archiwum.
  Poprawiono sklejanie słów nagłówka na telefonie i zachowano 16 px w tabeli na tablecie.
- Skip link przenosi fokus do treści po Tab/Enter. Menu otwiera się Enterem,
  zamyka Spacją i ma widoczny fokus. Kotwice godzin, katalogu, propozycji i archiwum działają.
- Jedno H1, hierarchia H2/H3, unikalne ID, prawidłowe kotwice i etykiety; tabela ma
  podpis oraz nagłówki wierszy i kolumn. Obraz logo ma opis, ramka jest tekstowa.
- Paleta jak w pozostałych projektach: duży pomarańczowy nagłówek na papierze
  3,09:1; ciemny tekst na pomarańczowym przycisku 4,68:1; pomocniczy tekst na
  papierze 6,25:1, na zieleni 9,44:1, w jasnej ramce 6,22:1.
  Są to kontrole kluczowych kontrastów, nie pełny audyt WCAG.
- Zewnętrzny katalog, PDF i formularz mają czytelne opisy nowych kart. Nie osadzono
  lokalnego logowania ani formularza. Brak JavaScriptu, analityki i zbierania danych.
- Logo i CSS wczytane; konsola podglądu bez błędów. Nawigacja do Aktualności,
  Dla uczniów, Kontaktu, Deklaracji i Informacji administratora: HTTP 200 i zgodne
  tytuły. NPRC sprawdzono oddzielnie: HTTP 200 i właściwy tytuł.

## Kontrole techniczne

- `python scripts/check-project.py` — PASS: 43 tożsamości i rejestr, wygenerowane
  pliki, walidacja URL oraz powiązanie akceptacji z dokładnym SHA.
- `python scripts/build-review.py` — PASS: statyczny artefakt zawiera Bibliotekę.
- `git diff --check` — PASS. Zmiany źródłowe obejmują tylko `page-2775`.
- Podgląd publiczny z `noindex,nofollow`; bez prywatnych danych i zdjęć uczniów.

## Granice tego etapu

To statyczny projekt do oceny. Nie zmieniono WordPressa, jego ID, sluga ani wtyczek.
Integracja z motywem, edycja treści, cache i wspólna nawigacja wymagają późniejszego
sprawdzenia. Przy integracji trzeba też przenieść pełne archiwum i zastąpić
odnośnik do starej Biblioteki właściwą kotwicą lub adresem (szczegóły w README).
Podgląd nie stanowi testu działania zewnętrznych usług po zalogowaniu.
Publikacja na GitHub Pages i zielone CI nie są akceptacją użytkownika.
