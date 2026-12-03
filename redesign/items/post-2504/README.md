# Kultura — projekt post-2504

Status: projekt do odrębnej akceptacji. Nie opublikowano go w WordPressie.

## Źródła i zakres

- [Publiczny wpis WordPress 2504](https://zsp6tom.pl/?p=2504).
- [Rekord REST](https://zsp6tom.pl/?rest_route=/wp/v2/posts/2504), pobrany przez zespół 3 grudnia 2026; modified: 2026-09-09T21:45:42.
- Istniejący slug: kultura. Wpis jest zbiorczym działem, nie pojedynczą wiadomością.
- Lokalny rekord roboczy: dist/series/sources/post-2504.json; nie dołączać surowego źródła do publicznego podglądu.

Układ: kulturalny dziennik: relacja główna, datowana lista spektakli, galeria i półka literacka

Wybrane materiały źródłowe:
- Lalka i Centrum Komiksu EC1 7.02.2026
- Szalone nożyczki 4.04.2025
- Skrzypek na dachu 6.03.2025
- Lalka 4.02.2025
- W kręgu masek zapustnych
- Smardzewice i Inowłódz
- Narodowe Czytanie Dziadów
- Narodowe Czytanie 2025/2026

Daty wydarzeń pochodzą z treści lub tytułu danego wydarzenia. Daty utworzenia i modyfikacji zbiorczego wpisu nie są datami relacji. Przy braku pełnej daty pozostawiono „Relacja archiwalna” albo sam potwierdzony rok. Nie przepisano danych uczniów, prywatnych kontaktów, danych o zdrowiu konkretnych osób ani zdjęć. Nazwiska autorów literackich i historycznych nie oznaczają danych uczniów.

Nie potraktowano daty zakończenia wystawy26.02.2026 jako daty wernisażu. Nie dopisano roku do „4 września br.” na podstawie modyfikacji zbiorczego wpisu. Nazwiska autorów dzieł i postaci literackich pozostają częścią treści.

## Migracja

To świadomie zredagowany wybór, opisany na stronie. Pełny materiał pozostaje obecnie pod źródłowym adresem WP. Przed zastąpieniem treści tego samego ID trzeba przenieść całość dotychczasowej kroniki do trwałego archiwum na stronie szkoły i przestawić odnośnik „Pełne archiwum”. Bez tego po wdrożeniu prowadziłby do tej samej strony. Nie usuwać nieprzeniesionych relacji ani dokumentów. Galeriom nadać podpisy i daty po potwierdzeniu; stare wezwania do zgłoszeń pozostają historyczne. Ustalić osobno publikację fotografii oraz danych osobowych; nie kopiować ich automatycznie do publicznego repo.

Zachować ID, slug, źródłowy adres i nowe treści dopisane podczas prac. Nie nadpisywać bazy. Ewentualny podział na osobne wpisy wymaga planu adresów i osobnej decyzji; obecny projekt go nie wykonuje.

## Kontrola i integracja

Fragment content.html ma jeden H1 i główny element main.z6; style.css jest ograniczony do .z6. Wrapper i logo pochodzą ze wspólnej paczki. Bez formularzy, rejestracji, zapisów ani zewnętrznych skryptów. Ramki opisują wymagany temat i rozdzielczość fotografii. Sprawdzenie struktury, kotwic i zakazanych osadzeń wykonujemy na gotowej partii. Test przeglądarkowy wrappera, telefonu 320/390 px i klawiatury należy do wspólnego QA, nie jest deklarowany jako wykonany przez generator.

## Wykonane sprawdzenia źródłowe

3 grudnia 2026: parser HTML potwierdził jeden main i H1, unikalne ID, komplet kotwic i odwołań ARIA oraz brak formularzy, skryptów i osadzonych obrazów. Odnośniki prowadzą do publicznego źródła lub istniejących działów WP; ten test nie sprawdza działania usług na żywo. Przegląd treści sprawdził rozróżnienie jawnych dat wydarzeń i dat wpisu, archiwalność ogłoszeń oraz pominięcie danych uczniów. Testy wyglądu wspólnego wrappera pozostają odrębnym etapem.

## Pliki do integracji

Treść dla WordPressa znajduje się w pliku `content.html`. Plik `index.html` służy do przeglądu na GitHub Pages. Wersję do wdrożenia wyznacza osobna akceptacja w zadaniu [#40](https://github.com/dobrestronynl-hub/ZSP6/issues/40).

Powiązanie z obecną witryną to `post-2504` i slug `kultura`. Przy integracji motyw ładuje style w kolejności base.css, style.css. Nagłówek, stopka i pasek recenzji podglądu nie należą do treści edytora. Pełne archiwa, dokumenty oraz stare adresy wymagają sprawdzenia na kopii szkoły przed podmianą.
