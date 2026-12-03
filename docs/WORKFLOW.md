# ZSP6 — projektowanie i akceptacja kolejnych podstron

Pracujemy w istniejącym repozytorium [dobrestronynl-hub/ZSP6](https://github.com/dobrestronynl-hub/ZSP6). Zakres obejmuje **30 stron WordPressa i 13 wpisów**: każda pozycja otrzymuje własny projekt, podgląd i akceptację. Następnie składamy je w **jedno wspólne wydanie produkcyjne**. Przygotowanie tego procesu nie oznacza zaprojektowania ani zatwierdzenia wszystkich 43 pozycji.

Obecna zapowiedź na [zsp6tom.pl](https://zsp6tom.pl/) działa przez cały czas prac. Scalenie PR ani zmiana statusu zadania nie publikuje podstrony w WordPressie.

## Gdzie sprawdzamy postęp

- **Rejestr:** [`content/inventory.json`](../content/inventory.json) jest źródłem statusów. Klucz pozycji ma postać `page-ID` albo `post-ID`.
- **Portal projektu:** [projekt/](https://dobrestronynl-hub.github.io/ZSP6/projekt/) na GitHub Pages pokazuje dane rejestru oraz odsyłacze do źródła, zadania i dostępnego podglądu.
- **Kod pozycji:** `redesign/items/<klucz>/` w gałęzi roboczej. Początkowo zawiera brief w `README.md`; projekt otrzyma później własny `index.html` i zasoby.

Na etapie konfiguracji portalu pozycje bez projektu mają komunikat „Projekt jeszcze nieprzygotowany”. Link do źródłowej strony nie jest nowym podglądem. Nie tworzymy 43 pozornie gotowych projektów przez skopiowanie szablonu.

## Punkt odniesienia

Zatwierdzone kierunki wizualne to [oficjalna.html](https://dobrestronynl-hub.github.io/ZSP6/oficjalna.html) i [kreatywna.html](https://dobrestronynl-hub.github.io/ZSP6/kreatywna.html). Pozostałe pliki, dodatki i prototypy obecne na `main` są materiałem roboczym, dopóki użytkownik osobno ich nie zaakceptuje. Sama obecność kodu w repozytorium nie oznacza zgody na produkcję.

Każda pozycja ma typ `page` albo `post`, istniejący WordPress ID, publiczny adres źródłowy, datę sprawdzenia treści oraz opis zakresu. **Nazwa gałęzi lub pliku projektu nie zmienia ID ani sluga w WordPressie.**

## Jedno zadanie → jeden podgląd → jeden PR

1. Otwórz istniejące zadanie z panelu 43 treści. Nie twórz drugiego zadania dla tego samego ID. Formularz „Podstrona lub wpis” służy przyszłym, osobno uzgodnionym rozszerzeniom zakresu. Uzupełnij odbiorcę, treści do zachowania i brakujące materiały. Sprawdź bieżącą wersję źródła, zamiast polegać wyłącznie na starszym eksporcie.
2. Utwórz gałąź z aktualnego `codex/redesign`: `codex/page-ID-slug` dla strony lub `codex/post-ID-slug` dla wpisu. Przykład nazwy: `codex/page-318-kontakt`. Nie łącz kilku pozycji treści w jednym PR.
3. Przygotuj projekt i jeden wskazany podgląd tej pozycji. Używaj wspólnych elementów interfejsu; istotne zmiany tych elementów wymagają ponownego sprawdzenia wszystkich dotkniętych podglądów. Brakujące zdjęcia zastępuj ramkami z opisem kadru, proporcjami i zalecaną rozdzielczością.
4. Otwórz PR **do `codex/redesign`**, połącz go z zadaniem i uzupełnij szablon. Sprawdzenie PR przygotowuje artefakt do pobrania. Po kontroli przygotuj publiczny podgląd wyłącznie tej pozycji zgodnie z procedurą poniżej i podaj jego URL oraz pełny SHA.
5. Zapisz wyniki kontroli i poproś o ocenę konkretnej wersji. Uwagi trafiają do tego samego zadania/PR. Po poprawkach aktualizuj SHA, podgląd i wyniki kontroli.
6. Po jawnej akceptacji użytkownika scal zaakceptowaną wersję do `codex/redesign`, odnotuj SHA scalenia i sprawdź ją w składanej witrynie. Nie wdrażaj jeszcze tej pozycji na produkcję.

Zmiany wspólnego szkieletu lub narzędzi mogą mieć osobne PR techniczne. Nie zastępują one osobnych zadań, podglądów i akceptacji 43 pozycji treści.

## Publikacja podglądu do oceny

CI dla PR przygotowuje artefakt do pobrania; nie zapisuje automatycznie do `main` ani WordPressa. Wybraną wersję eksportujemy ręcznie jako statyczny podgląd do:

```text
projekt/podglady/<page-ID-lub-post-ID>/<pełny-40-znakowy-SHA>/index.html
```

Eksport trafia do `main`, skąd obsługuje go istniejący GitHub Pages. Wrzucamy **tylko wybrany podgląd i potrzebne mu publiczne zasoby** — nie cały diff gałęzi ani niezakończone projekty innych pozycji. Nie zmieniamy konfiguracji Pages i nie potrzebujemy sekretów dostępu do WP.

Katalog z SHA jest niezmiennym zapisem ocenianej wersji. Nie nadpisujemy jego zawartości: poprawka otrzymuje nowy commit i nowy katalog. W `content/inventory.json` zapisujemy `review_url` oraz `reviewed_commit` wskazujące tę samą wersję. Przed przekazaniem do oceny otwieramy opublikowany URL i sprawdzamy kompletność zasobów. Portal kieruje do tego konkretnego podglądu.

Publikacja takiego eksportu do `main` jest publikacją **podglądu**, nie scaleniem kodu pozycji do `codex/redesign` i nie zgodą na wdrożenie do szkoły. Materiały niepubliczne wymagają prywatnego środowiska zamiast tego procesu.

## Statusy

Status pozycji zapisujemy w `content/inventory.json` i aktualizujemy przy przejściu do następnego etapu. Zadanie i PR mają wskazywać ten sam stan.

| Status | Znaczenie i warunek przejścia |
| --- | --- |
| `todo` | Pozycja zidentyfikowana przez typ, ID i źródłowy URL; prace nie rozpoczęły się. |
| `in_progress` | Trwa projektowanie w osobnej gałęzi. |
| `in_review` | Gotowy podgląd, PR, pełny SHA i wyniki kontroli czekają na ocenę użytkownika. |
| `changes_requested` | Zapisano uwagi; projekt wymaga poprawy i ponownego przeglądu. |
| `approved` | Użytkownik jawnie zaakceptował wskazany podgląd i dokładny SHA. |
| `integrated` | Zaakceptowana wersja została scalona i sprawdzona w składanej witrynie; nadal nie jest opublikowana w WP. |
| `published` | Pozycja weszła do wspólnego wydania i została sprawdzona pod swoim produkcyjnym adresem. |

Nowa wersja po uwagach wraca z `changes_requested` do `in_progress`, a następnie do `in_review`. Zmiana zaakceptowanego projektu również wymaga ponownego przeglądu; nie przenosimy akceptacji automatycznie na nowszy commit.

## Jak zapisujemy akceptację

Akceptacja jest decyzją użytkownika, nie wynikiem automatycznego testu. Zapis zawiera:

- typ treści i WordPress ID;
- adres podglądu i **pełny SHA zaakceptowanego commitu**;
- osobę akceptującą, datę i godzinę ze strefą czasową;
- jednoznaczną zgodę oraz link do komentarza lub zapisu zgody w rozmowie;
- odnośnik do wyników kontroli tej wersji.

Przykład zapisu: „Akceptuję projekt `page 318` z podglądu `<URL>` dla commitu `<pełny SHA>”. Obok zapisujemy autora, czas w formacie ISO 8601 i źródło zgody. Zachowujemy tylko informacje potrzebne do udokumentowania decyzji, bez prywatnej zawartości rozmowy.

Dopiero po tej zgodzie uzupełniamy `approved_commit` i `approval_reference` w rejestrze. `approved_commit` musi wskazywać dokładnie oceniony `reviewed_commit`; `approval_reference` prowadzi do zapisu decyzji, autora i czasu. Sam wpis w tych polach nie zastępuje rzeczywistej zgody użytkownika.

Właściciel repozytorium nie może wystawić formalnego GitHub „Approve” własnemu PR. W takim przypadku wystarcza jawna akceptacja użytkownika w komentarzu lub rozmowie, odnotowana powyżej. To **procedura ręczna**; nie zakładamy, że GitHub lub CI sam wymusza tę bramkę. Zielone sprawdzenia CI nie oznaczają akceptacji projektu.

Nowy commit w PR unieważnia dotychczasową akceptację tego PR. Wycofujemy bieżący status `approved` i aktywne powiązanie zgody z nową wersją; historyczny zapis decyzji pozostaje w zadaniu. Zgodę zapisujemy w komentarzu/zadaniu, a rejestr aktualizujemy odrębnie, aby jej udokumentowanie nie wymagało kolejnego commitu do zaakceptowanej gałęzi. Po scaleniu zachowujemy powiązanie zaakceptowanego SHA z SHA scalenia. Rozwiązanie konfliktu lub późniejsza zmiana wpływająca na treść, wygląd czy działanie wymaga ponownej oceny dotkniętej pozycji.

## Którą wersję ocenia szkoła

Pod adresem `szkola/` oraz w indywidualnym projekcie otwiera się ten sam plik HTML z tym samym menu, treścią i wersjonowanymi zasobami. „Stały link do tej wersji” w stopce zachowuje oceniany widok. „Zgłoś uwagi lub akceptację” otwiera zadanie konkretnej pozycji.

Rejestr wskazuje commit projektu w `reviewed_commit`, jego niezmienny eksport w `review_url` i identyfikator widoku w `review_version`. Identyfikator obejmuje dokument oraz wersje używanych stylów, skryptów i logo. Akceptacja dotyczy jednej pozycji i wskazanej wersji. Po zmianie ocenianego widoku przygotowujemy nową wersję. Poprzedni adres nadal pozwala odtworzyć wcześniejszy widok.

Przy budowaniu `python scripts/student-preview/build.py` odczytuje materiał bazowy wskazany w `design_source_commit`, odtwarza wersje po korekcie danych i składa wspólną nawigację. Po zarejestrowaniu nowych commitów `python scripts/student-preview/check.py` porównuje gotowe dokumenty w witrynie i pod oboma stałymi adresami oraz sprawdza ich zasoby. Pakiet integracyjny powstaje z tych samych ocenianych stron.

## Kontrola pojedynczego podglądu

W PR zapisujemy **wynik, testowany SHA i ewentualne ograniczenia**, a nie samą listę planowanych testów:

- zgodność treści z publicznym źródłem WP, poprawne ID, daty, pliki i odsyłacze;
- czytelność i brak przewijania poziomego na telefonie oraz komputerze, w tym przy 320 px szerokości;
- obsługa klawiaturą, widoczny fokus, struktura nagłówków, opisy obrazów i kontrast;
- działanie menu, linków, przycisków oraz rzeczywiście dostępnych funkcji;
- jasne oznaczenie brakujących zdjęć i materiałów; brak fikcyjnych danych i pozornie działających formularzy;
- wpływ na wspólne elementy i inne podglądy, jeśli były zmieniane.

Statyczny podgląd potwierdza projekt. Nie potwierdza jeszcze działania PHP, wtyczek, edycji treści ani cache WordPressa.

## Podglądy i dane

Podglądy w GitHub Pages są **publiczne**. `noindex` ogranicza wskazówki dla wyszukiwarek, ale nie jest kontrolą dostępu. Publikujemy tam tylko materiały przeznaczone do publicznego wglądu. Nie dodajemy do repozytorium haseł, danych dostępowych, kopii bazy, prywatnych dokumentów ani niezatwierdzonych do publikacji fotografii uczniów.

Dla niepublicznych materiałów i testów integracji przygotujemy osobną, chronioną kopię WordPressa. Nie zastępujemy ochrony hasłem przez ukryty link. Repozytorium i CI służą kodowi, podglądom i kontrolom; **nie konfigurujemy automatycznego wdrażania do produkcyjnego WP ani jego sekretów**.

## Złożenie całej witryny i jedno wydanie

1. Gdy wszystkie 30 stron i 13 wpisów mają status `integrated`, przygotuj spójną wersję całej witryny z `codex/redesign`. Odnotuj dokładny SHA wydania oraz mapowanie pozycji na zaakceptowane wersje. Brakująca akceptacja blokuje deklarację gotowości całego zakresu.
2. Na chronionej kopii WP sprawdź finalny motyw i pełne ścieżki użytkownika: nawigację, strony i wpisy, listy/archiwa, wyszukiwanie, dokumenty, formularze, widoki mobilne, dostępność, metadane, przekierowania i cache. Sprawdź też dodawanie oraz edycję treści w panelu.
3. Porównaj stan treści z aktualną produkcją. Zachowaj istniejące **WordPress ID, slugi i adresy**. Uwzględnij aktualności oraz poprawki opublikowane w czasie prac. Nie nadpisuj produkcyjnej bazy starszą bazą z kopii roboczej; wdrażaj kod i tylko uzgodnione zmiany treści pod właściwymi ID.
4. Przed zmianą motywu przygotuj i sprawdź kopię plików oraz bazy, instrukcję powrotu i dostęp do mechanizmu odzyskiwania. Ocenę wtyczek wykonuj na podstawie zależności: treści, shortcode, galerie, formularze, SEO, cache i praca redakcji. Wyłączaj lub usuwaj dodatki dopiero po testach zastępujących je funkcji.
5. Przedstaw użytkownikowi **całą złożoną witrynę**, dokładny SHA wydania, wyniki integracji i sposób powrotu. Uzyskaj osobną, jawną zgodę na publikację tego wydania. Akceptacje poszczególnych podstron ani scalenie do `main` nie zastępują zgody na wdrożenie.
6. W jednym uzgodnionym wdrożeniu włącz finalny motyw i zakończ używanie przejściowego adaptera zapowiedzi. Sprawdź witrynę anonimowo oraz w panelu, odśwież właściwy cache i dopiero wtedy oznacz pozycje jako `published`. Zapisz datę, wersję, SHA i wyniki sprawdzenia produkcji.

Zmiana zakresu lub etapowe publikowanie pojedynczych pozycji wymaga nowej decyzji użytkownika. Do tego czasu obowiązuje model: indywidualna akceptacja projektów, wspólne wdrożenie całej witryny.

