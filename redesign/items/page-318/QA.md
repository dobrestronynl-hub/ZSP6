# Kontakt — wynik kontroli projektu

Sprawdzono 3 grudnia 2026 r. Wersję identyfikuje commit zawierający ten plik;
pełny SHA, niezmienny podgląd i wynik CI zapisujemy w PR oraz zadaniu #14.
To kontrola statycznego projektu, bez modyfikowania WordPressa.

## Demonstracja pomocy przed kontaktem — aktualna wersja

- Telefon i e-mail są na stronie zastąpione maską i opisanymi przyciskami. Oba otwierają
  ten sam natywny dialog z lupą, wyszukiwaniem i sześcioma przykładowymi pytaniami.
- W przeglądarce przeszły scenariusze: otwarcie z obu kontaktów, fokus wyszukiwarki,
  wybór odpowiedzi z linkiem, brak wyniku, „Wyczyść” i „Pokaż wszystkie pytania”,
  zamknięcie przyciskiem/Escape oraz powrót fokusu do właściwego przycisku kontaktu.
- Zapytania `ZAŚWIADCZENIE` ze spacjami, `zaswiadczenie`, `szkola`, `nabor` oraz
  `rekrutacja` znajdują właściwe przykłady. Usunięto wykryty brak słowa kluczowego
  `rekrutacja`. Tekst przypominający HTML jest traktowany jak zwykłe zapytanie.
- „Pokaż numer” i „Pokaż e-mail” działają także bez wybrania pytania i przy braku
  wyników. Ujawnienie daje właściwy href tel/mailto i nie uruchamia aplikacji.
  Ponowne otwarcie resetuje wyszukiwanie, odpowiedź i ujawnione dane.
- Sprawdzono 320 × 780, 390 × 844, 390 × 500, 734 × 900 oraz 1280 × 900 px.
  Brak przewijania poziomego; treść dialogu przewija się osobno, kontakt jest dostępny
  w stopce. Usunięto kolizję przycisku zamykania z tytułem przy małej wysokości.
  Są to rozmiary okna, nie test fizycznej klawiatury ekranowej.
- Statycznie sprawdzono jedno H1, unikalne ID, ARIA, kotwice i zasoby. Bez JS zwykłe
  linki kontaktowe pozostają widoczne. Niezależny przegląd i testy w modelu DOM
  sprawdziły też brak danych, brak obsługi dialogu i błąd jego otwarcia.
- Kontrola kodu potwierdza tekstowe renderowanie, filtrowanie URL odpowiedzi do HTTPS
  szkoły oraz brak wysyłania/zapisywania zapytań. W przeglądarce brak błędów konsoli.
- Przeszły `node --check` dla obu plików JS, kontrola projektu i budowa artefaktu.
  Dane pytań są odrębne w `assets/contact-help.js`; oznaczenia demo są widoczne.

Nie testowano połączeń telefonicznych, wysyłki e-mail, pełnej zgodności z czytnikami
ekranu ani integracji z WordPressem. Właściwe pytania i odpowiedzi czekają na dostarczenie.

## Zachowane wyniki bazowej strony

Poniższe wyniki dotyczą przygotowania bazowego Kontaktu tego samego dnia, przed
dodaniem demonstracji. Niezmienione dane i sekcje zachowano; nowe zachowanie kontaktu
zweryfikowano powyżej. To nie jest deklaracja ponowienia całego audytu w tej wersji.

| Obszar | Wynik |
| --- | --- |
| Treść | Porównana z publiczną stroną WP ID 318 i REST; źródła w `SOURCES.md`. Zgodnie z decyzją użytkownika pozostawiono tylko telefon sekretariatu 44 723 77 19. |
| Responsywność | W przeglądarce sprawdzono 320 × 780, 390 × 844, 734 × 900 i 1280 × 900 px. Brak przewijania poziomego po poprawieniu szerokości ramki zdjęcia. Są to symulowane rozmiary okna, nie test fizycznego telefonu. |
| Menu i kotwice | Mobilne menu rozwija się i zamyka. Odnośnik „Adres i dojazd” prowadzi do sekcji adresowej. |
| Klawiatura | Shift+Tab odsłania link „Przejdź do treści”; Enter przenosi fokus do main. Tab po przycisku kopiowania przechodzi do następnego odnośnika z widoczną obwódką fokusu. |
| e-Doręczenia | Po wybraniu „Kopiuj adres” przeglądarka pokazuje komunikat powodzenia. Pole pozostaje tylko do odczytu i umożliwia ręczne zaznaczenie. Nie przeprowadzano testu wklejania w zewnętrznej aplikacji ani wymuszonej odmowy uprawnień schowka. |
| Telefon i e-mail | Zweryfikowane href `tel:+48447237719` i `mailto:zsp6tomaszow@wp.pl`; bez wykonywania połączenia i wysyłania wiadomości. |
| Dojazd | Google Maps rozpoznały cel „Strefowa 3, 97-200 Tomaszów Mazowiecki”. Bez podawania własnego adresu początkowego i bez udzielania nowych uprawnień lokalizacji. |
| Odnośniki szkoły | HTTP 200 dla strony głównej, Aktualności, Dyrekcji, Rekrutacji, Deklaracji dostępności i Informacji administratora. Kotwice `kierunki` oraz `na-co-dzien` istnieją na aktualnej stronie głównej. |
| Struktura | Jedno H1, unikalne ID, prawidłowe kotwice, opis logo, etykieta pola ADE i komunikat aria-live. Podgląd ma noindex. |
| Kolory | Pomarańcz #e76415 zgodny z referencją. Kontrast pomarańczowego dużego nagłówka na #f7f5ef: 3,09:1; ciemnego tekstu przycisku na pomarańczu: 4,68:1; tekstu #565d52 na tle: 6,25:1. Nie jest to pełny audyt WCAG. |
| Brakujące zdjęcie | Ramka opisuje wejście od Strefowej i rozmiar 2400 × 1600 px, kadr poziomy. Nie użyto zastępczych zdjęć uczniów. |
| Kod | Kontrola zasobów i HTML, `node --check assets/contact.js`, `git diff --check`, `python scripts/check-project.py` i `python scripts/build-review.py` zakończone powodzeniem. Brak błędów i ostrzeżeń konsoli w lokalnym podglądzie. |

Publikowany eksport zawiera wyłącznie HTML, CSS, JS i publiczne logo tej pozycji.
Po publikacji należy sprawdzić jego URL oraz zasoby i zapisać wynik w PR/zadaniu.
Nie wdrażamy nowego adresu `/kontakt/`, motywu ani zmian wtyczek. Testy finalnego
WordPressa, edycji treści, cache i przekierowań pozostają częścią późniejszej integracji.
