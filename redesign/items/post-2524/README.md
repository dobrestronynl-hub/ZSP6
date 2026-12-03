# Rozwój zawodowy — projekt post-2524

Status: projekt do odrębnej akceptacji. Nie opublikowano go w WordPressie.

## Źródła i zakres

- [Publiczny wpis WordPress 2524](https://zsp6tom.pl/?p=2524).
- [Rekord REST](https://zsp6tom.pl/?rest_route=/wp/v2/posts/2524), pobrany przez zespół 3 grudnia 2026; modified: 2026-11-14T16:21:00.
- Istniejący slug: rozwoj-zawodowy. Wpis jest zbiorczym działem, nie pojedynczą wiadomością.
- Lokalny rekord roboczy: dist/series/sources/post-2524.json; nie dołączać surowego źródła do publicznego podglądu.

Układ: panel mobilności i dokumentów oraz trzy ścieżki zawodowe z relacjami warsztatowymi

Wybrane materiały źródłowe:
- Wyniki rekrutacji 2026-1-PL01-KA121-VET-000406237
- Ogłoszenie Grecja wiosna2027
- Włoskie Praktyki – Broszura projektowa
- Spotkanie z fotografem12.11.2026
- Fotoforma6.10.2026
- Szkolenie BARBICIDE20.10.2026
- CMYK na Politechnice Łódzkiej
- Planowanie produkcji poligraficznej
- Warsztaty introligatorstwa

Daty wydarzeń pochodzą z treści lub tytułu danego wydarzenia. Daty utworzenia i modyfikacji zbiorczego wpisu nie są datami relacji. Przy braku pełnej daty pozostawiono „Relacja archiwalna” albo sam potwierdzony rok. Nie przepisano danych uczniów, prywatnych kontaktów, danych o zdrowiu konkretnych osób ani zdjęć. Nazwiska autorów literackich i historycznych nie oznaczają danych uczniów.

Wyników naboru ani protokołu nie kopiowano, ponieważ mogą zawierać dane uczestników. Brak deklaracji „nabór otwarty” wobec obecności wyników. Grecja2027 pozostaje planem ze źródła, nie obietnicą miejsca. Przy migracji zachować wszystkie edycje, numery projektów, akredytacje, dokumenty i wymagane oznaczenia finansowania; publiczne materiały ocenić osobno.

## Migracja

To świadomie zredagowany wybór, opisany na stronie. Pełny materiał pozostaje obecnie pod źródłowym adresem WP. Przed zastąpieniem treści tego samego ID trzeba przenieść całość dotychczasowej kroniki do trwałego archiwum na stronie szkoły i przestawić odnośnik „Pełne archiwum”. Bez tego po wdrożeniu prowadziłby do tej samej strony. Nie usuwać nieprzeniesionych relacji ani dokumentów. Galeriom nadać podpisy i daty po potwierdzeniu; stare wezwania do zgłoszeń pozostają historyczne. Ustalić osobno publikację fotografii oraz danych osobowych; nie kopiować ich automatycznie do publicznego repo.

Zachować ID, slug, źródłowy adres i nowe treści dopisane podczas prac. Nie nadpisywać bazy. Ewentualny podział na osobne wpisy wymaga planu adresów i osobnej decyzji; obecny projekt go nie wykonuje.

## Kontrola i integracja

Fragment content.html ma jeden H1 i główny element main.z6; style.css jest ograniczony do .z6. Wrapper i logo pochodzą ze wspólnej paczki. Bez formularzy, rejestracji, zapisów ani zewnętrznych skryptów. Ramki opisują wymagany temat i rozdzielczość fotografii. Sprawdzenie struktury, kotwic i zakazanych osadzeń wykonujemy na gotowej partii. Test przeglądarkowy wrappera, telefonu 320/390 px i klawiatury należy do wspólnego QA, nie jest deklarowany jako wykonany przez generator.

## Wykonane sprawdzenia źródłowe

3 grudnia 2026: parser HTML potwierdził jeden main i H1, unikalne ID, komplet kotwic i odwołań ARIA oraz brak formularzy, skryptów i osadzonych obrazów. Odnośniki prowadzą do publicznego źródła lub istniejących działów WP; ten test nie sprawdza działania usług na żywo. Przegląd treści sprawdził rozróżnienie jawnych dat wydarzeń i dat wpisu, archiwalność ogłoszeń oraz pominięcie danych uczniów. Testy wyglądu wspólnego wrappera pozostają odrębnym etapem.

## Pliki do integracji

Treść dla WordPressa znajduje się w pliku `content.html`. Plik `index.html` służy do przeglądu na GitHub Pages. Wersję do wdrożenia wyznacza osobna akceptacja w zadaniu [#41](https://github.com/dobrestronynl-hub/ZSP6/issues/41).

Powiązanie z obecną witryną to `post-2524` i slug `rozwoj-zawodowy`. Przy integracji motyw ładuje style w kolejności base.css, style.css. Nagłówek, stopka i pasek recenzji podglądu nie należą do treści edytora. Pełne archiwa, dokumenty oraz stare adresy wymagają sprawdzenia na kopii szkoły przed podmianą.
