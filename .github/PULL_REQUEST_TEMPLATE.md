## Zakres

<!-- Jeden PR treści = jedna strona albo jeden wpis. Baza PR: codex/redesign. Dla osobnego PR technicznego opisz zakres i dotknięte podglądy. -->

- Zadanie: <!-- #numer -->
- Typ / WordPress ID: <!-- page 318 lub post ID -->
- Klucz w `content/inventory.json`: <!-- page-ID / post-ID -->
- Publiczny URL źródła:
- Data sprawdzenia treści źródłowej:
- Status: <!-- in_progress / in_review / changes_requested / approved / integrated -->
- Co zmieniono i dlaczego:
- Brakujące materiały / otwarte decyzje:

## Podgląd do oceny

- URL podglądu tej pozycji: <!-- projekt/podglady/<klucz>/<pełny SHA>/index.html -->
- Pełny SHA commitu przedstawionego w podglądzie:
- Wspólne elementy lub inne podglądy dotknięte zmianą:

<!-- Artefakt PR nie publikuje się automatycznie. Eksport na main obejmuje tylko wybraną pozycję i jej potrzebne zasoby; nie cały diff ani pozostałe projekty. Katalogu podglądu z SHA nie nadpisujemy. Pola review_url i reviewed_commit w rejestrze muszą odpowiadać tej wersji. -->

## Wyniki kontroli

<!-- Wpisz wynik i ograniczenia. Nie zaznaczaj kontroli, której nie wykonano. -->

- Treść, ID, daty, pliki i linki:
- Telefon (w tym 320 px) i komputer — brak przewijania poziomego:
- Klawiatura, fokus, nagłówki, opisy obrazów, kontrast:
- Interakcje oraz wpływ na inne podglądy:
- Wyniki dostępnych sprawdzeń automatycznych:
- Co pozostaje do sprawdzenia w WordPressie:

## Akceptacja użytkownika

<!-- Uzupełnij po jawnej zgodzie. Samodzielnie utworzony PR można zatwierdzić komentarzem lub zgodą w rozmowie; nie udawaj formalnego GitHub Approve. Zielone CI nie jest zgodą na projekt. -->

- Decyzja / odnośnik do komentarza lub zapisu zgody:
- Osoba oraz data i godzina ze strefą:
- Pełny zaakceptowany SHA:
- URL zaakceptowanego podglądu:

Nowy commit wymaga ponownej akceptacji. Zapis zgody w komentarzu/zadaniu nie wymaga commitu do tej gałęzi.
Dopiero po zgodzie aktualizujemy `approved_commit` i `approval_reference` w rejestrze. Sam wynik CI ani publikacja eksportu na GitHub Pages nie stanowią akceptacji.

## Scalenie

- [ ] PR wskazuje `codex/redesign` jako bazę.
- [ ] Akceptacja dotyczy obecnego SHA i przedstawionego podglądu.
- [ ] Nie zmieniono produkcyjnego WordPressa, jego ID ani slugów.
- [ ] Nie dodano sekretów, kopii bazy ani niepublicznych materiałów do publicznego repozytorium/podglądu.

Po scaleniu: zapisz SHA scalenia w zadaniu/rejestrze i sprawdź pozycję w składanej witrynie. Status `integrated` nie oznacza publikacji. Cała witryna trafi na produkcję po testach integracji i osobnej zgodzie użytkownika na wspólne wydanie.
