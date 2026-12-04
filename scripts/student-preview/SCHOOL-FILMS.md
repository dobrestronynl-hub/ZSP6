# Filmy szkolnego kanału

Weryfikacja anonimowa: 4 grudnia 2026. Źródłem doboru jest [kanał wskazany przez szkołę](https://www.youtube.com/@wyspianskitomaszowmazowiec7700/videos), którego oficjalny identyfikator to `UCk_QCemwblQN5pQikFXpJiw`. Wszystkie poniższe nagrania występują w jego publicznym katalogu.

| Dział | Film i dokładny tytuł w YouTube | Publikacja | Czas wyświetlany przez YouTube |
| --- | --- | --- | --- |
| Rekrutacja, page-2537 | [ZSP nr 6 w Tomaszowie Mazowieckim - prezentacja szkoły](https://www.youtube.com/watch?v=6pzAeoyKjdU) | 19.03.2025 | 2:31 |
| Grafika, page-3520 | [Technik Grafiki i Poligrafii Cyfrowej w ZSP 6 w Tomaszowie Maz - Film promuący](https://www.youtube.com/watch?v=BNqFxq_0M-4) | 19.03.2025 | 1:32 |
| Fryzjerstwo, page-23255 | [Technik Usług Fryzjerskich w ZSP 6 w Tomaszów Maz - Film promujący](https://www.youtube.com/watch?v=yuOiQcU65ww) | 19.03.2025 | 1:20 |
| Liceum Sztuk Plastycznych, page-3467 | [15-lecie Liceum Sztuk Plastycznych w Tomaszowie Mazowieckim](https://www.youtube.com/watch?v=RLTm0kJkxDE) | 24.03.2026 | 4:10 |
| Fotografia, page-23259 | [Film promujący kierunek Technik fotografii i multimediów w ZSP nr 6 w Tomaszowie Mazowieckim](https://www.youtube.com/watch?v=8Y5EDui6RTI) | 09.03.2023 | 3:06 |
| Galeria plastyczna, page-256 | [Mural w Liceum Plastycznym ZSP nr 6 w Tomaszowie Mazowieckim 2022](https://www.youtube.com/watch?v=EHwk8kVoCRY) | 17.11.2022 | 3:53 |
| Galeria fotograficzna, page-260 | [Otwarcie wystawy fotograficznej „Miłośnicy czterech kółek” / ZSP 6 Tomaszów Maz.](https://www.youtube.com/watch?v=0NXPPV9YYmA) | 20.04.2023 | 1:20 |

Daty są datami publikacji w `playerMicroformatRenderer`, nie domniemanymi datami wydarzeń. Czas pochodzi z widocznego katalogu kanału; surowe `lengthSeconds` może różnić się o sekundę wskutek zaokrąglenia. Krótsze, poprawione redakcyjnie tytuły kart odnoszą się do tych samych filmów. Oryginalną pisownię tytułów, łącznie z literówką, przechowuje pole `source_title`.

## Potwierdzenie i ograniczenia

Dla każdego wybranego identyfikatora oficjalna strona `watch?v=…` oraz `youtube.com/oembed?url=…&format=json` zwróciły HTTP 200. Dane odtwarzacza wskazały ten sam identyfikator kanału, `playabilityStatus=OK` oraz `playableInEmbed=true`. Oficjalne oEmbed potwierdziło autora i adres kanału. To potwierdzenie dostępności w chwili kontroli, nie gwarancja przyszłej dostępności YouTube.

Obejrzano każdą wybraną miniaturę. Cztery pozostają oryginalnymi plikami JPEG 480×360 wskazanymi przez oEmbed. Dla filmów `yuOiQcU65ww`, `8Y5EDui6RTI` i `0NXPPV9YYmA` fotografie z wyraźnymi twarzami zastąpiono autorskimi neutralnymi plakatami SVG 480×360 z piktogramem filmu z `school_icons.py`. Plakaty nie udają kadrów nagrania; samych filmów nie zmieniono. Usunięto trzy fotografie z katalogu źródłowego do publikacji.

Dwa wcześniejsze kandydaty z projektów fizycznych pominięto, ponieważ ich obrazy zawierały osobowe podpisy i oznaczenia klas; tych obrazów również nie ma w katalogu źródłowym do publikacji. Nie wykonano pełnej redakcji materiałów wideo znajdujących się na zewnętrznym kanale. Podczas pakowania należy uwzględnić bieżące `FILM_POSTERS`, a nie nieużywane JPG z wcześniejszego roboczego builda.

Filmy są wyraźnie oznaczone jako materiały archiwalne wraz z datą publikacji. Nie zastępują aktualnych zasad rekrutacji. Weryfikacja dotyczy pochodzenia, metadanych i dostępności; nie deklarujemy pełnej dostępności napisów lub audiodeskrypcji samych nagrań.

## Integracja

1. Zarejestruj każdą parę `FILM_POSTERS: nazwa → Path` przez istniejący mechanizm `pinned_asset`, zachowując mapowanie w `shared`.
2. Wywołaj `add_school_films(key, markup, asset_url)` po redakcji treści, przed `clean_html` i podpisem wersji. Niezwiązane klucze zwracają identyczny tekst. Ponowne wywołanie nie dubluje sekcji.
3. Tylko dla kluczy w `PAGE_FILMS` dodaj haszowane zasoby `FILMS_CSS` oraz `FILMS_JS` jako lokalne CSS i skrypt `defer`.

Początkowy HTML nie ma iframe, zewnętrznych miniaturek, preconnect ani zewnętrznego skryptu. Bez JavaScript działa zwykły odnośnik do YouTube. Przyciski są ujawniane dopiero po inicjalizacji lokalnego skryptu. Wybranie „Wczytaj odtwarzacz” tworzy iframe w domenie `youtube-nocookie.com` z `autoplay=0`. Osobne zamknięcie usuwa iframe i przywraca fokus. Link rezerwowy pozostaje dostępny przez cały czas.

Jawne `referrerPolicy=strict-origin-when-cross-origin` przekazuje wymagany przez YouTube origin bez pełnej ścieżki podstrony; brak Referer może powodować błąd 153. Tryb rozszerzonej prywatności nie oznacza braku komunikacji z YouTube po uruchomieniu. Zasady potwierdzono w [pomocy YouTube o osadzaniu](https://support.google.com/youtube/answer/171780) i [oficjalnym opisie parametrów odtwarzacza](https://developers.google.com/youtube/player_parameters).
