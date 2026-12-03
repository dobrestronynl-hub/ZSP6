# Czytelne adresy ZSP6 — propozycja do uzgodnienia

**Status: plan, bez zmian w WordPressie.** Przygotowanie podglądu Kontakt nie zmienia ustawień odnośników, slugów ani przekierowań. Obecna zapowiedź i dotychczasowe adresy pozostają dostępne. Plan adresów wymaga osobnej akceptacji i testów przed wspólnym wydaniem witryny.

## Co chcemy poprawić

`https://zsp6tom.pl/?page_id=318` jest poprawnym adresem obsługiwanym przez przeglądarki. `/kontakt/` łatwiej jednak przeczytać, zapamiętać, podyktować i umieścić na plakacie. Google również zaleca proste, opisowe ścieżki. Czytelny adres nie jest sam w sobie obietnicą wyższej pozycji w wyszukiwarce. [Google: struktura URL](https://developers.google.com/search/docs/crawling-indexing/url-structure).

Proponujemy polskie nazwy zapisane małymi literami, bez znaków diakrytycznych, ze słowami oddzielonymi łącznikiem i konsekwentnym końcowym `/`. Stałe działy nie potrzebują w adresie roku ani numeru ID. To konwencja projektu; WordPress ID zachowujemy jako trwały identyfikator treści.

## Wstępna mapa wybranych pozycji

Źródłem ID, obecnych adresów i slugów jest [`content/inventory.json`](../content/inventory.json). Poniższe ścieżki są **propozycjami, nie potwierdzonymi działającymi trasami**.

| Pozycja | Obecny adres | Proponowana ścieżka | Co trzeba uzgodnić lub sprawdzić |
| --- | --- | --- | --- |
| Kontakt — `page 318` | [źródło: `?page_id=318`](https://zsp6tom.pl/?page_id=318) | `/kontakt/` | Obecny slug to `kontakt`; pierwszy kandydat do testu na kopii WP. |
| Rekrutacja — `page 2537` | [źródło: `?page_id=2537`](https://zsp6tom.pl/?page_id=2537) | `/rekrutacja/` | Obecny slug to `rekrutacja`. |
| Fotografia — `page 23259` | [źródło: `?page_id=23259`](https://zsp6tom.pl/?page_id=23259) | `/kierunki/fotografia-i-multimedia/` | Obecny slug `fototechnik`, bez rodzica. Nowa nazwa i hierarchia wymagają decyzji. |
| Dla uczniów — `page 3042` | [źródło: `?page_id=3042`](https://zsp6tom.pl/?page_id=3042) | `/dla-uczniow/` | Obecny slug `wyspianski` nie odpowiada nazwie działu; planowana zmiana wymaga mapy starych wariantów. |
| Dla rodziców — `page 2906` | [źródło: `?page_id=2906`](https://zsp6tom.pl/?page_id=2906) | `/dla-rodzicow/` | Obecny slug to `dla-rodzicow`. |
| Aktualności — `post 23120` | [źródło: `?p=23120`](https://zsp6tom.pl/?p=23120) | `/aktualnosci/` | To obecnie zbiorczy dział zapisany jako wpis, a nie pojedyncza wiadomość. Ustalić docelowy model bez utraty treści i ID. |

Nie mapujemy automatycznie pozostałych pozycji. Audyt wszystkich 30 stron i 13 wpisów musi rozróżnić działy zbiorcze, archiwa, pojedyncze materiały oraz starsze i nowsze wersje kierunków. Nie ustawiamy teraz globalnego schematu `/aktualnosci/%postname%/`, który mógłby objąć również wpisy będące innymi działami.

Prefiks `/kierunki/` wymaga ustalenia hierarchii stron lub osobnego routingu; sam link w projekcie nie tworzy takiego adresu. WordPress może budować ścieżkę podstrony z nazw jej stron nadrzędnych. Zachowujemy ID istniejącej fotografii, zamiast tworzyć jej duplikat. [WordPress: get_page_uri](https://developer.wordpress.org/reference/functions/get_page_uri/).

## Warunki techniczne

WordPress obsługuje adresy proste, czytelne i wariant z `index.php`. Poprawne działanie czytelnych tras zależy od konfiguracji serwera. Na kopii WP sprawdzimy jego typ, obsługę przepisywania adresów, reguły routingu i współpracę z cache oraz wtyczkami. Bez dostępu do hostingu nie zakładamy, że zapis ustawień w panelu naprawi reguły Apache, LiteSpeed lub Nginx. [WordPress: konfiguracja odnośników](https://wordpress.org/documentation/article/customize-permalinks/).

Jeżeli pełne czytelne adresy nie działają, można przetestować wariant, np. `/index.php/kontakt/`. To możliwość do weryfikacji, nie gwarantowane obejście konfiguracji serwera. Gdy nie potrafimy potwierdzić routingu i sposobu cofnięcia zmiany, pozostawiamy obecne adresy do czasu wsparcia hostingu.

WordPress ma mechanizm `redirect_canonical`, który przy włączonych odnośnikach może rozpoznać `?page_id=…` lub `?p=…`, ustalić właściwy permalink i wysłać 301. Filtry, ustawienia oraz obsługa żądania mogą zmienić wynik. **Nie obiecujemy automatycznego 301 dla każdego starego adresu bez testu tej instalacji.** [WordPress: redirect_canonical](https://developer.wordpress.org/reference/functions/redirect_canonical/).

## Plan migracji przed publikacją

1. **Mapa i akceptacja:** przygotować pełne zestawienie „typ + ID + stary URL + docelowy URL”, uwzględnić używane historyczne slugi i kolizje nazw. Zatwierdzić mapę osobno od wyglądu podstron. Zachować ID, załączniki oraz aktualne treści; nie nadpisywać produkcyjnej bazy starszą kopią.
2. **Próba na kopii:** sprawdzić nowe trasy oraz powrót do poprzednich ustawień. Dopiero po rozpoznaniu wybierać mechanizm przekierowań: natywny WordPress, mała jawna mapa w kodzie lub reguły serwera. Sama potrzeba nowych adresów nie przesądza o instalowaniu kolejnej wtyczki.
3. **Przekierowania:** każdy stary adres treści ma prowadzić bezpośrednim 301 do właściwego odpowiednika, a ten odpowiadać 200. Unikać pętli, łańcuchów i zbiorczego przekierowania wszystkich starych stron na homepage. Stałe przekierowanie sygnalizuje wyszukiwarce docelowy adres. [Google: przekierowania](https://developers.google.com/search/docs/crawling-indexing/301-redirects).
4. **Spójność:** zaktualizować menu, odsyłacze w treści i szablonach, kanoniczne adresy stron oraz mapę XML. Sprawdzić, czy produkcyjne strony nie odziedziczyły `noindex` z podglądów. Wysłać nową mapę witryny w Search Console, jeżeli jest dostęp do usługi. [Google: migracja adresów](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes).
5. **Test odbiorczy:** dla każdej pozycji zapisać stary URL, status i nagłówek `Location`, końcowy URL, status 200, zgodność treści/ID oraz canonical. Testować anonimowo, z cache i po jego odświeżeniu; osobno sprawdzić paginację, wyszukiwanie, RSS, pliki i podglądy redakcyjne. Nie stosować reguły usuwającej wszystkie parametry zapytania.
6. **Wdrożenie i obserwacja:** przygotować aktualny backup i możliwość odzyskania konfiguracji, uzyskać zgodę na konkretną mapę oraz termin migracji. Zmianę adresów testować oddzielnie od zmian wyglądu; nie włączać jej automatycznie przy scaleniu projektu Kontakt. Po wdrożeniu kontrolować 404, przekierowania i indeksowanie. Google zaleca utrzymywanie przekierowań co najmniej rok; dla dawnych linków szkoły planujemy zachować je dłużej. [Google: migracja i monitoring](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes).

Podgląd Kontakt w GitHub Pages służy obecnie akceptacji projektu. Nie dowodzi działania przyszłego `https://zsp6tom.pl/kontakt/` i nie uruchamia migracji produkcyjnych adresów.
