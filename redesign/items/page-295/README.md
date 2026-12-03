# Pracownicy szkoły

- Źródło: https://zsp6tom.pl/?page_id=295
- Publiczny REST: https://zsp6tom.pl/?rest_route=/wp/v2/pages/295
- Stan materiałów: 3 grudnia 2026; modyfikacja WP: 2026-10-15T16:02:03.
- Projekt do osobnej akceptacji. Bez publikacji w WordPressie.

## Kompozycja

Katalog podzielony na radę pedagogiczną, administrację i obsługę; nazwiska wraz z przedmiotami w responsywnej siatce.

## Integracja i treść

Fragment content.html zawiera jeden H1 i jeden element main. Wczytać wspólny base.css, a następnie lokalny style.css. Nie wymaga JavaScriptu. Usunięto style i dekoracje WordPressa, skrypty, osadzone media oraz zdjęcia; źródłowe dokumenty zachowano jako odnośniki.

Pełen publiczny wykaz pracowników i zakresy zajęć zachowane. Nie dodano informacji osobowych spoza źródła ani godzin dostępności. Nazwiska dotyczą pracowników, nie uczniów.

## Pliki do integracji

Treść dla WordPressa znajduje się w pliku `content.html`. Plik `index.html` służy do przeglądu na GitHub Pages. Wersję do wdrożenia wyznacza osobna akceptacja w zadaniu [#8](https://github.com/dobrestronynl-hub/ZSP6/issues/8).

Powiązanie z obecną witryną to `page-295` i slug `rada-pedagogiczna`. Przy integracji motyw ładuje style w kolejności base.css, style.css. Nagłówek, stopka i pasek recenzji podglądu nie należą do treści edytora. Pełne archiwa, dokumenty oraz stare adresy wymagają sprawdzenia na kopii szkoły przed podmianą.
