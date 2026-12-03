# Biblioteka — osobny projekt do akceptacji

Zgłoszenie: [#19](https://github.com/dobrestronynl-hub/ZSP6/issues/19) · [Epic #1](https://github.com/dobrestronynl-hub/ZSP6/issues/1).
Źródło: [Biblioteka ZSP 6](https://zsp6tom.pl/?page_id=2775).

- Status: osobny projekt do oceny; brak akceptacji użytkownika.
- WordPress ID: `2775`; typ: `page`; slug: `biblioteka-zsp-6`.
- Gałąź robocza: `codex/page-2775-biblioteka`; baza PR: `codex/redesign`.
- Dokładny SHA i niezmienny adres podglądu zapisujemy w zadaniu, PR i rejestrze na `main`.
- Kontakt i Rekrutacja pozostają odrębnymi projektami, poza zakresem tego PR.

## Cel i układ

Ułatwić uczniom znalezienie godzin biblioteki, informacji o koncie czytelnika
i materiałów czytelniczych. Informacje praktyczne mają pierwszeństwo przed
historycznymi relacjami. Nieaktualnego kalendarza nie przedstawiamy jako bieżących
wydarzeń. Zasady redakcyjne, źródła i ograniczenia zapisano w [SOURCES.md](SOURCES.md).

Projekt zachowuje jasny styl: papier #f7f5ef, ciemna zieleń #202821 i pomarańcz
#e76415. Motto „Atmosfera Rozwój Pasja” pozostaje bez kropek. Fotografie zastępują
ramki z opisem kadru i rozdzielczością do przygotowania przez szkołę.

- Godziny pracy z odrębnymi przedziałami w poniedziałek i piątek.
- Potwierdzone odnośniki do materiałów bibliotecznych.
- Oddzielenie praktycznych informacji od archiwalnych wydarzeń.
- Responsywny układ, dostępna klawiatura i lokalne zasoby.

Nie zakładamy kont czytelników, nie logujemy się do nich i nie przesyłamy odpowiedzi
do ankiet. Brakujące aktualne informacje wymagają potwierdzenia przez bibliotekę.

## Podgląd i testy

Uruchom serwer z katalogu repozytorium i otwórz
`/redesign/items/page-2775/index.html`. Zasoby pozostają wewnątrz katalogu projektu.
Eksport na GitHub Pages trafia do `projekt/podglady/page-2775/<SHA>/`.
Poprzednich eksportów nie nadpisujemy. Wyniki sprawdzeń i ich ograniczenia opisuje
[QA.md](QA.md).

Docelowy adres `/biblioteka/` pozostaje propozycją na etap integracji. Istniejący
WordPress ID, slug `biblioteka-zsp-6` i adres produkcyjny nie zostały zmienione.

W podglądzie link do pełnego archiwum prowadzi do obecnej strony WordPressa.
Przed zastąpieniem jej w produkcji należy przenieść pełne historyczne relacje do
archiwum w ramach tej pozycji i wskazać jego rzeczywisty adres lub kotwicę. Nie wolno
pozostawić odnośnika prowadzącego w kółko do nowej strony ani utracić historii.
NPRC pozostaje odrębną pozycją `post-3078`, wymagającą własnego projektu i akceptacji.

## Warunki ukończenia

Projekt wymaga osobnego podglądu i akceptacji dokładnej wersji. Po zmianie kodu ponowić review. Scalenie zatwierdzonego PR do `codex/redesign` nie publikuje strony na WordPressie; element musi jeszcze przejść wspólny test i akceptację całego wydania.

## Uwagi

- Zachować istniejące ID i adres źródłowy, chyba że osobno zatwierdzono przekierowanie. Brak automatycznego wdrażania do WordPressa.

