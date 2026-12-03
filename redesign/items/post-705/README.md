# Wycieczki — projekt post-705

Status: projekt do odrębnej akceptacji. Nie opublikowano go w WordPressie.

## Źródła i zakres

- [Publiczny wpis WordPress 705](https://zsp6tom.pl/?p=705).
- [Rekord REST](https://zsp6tom.pl/?rest_route=/wp/v2/posts/705), pobrany przez zespół 3 grudnia 2026; modified: 2026-10-29T21:17:01.
- Istniejący slug: wycieczki. Wpis jest zbiorczym działem, nie pojedynczą wiadomością.
- Lokalny rekord roboczy: dist/series/sources/post-705.json; nie dołączać surowego źródła do publicznego podglądu.

Układ: dziennik miejsc z osią włoskiej podróży i odrębnymi relacjami z Polski i Grecji

Wybrane materiały źródłowe:
- Fotoforma 6.10.2026
- Auschwitz-Birkenau
- Spływ Pilicą
- Włochy 2026 – Wenecja
- Włochy 2026 – Padwa
- Włochy 2026 – Chioggia i Arquà Petrarca
- Grecja 2026
- Meteory

Daty wydarzeń pochodzą z treści lub tytułu danego wydarzenia. Daty utworzenia i modyfikacji zbiorczego wpisu nie są datami relacji. Przy braku pełnej daty pozostawiono „Relacja archiwalna” albo sam potwierdzony rok. Nie przepisano danych uczniów, prywatnych kontaktów, danych o zdrowiu konkretnych osób ani zdjęć. Nazwiska autorów literackich i historycznych nie oznaczają danych uczniów.

Nie scalono niedatowanej relacji „Meteory” z wyjazdem o tytule „Grecja 2026”. Włoskie relacje zachowują numer projektu i akredytacji. Brak zapisów, cen, terminów przyszłych wycieczek.

## Migracja

To świadomie zredagowany wybór, opisany na stronie. Pełny materiał pozostaje obecnie pod źródłowym adresem WP. Przed zastąpieniem treści tego samego ID trzeba przenieść całość dotychczasowej kroniki do trwałego archiwum na stronie szkoły i przestawić odnośnik „Pełne archiwum”. Bez tego po wdrożeniu prowadziłby do tej samej strony. Nie usuwać nieprzeniesionych relacji ani dokumentów. Galeriom nadać podpisy i daty po potwierdzeniu; stare wezwania do zgłoszeń pozostają historyczne. Ustalić osobno publikację fotografii oraz danych osobowych; nie kopiować ich automatycznie do publicznego repo.

Zachować ID, slug, źródłowy adres i nowe treści dopisane podczas prac. Nie nadpisywać bazy. Ewentualny podział na osobne wpisy wymaga planu adresów i osobnej decyzji; obecny projekt go nie wykonuje.

## Kontrola i integracja

Fragment content.html ma jeden H1 i główny element main.z6; style.css jest ograniczony do .z6. Wrapper i logo pochodzą ze wspólnej paczki. Bez formularzy, rejestracji, zapisów ani zewnętrznych skryptów. Ramki opisują wymagany temat i rozdzielczość fotografii. Sprawdzenie struktury, kotwic i zakazanych osadzeń wykonujemy na gotowej partii. Test przeglądarkowy wrappera, telefonu 320/390 px i klawiatury należy do wspólnego QA, nie jest deklarowany jako wykonany przez generator.

## Wykonane sprawdzenia źródłowe

3 grudnia 2026: parser HTML potwierdził jeden main i H1, unikalne ID, komplet kotwic i odwołań ARIA oraz brak formularzy, skryptów i osadzonych obrazów. Odnośniki prowadzą do publicznego źródła lub istniejących działów WP; ten test nie sprawdza działania usług na żywo. Przegląd treści sprawdził rozróżnienie jawnych dat wydarzeń i dat wpisu, archiwalność ogłoszeń oraz pominięcie danych uczniów. Testy wyglądu wspólnego wrappera pozostają odrębnym etapem.

## Pliki do integracji

Treść dla WordPressa znajduje się w pliku `content.html`. Plik `index.html` służy do przeglądu na GitHub Pages. Wersję do wdrożenia wyznacza osobna akceptacja w zadaniu [#37](https://github.com/dobrestronynl-hub/ZSP6/issues/37).

Powiązanie z obecną witryną to `post-705` i slug `wycieczki`. Przy integracji motyw ładuje style w kolejności base.css, style.css. Nagłówek, stopka i pasek recenzji podglądu nie należą do treści edytora. Pełne archiwa, dokumenty oraz stare adresy wymagają sprawdzenia na kopii szkoły przed podmianą.
