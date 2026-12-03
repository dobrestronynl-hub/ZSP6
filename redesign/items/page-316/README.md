# Psycholog szkolny

- Źródło: https://zsp6tom.pl/?page_id=316
- Publiczny REST: https://zsp6tom.pl/?rest_route=/wp/v2/pages/316
- Stan materiałów: 3 grudnia 2026; modyfikacja WP: 2026-10-21T20:20:29.
- Projekt do osobnej akceptacji. Bez publikacji w WordPressie.

## Kompozycja

Godziny i osoba prowadząca na pierwszym planie, osobny wykaz placówek oraz rozwijane materiały tematyczne. Bez formularza, zbierania danych i galerii uczniów.

## Integracja i treść

Fragment content.html zawiera jeden H1 i jeden element main. Wczytać wspólny base.css, a następnie lokalny style.css. Nie wymaga JavaScriptu. Usunięto style i dekoracje WordPressa, skrypty, osadzone media oraz zdjęcia; źródłowe dokumenty zachowano jako odnośniki.

Zachowano pełne opublikowane godziny i rozdzielenie przerw, nazwisko specjalisty, wykaz placówek z kontaktami, źródłowe pliki i treści edukacyjne. Zdjęcia uczniów usunięto. Starsze relacje i wyprawka2025/26 mają oznaczenie archiwalne. Nie dodano własnych porad medycznych. Dawne komunikaty z numerami infolinii i godzinami116123 zastąpiono odnośnikiem do oficjalnej strony RPD: nie potwierdzono ich aktualności w tym audycie. Przed finalnym wdrożeniem szkoła powinna zweryfikować zewnętrzne placówki, godziny i materiały zdrowotne. Numery zwykłych placówek zachowano jako dane opublikowane w szkolnym wykazie, nie jako wynik nowego audytu medycznego.

Kontrola odnośników 3 grudnia 2026: niedziałający adres BRPD zastąpiono https://800121212.pl/ — oficjalne menu brpd.gov.pl wskazuje tę dedykowaną stronę. Niezależny przegląd zespołu potwierdził HTTP 200 i zgodny tytuł. Nie przepisano niezweryfikowanych historycznych godzin infolinii.

## Pliki do integracji

Treść dla WordPressa znajduje się w pliku `content.html`. Plik `index.html` służy do przeglądu na GitHub Pages. Wersję do wdrożenia wyznacza osobna akceptacja w zadaniu [#13](https://github.com/dobrestronynl-hub/ZSP6/issues/13).

Powiązanie z obecną witryną to `page-316` i slug `psycholog-szkolny`. Przy integracji motyw ładuje style w kolejności base.css, style.css. Nagłówek, stopka i pasek recenzji podglądu nie należą do treści edytora. Pełne archiwa, dokumenty oraz stare adresy wymagają sprawdzenia na kopii szkoły przed podmianą.
