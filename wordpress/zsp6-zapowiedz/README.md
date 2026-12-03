# Adapter WordPress — ZSP6, wersja 0.3.0

**Wersja z oknem ankiety Google Forms. Sama aktywacja zachowuje dotychczasową publiczną stronę główną.** Nowy wygląd można obejrzeć po zalogowaniu przez Ustawienia → ZSP6 zapowiedź. Publiczną zapowiedź włącza osobny przycisk w tym panelu.

Kod przygotowano lokalnie. Pliki `zsp6-zapowiedz.php`, `template.php` i wygenerowany `content.php` przeszły kontrolę składni `php -n -l` w PHP 8.3.37. Test integracji w działającym WordPressie i odczyt stanu po instalacji pozostają odrębnymi krokami.

## Zakres i stan publikacji

Adapter może zastąpić szablon wyłącznie przy `is_front_page()`. Wyklucza paginację, feed, embed, wyszukiwanie, systemowy podgląd strony/wpisu, Personalizację, 404, trackbacki i panel administracyjny. W pozostałych przypadkach oddaje oryginalny szablon. Nie zmienia motywu, menu, adresów, szkolnych treści ani ustawienia strony głównej.

Jedyna własna opcja to `zsp6_zapowiedz_live`: brak lub wartość inna niż ciąg `1` oznacza wyłączony widok publiczny. Aktywacja, ponowna aktywacja i dezaktywacja usuwają tę opcję. Włączenie następuje wyłącznie po świadomym przesłaniu formularza przez administratora. Aktualizacja już aktywnej wtyczki sama nie zmienia wcześniej zapisanego trybu.

Formularz korzysta z `admin-post.php`, przyjmuje wyłącznie POST, sprawdza `manage_options`, nonce i dokładną wartość `on` albo `off`. Nie przyjmuje dowolnych nazw opcji ani adresu przekierowania. Niepełna/pusta paczka blokuje włączenie. Brak plików lub pusty fragment podczas renderowania pozostawia oryginalny szablon.

## Prywatny podgląd

Link prowadzi do głównego adresu witryny z `zsp6_preview=1` oraz nonce przypisanym do użytkownika i sesji WordPressa. Działa tylko dla zalogowanego użytkownika z `manage_options` i poprawnym nonce, wyłącznie na stronie głównej. Skopiowany link nie daje anonimowej osobie prawa do podglądu; wygasły link wymaga ponownego otwarcia panelu ustawień. Osoba akceptująca podgląd potrzebuje własnego konta z odpowiednim uprawnieniem.

Ochrona podglądu obejmuje:

- `DONOTCACHEPAGE` ustawiane po wykryciu flagi już podczas ładowania wtyczki;
- `nocache_headers()` oraz jawne `Cache-Control: no-store, no-cache, must-revalidate, max-age=0, private` przed wyborem szablonu;
- oficjalne `litespeed_control_set_nocache` dla bieżącej odpowiedzi, jeżeli LiteSpeed Cache jest aktywny;
- `X-Robots-Tag: noindex, nofollow, noarchive` oraz filtr `wp_robots`;
- `Referrer-Policy: no-referrer`, aby adres z nonce nie trafiał do nagłówka odsyłającego;
- odrzucenie podglądu, jeżeli odpowiedź zaczęła się przed wysłaniem nagłówków ochronnych;
- wyłączenie `redirect_canonical` tylko dla autoryzowanego podglądu, aby nie zgubić jego parametrów.

Flaga na innej podstronie nie przełącza jej szablonu. Niepoprawny, wygasły lub anonimowy link do podglądu homepage jest odrzucany z kodem 403 i bez treści zapowiedzi. Ochrona dostępu polega na sesji, uprawnieniu i nonce; samo `noindex` nie jest kontrolą dostępu.

Przed uznaniem integracji za gotową trzeba sprawdzić w rzeczywistej instalacji nagłówki podglądu i powtórzyć żądanie bez cookies. Zewnętrzny cache, który ignoruje nagłówki lub obsługuje żądanie przed uruchomieniem WordPressa, pozostaje poza bezpośrednią kontrolą adaptera. W takim przypadku test prywatności nie przechodzi i podglądu nie należy dalej używać do czasu wykluczenia `zsp6_preview` z cache tej warstwy.

## Ankieta

Lokalny `assets/ankieta.js` obsługuje okno ankiety po 3 sekundach. Skrypt jest ładowany wyłącznie po wybraniu szablonu zapowiedzi, przez `wp_enqueue_script` w stopce i strategię `defer` ustawioną przez `wp_script_add_data`. Nie jest ładowany na starych podstronach ani na starej publicznej homepage, kiedy tryb publikacji pozostaje wyłączony. Brak pliku JS oznacza niekompletną paczkę i blokuje przełączenie szablonu.

Automatyczne zaproszenie pojawia się raz na sesję danej karty przeglądarki; link „Otwórz ankietę” pozwala wrócić do niego ręcznie. Gdy `sessionStorage` jest niedostępne, podgląd nadal działa, ale zapamiętanie wyświetlenia nie jest możliwe. Formularz w iframe ładuje się dopiero po otwarciu okna. Bez JavaScriptu zwykły link prowadzi bezpośrednio do Google Forms. Okno można zamknąć przyciskiem lub kliknięciem tła; Escape działa przy fokusie w dokumencie nadrzędnym, ale w sprawdzonym formularzu Google nie zamyka okna przy fokusie wewnątrz iframe. Przycisk zamknięcia pozostaje dostępny. Po zamknięciu skrypt przywraca fokus wcześniejszemu elementowi albo linkowi otwierającemu.

Formularz należy do zewnętrznego Google Forms wskazanego przez właściciela strony. Adapter nie tworzy własnej bazy odpowiedzi, endpointu do ich przesyłania ani automatycznego wysłania ankiety. Weryfikacja obejmuje opóźnienie, zamknięcie okna, klawiaturę, fokus i możliwość przejścia do zewnętrznego formularza bez wysyłania odpowiedzi testowej.

## Paczka i chroniony fragment

Paczka zawiera `zsp6-zapowiedz.php`, `template.php`, `content.php`, `assets/zapowiedz.css`, `assets/ankieta.js`, `assets/logo.webp` i `README.md`.

Generator `scripts/package-homepage.py` wyodrębnia wnętrze `<body>` z `zapowiedz/index.html`, zachowując `#zsp6-home` i `main#main`, i zapisuje je do `content.php` z guardem `ABSPATH`. Bezpośrednie otwarcie tego pliku na serwerze obsługującym PHP kończy się przed wyświetleniem fragmentu. Stary `content.html` nie może znaleźć się w paczce ani pozostać po aktualizacji na serwerze. Wersja 0.1.0 nie była instalowana w tym wdrożeniu; przy innym scenariuszu aktualizacji trzeba to osobno sprawdzić.

Adapter buforuje `include` wyłącznie stałej lokalnej ścieżki `content.php`, po sprawdzeniu prawa do wybranego widoku. Fragment jest zaufanym elementem kodu. Generator odrzuca znaczniki PHP w źródłowym HTML. Nie wolno generować go z parametrów żądania ani treści przesłanej przez odwiedzających.

Prefiks `zsp6-home/assets/` we fragmencie jest zastępowany adresem lokalnego katalogu zasobów wtyczki. CSS i logo są kopiowane ze źródła. Nie pobieramy fragmentu ani zasobów z GitHuba w trakcie wyświetlania strony. Testowe pliki statycznego podglądu integracji nie są elementem paczki.

## Zgodność z obecnym motywem

Adapter zachowuje `wp_head()`, `wp_body_open()` i `wp_footer()`. Jego CSS ładuje się dopiero po wyborze szablonu zapowiedzi. Nie wyłącza wtyczek, plików CSS motywu ani skryptów. Nazwy klas HTML/CSS mają własne prefiksy w miejscach kolizji z Twenty Fourteen.

Wersja 0.2.1 usuwa z odpowiedzi **wyłącznie Dodatkowy CSS aktywnego motywu i wyłącznie po wybraniu szablonu zapowiedzi**. Rzeczywisty Dodatkowy CSS szkoły zawiera globalne reguły `!important`, które wymuszały czarny tekst i dziedziczone tło także w nowym widoku. Filtr `wp_get_custom_css` zwraca pusty tekst tylko przy `template_selected` i zgodności `$stylesheet` z `get_stylesheet()`. Nie zapisuje ani nie usuwa CSS w bazie. Publiczna stara homepage, podstrony, panel i systemowe podglądy zachowują go bez zmian. Flaga wyboru szablonu jest ustawiana w `template_include`, przed `wp_head()`, w którym WordPress generuje `wp-custom-css`.

Wyłącznie w nowym szablonie i wyłącznie dla Twenty Fourteen usuwa z `body` flagi `header-image` i `masthead-fixed`: stary skrypt nagłówka zakłada obecność `#masthead`, którego samodzielny szablon nie ma. Klasy administracyjne, semantyczne WordPressa i wszystkie klasy na dotychczasowych podstronach pozostają bez zmian.

## Instalacja i test wyłącznie z panelu WP

1. Mieć ukończoną kopię zapasową oraz zapisany wygląd i adresy homepage, kontaktu, kierunku i aktualności. Nie przesyłać paczki, jeśli niezależny przegląd kodu zgłosi nierozwiązane problemy.
2. Wtyczki → Dodaj wtyczkę → Wyślij wtyczkę na serwer: przesłać kompletne ZIP i aktywować. Nie używać przycisku publicznego włączenia.
3. Ustawienia → ZSP6 zapowiedź: potwierdzić status „dotychczasowa wersja — zapowiedź wyłączona”, otworzyć prywatny podgląd. Sprawdzić układ na telefonie i komputerze, menu, klawiaturę, fokus, tytuł, logo oraz odsyłacze.
4. W osobnej sesji anonimowej sprawdzić zwykłą homepage i pozostałe adresy względem zapisanej wersji. Otworzyć także dokładny adres prywatnego podglądu bez zalogowania: zapowiedź ma być niedostępna. Sprawdzić nagłówki no-store/noindex i zachowanie cache po ponownych żądaniach.
5. Przed publicznym włączeniem sprawdzić także okno ankiety po 3 sekundach, jego zamykanie i powrót fokusu. Po ukończeniu testów oraz zatwierdzeniu publikacji użyć przycisku publicznego włączenia i sprawdzić zwykłą homepage anonimowo.

## Późniejsza publikacja i cofnięcie

Po zatwierdzeniu można użyć „Włącz zapowiedź publiczną”. „Wyłącz zapowiedź publiczną” przywraca obecny szablon homepage. Obie operacje zlecają LiteSpeed purge **wyłącznie głównego URL** przez `litespeed_purge_url`; adapter nie czyści całego cache witryny ani obiektu/bazy.

Alternatywny rollback dostępny bez hostingu: Wtyczki → Zainstalowane wtyczki → ZSP6 — zapowiedź nowej strony → Dezaktywuj. Dezaktywacja usuwa własną opcję publicznego trybu i również zleca purge głównego URL. Potem sprawdzić homepage anonimowo. Jeśli używany jest inny cache lub dodatkowy CDN, odświeżyć wyłącznie homepage w jego dostępnym panelu. Brak dostępu do tej warstwy trzeba uwzględnić przed publikacją.

Przy finalnym motywie adapter należy dezaktywować. Kod nie nadpisuje szkolnych treści, więc cofnięcie samego adaptera nie wymaga przywracania całej bazy. Jeżeli panel WP przestanie działać, odzyskanie przez panel nie jest zagwarantowane; potrzebne będzie wsparcie hostingu lub dostęp do mechanizmu odzyskiwania WordPressa.

## Oficjalne API użyte w ochronie i cache

- [WordPress: nocache_headers](https://developer.wordpress.org/reference/functions/nocache_headers/)
- [WordPress: wp_robots](https://developer.wordpress.org/reference/hooks/wp_robots/)
- [WordPress: redirect_canonical](https://developer.wordpress.org/reference/hooks/redirect_canonical/)
- [WordPress: wp_nonce_url](https://developer.wordpress.org/reference/functions/wp_nonce_url/)
- [WordPress: wp_get_custom_css](https://developer.wordpress.org/reference/hooks/wp_get_custom_css/)
- [WordPress: wp_custom_css_cb](https://developer.wordpress.org/reference/functions/wp_custom_css_cb/)
- [WordPress: wp_enqueue_script](https://developer.wordpress.org/reference/functions/wp_enqueue_script/)
- [WordPress: wp_script_add_data](https://developer.wordpress.org/reference/functions/wp_script_add_data/)
- [LiteSpeed: kontrola cache i purge URL](https://docs.litespeedtech.com/lscache/lscwp/api/)

