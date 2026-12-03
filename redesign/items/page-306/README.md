# Samorząd uczniowski

- Źródło: https://zsp6tom.pl/?page_id=306
- Publiczny REST: https://zsp6tom.pl/?rest_route=/wp/v2/pages/306
- Stan materiałów: 3 grudnia 2026; modyfikacja WP: 2026-09-04T15:48:09.
- Projekt do osobnej akceptacji. Bez publikacji w WordPressie.

## Kompozycja

Trzy karty struktury samorządu, pełny zakres działań oraz dwukolumnowe archiwum wydarzeń.

## Integracja i treść

Fragment content.html zawiera jeden H1 i jeden element main. Wczytać wspólny base.css, a następnie lokalny style.css. Nie wymaga JavaScriptu. Usunięto style i dekoracje WordPressa, skrypty, osadzone media oraz zdjęcia; źródłowe dokumenty zachowano jako odnośniki.

Usunięto nazwiska uczniów, kandydatów i członków komisji wyborczych oraz podpisy autorów zdjęć. W części bieżącej pozostały nazwy trzech organów/sekcji. Relacje zredagowano jako archiwalny przegląd wszystkich wydarzeń, bez nowych zaproszeń i z zachowaniem ujawnionych dat oraz zbiorczych wyników. Uczniowskiej listy osobowej nie publikować bez oddzielnej decyzji szkoły.

## Pliki do integracji

Treść dla WordPressa znajduje się w pliku `content.html`. Plik `index.html` służy do przeglądu na GitHub Pages. Wersję do wdrożenia wyznacza osobna akceptacja w zadaniu [#11](https://github.com/dobrestronynl-hub/ZSP6/issues/11).

Powiązanie z obecną witryną to `page-306` i slug `samorzad-uczniowski`. Przy integracji motyw ładuje style w kolejności base.css, style.css. Nagłówek, stopka i pasek recenzji podglądu nie należą do treści edytora. Pełne archiwa, dokumenty oraz stare adresy wymagają sprawdzenia na kopii szkoły przed podmianą.
