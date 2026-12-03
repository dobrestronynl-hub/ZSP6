# page-256 — Galeria LSP / Plastyk

Osobny projekt galerii i reportaży, [zgłoszenie #3](https://github.com/dobrestronynl-hub/ZSP6/issues/3). Nie zastępuje oferty LSP page-3467. `content.html` do `<main class="z6">`, `style.css` po `base.css`, bez JS.

Źródło: [obecna galeria](https://zsp6tom.pl/?page_id=256), `dist/series/sources/page-256.json`; odczyt 3 grudnia 2026, modyfikacja WP 15 listopada 2026. Źródło zawiera około 72 tys. znaków tekstu i 135 nagłówków. Projekt jest świadomym wyborem reprezentatywnych materiałów, nie pełną migracją archiwum.

Wybrane tematy: dyplomy 2026 (obrona projektowania przestrzeni 13 kwietnia 2026), sylwetka przedmiotu, animacja „Panna i niedźwiedź”, Wizje 2026. Przy animacji nie twierdzimy, że film został ukończony. Nie przypisujemy daty całej stronie ani poszczególnym niedatowanym materiałom według daty modyfikacji WP. Archiwum sięga m.in. wystawy 2015.

Nie skopiowano nazwisk uczniów i laureatów, list klas, niezatwierdzonych fotografii ani reprodukcji prac. Dwie opisane ramki wymagają fotografii 2400 × 1600 px, zatwierdzonego wyboru dzieł, zgód i informacji o autorstwie.

## Zachowanie archiwum przy integracji

1. Zachować ID 256 i slug `plastyk`. Oferta page-3467 pozostaje osobna.
2. Przed podmianą skopiować komplet dotychczasowych relacji do zatwierdzonego, trwałego archiwum WP, zachowując kolejność, tytuły, daty podane w treści i powiązania mediów. Rekordy nie mają wspólnych wiarygodnych dat — nie generować ich z folderów zdjęć ani daty modyfikacji strony.
3. Rozdzielanie na osobne wpisy wymaga mapy stary blok → nowy adres; zachować oryginał do porównania. Dane uczniów i media publikować wyłącznie w zaakceptowanym zakresie.
4. Link „Otwórz pełną dotychczasową galerię” dziś otwiera żywą starą stronę. **Przed zastąpieniem WP** zmienić go na działający zatwierdzony adres archiwum. Bez tego powstałaby pętla do nowej strony i utrata dostępu do starych treści.
5. Osobny test 320 px/desktop/klawiatury, kontrola archiwum i akceptacja konkretnego SHA przed integracją. Brak zmian WP w tym projekcie.

## Pliki do integracji

Treść dla WordPressa znajduje się w pliku `content.html`. Plik `index.html` służy do przeglądu na GitHub Pages. Wersję do wdrożenia wyznacza osobna akceptacja w zadaniu [#3](https://github.com/dobrestronynl-hub/ZSP6/issues/3).

Powiązanie z obecną witryną to `page-256` i slug `plastyk`. Przy integracji motyw ładuje style w kolejności base.css, style.css. Nagłówek, stopka i pasek recenzji podglądu nie należą do treści edytora. Pełne archiwa, dokumenty oraz stare adresy wymagają sprawdzenia na kopii szkoły przed podmianą.
