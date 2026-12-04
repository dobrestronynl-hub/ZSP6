"""Career examples for four offers and portfolio bridges for four galleries.

API: add_career_paths(key, main_markup), CSS. Run before final HTML signing.
Only inserts a scoped section; existing reports, links and anchors are retained.
The eight current, anonymized mains were read on 4 December 2026. None had a
separate career section. Gallery IDs are intentionally not treated as duplicate
offers. Examples and portfolio exercises are editorial suggestions, not school
placements, graduate outcomes, guaranteed jobs or additional qualifications.

Primary sources checked on 4 December 2026:
* School offers: https://zsp6tom.pl/?page_id=3467, 3520, 23259, 23255.
* School work galleries: https://zsp6tom.pl/?page_id=256, 258, 260, 262.
* MKiDN: https://www.gov.pl/web/kultura/ksztalcenie-plastyczne2
* ZPE, PGF.04/PGF.05: https://zpe.gov.pl/a/zadania-zawodowe/DLoZbJp7t
* ZPE, AUD.02/AUD.05: https://zpe.gov.pl/a/zadania-zawodowe/D1CYqGPCC
* WUP Lodz, occupational tasks and settings (original text, not its AI summary):
  https://wuplodz.praca.gov.pl/ulotki-statystyki/-/asset_publisher/Q37UqkSUK3Xq/content/15427357-technik-uslug-fryzjerskich

No entitlement to architectural or cosmetic medical practice is implied.
"""

from html import escape
import re

from school_icons import icon


_COURSES = {
    "page-3467": {
        "icon": "brush",
        "title": "Twój warsztat poza szkołą",
        "intro": "Rysunek, kompozycja i myślenie przestrzenne przydają się w różnych pracowniach. Wybrana specjalizacja pomaga zdecydować, w którą stronę rozwijać swoje umiejętności.",
        "roles": (
            ("Studio graficzne", "Plakat wydarzenia, ilustracja do publikacji, okładka albo zestaw materiałów wizualnych. Możesz szukać pierwszych zleceń lub pracy przy prostszych projektach w zespole graficznym."),
            ("Pracownia aranżacji wnętrz", "Tablica inspiracji, dobór kolorów i materiałów, makieta lub wizualizacja pomysłu. Początkiem może być pomoc projektantowi przy opracowaniu i prezentacji koncepcji przestrzeni."),
            ("Zespół przygotowujący wystawy", "Projekt plansz, rozmieszczenie eksponatów, model ekspozycji czy element dekoracji. Przy takich realizacjach liczą się zarówno pomysł, jak i umiejętność wykonania go wspólnie z innymi."),
        ),
        "portfolio_title": "Pokaż, jak powstaje pomysł",
        "portfolio": (
            "Wybierz rysunki i prace malarskie pokazujące obserwację, kompozycję oraz pracę z kolorem.",
            "Dodaj projekt z wybranej specjalizacji: od szkiców i prób do gotowej grafiki albo modelu przestrzeni.",
            "Krótko opisz cel każdej pracy, użyte materiały i swój udział w realizacji.",
        ),
        "entry": "Z taką teczką prac łatwiej pokazać swój warsztat pracowni, do której aplikujesz. Jeśli wybierasz studia artystyczne lub projektowe, dopasuj zestaw do wymagań konkretnej uczelni.",
        "source_label": "O kształceniu plastycznym w MKiDN",
        "source": "https://www.gov.pl/web/kultura/ksztalcenie-plastyczne2",
        "gallery": "page-256",
        "route": "/ZSP6/szkola/kierunki/plastyk/",
        "bridge_title": "Z pracowni do własnej teczki prac",
        "bridge": "Szkic, makieta i praca dyplomowa mogą opowiadać o tym, jak rozwiązujesz zadanie. W portfolio połącz efekt końcowy z próbami, które do niego prowadziły.",
        "bridge_points": ("Pokaż drogę od szkicu do realizacji", "Wybierz prace z własnej specjalizacji", "Opisz swój wkład w projekt zespołowy"),
    },
    "page-3520": {
        "icon": "print",
        "title": "Od pliku do pierwszego zlecenia",
        "intro": "Możesz rozwijać się po stronie projektowania albo produkcji. W obu przypadkach przydaje się umiejętność przygotowania materiału tak, żeby można go było rzeczywiście opublikować lub wydrukować.",
        "roles": (
            ("Studio reklamowe", "Ulotka, etykieta, plakat i grafiki do internetu dla jednego klienta. Na początek możesz przygotowywać różne formaty gotowego projektu i stopniowo brać odpowiedzialność za własne realizacje."),
            ("Drukarnia cyfrowa", "Sprawdzanie plików, przygotowanie wydruku próbnego, druk i wykończenie publikacji. Pierwsze zadania mogą obejmować pomoc przy produkcji oraz kontrolę zgodności wydruku z projektem."),
            ("Wydawnictwo lub studio składu", "Łączenie tekstu i ilustracji w czytelne strony książki, katalogu albo folderu. Próbki składu i poprawnie przygotowany plik do druku pomogą pokazać umiejętności przy rekrutacji."),
        ),
        "portfolio_title": "Projekt i dowód wykonania",
        "portfolio": (
            "Przygotuj spójny zestaw: plakat, ulotkę i grafikę do internetu dla jednego wymyślonego wydarzenia.",
            "Pokaż kilka stron publikacji z czytelną typografią i uporządkowanym składem.",
            "Dołącz zdjęcie wydruku lub opakowania i opisz, jak przygotowano plik do produkcji.",
        ),
        "entry": "Na praktykach poznawaj cały przebieg zlecenia: ustalenia z klientem, korekty, przygotowanie plików i odbiór wydruku. W portfolio zaznacz, które etapy wykonałeś samodzielnie.",
        "source_label": "Zadania technika grafiki w ZPE",
        "source": "https://zpe.gov.pl/a/zadania-zawodowe/DLoZbJp7t",
        "gallery": "page-258",
        "route": "/ZSP6/szkola/kierunki/grafika-i-poligrafia/",
        "bridge_title": "Niech projekt pokaże także wykonanie",
        "bridge": "Litera, opakowanie i nadruk to różne sposoby pracy z komunikatem. Wybierz kilka realizacji i pokaż, jak przygotowany plik zmienił się w gotowy przedmiot lub publikację.",
        "bridge_points": ("Połącz projekt z jego wydrukiem", "Pokaż czytelny skład i typografię", "Opisz przygotowanie pliku do produkcji"),
    },
    "page-23259": {
        "icon": "camera",
        "title": "Twoje kadry w pracy zawodowej",
        "intro": "Dobra fotografia zaczyna się przed naciśnięciem spustu migawki. Planowanie sesji, światło, wybór zdjęć i obróbka tworzą warsztat potrzebny w kilku różnych środowiskach pracy.",
        "roles": (
            ("Studio fotograficzne", "Zdjęcia przedmiotów do sklepu internetowego, portrety i przygotowanie materiału do publikacji. Na początku możesz pomagać przy świetle i planie zdjęciowym oraz opracowywać wybrane ujęcia."),
            ("Redakcja lub zespół wydarzenia", "Krótki reportaż z wystawy, koncertu czy spotkania. Liczy się wybór kadrów, które tworzą historię, czytelne podpisy i terminowe przekazanie gotowego materiału."),
            ("Agencja tworząca multimedia", "Zestaw zdjęć, grafiki i krótki materiał multimedialny do publikacji w internecie. Pierwsze zadania mogą obejmować przygotowanie obrazów i dopasowanie ich do różnych formatów."),
        ),
        "portfolio_title": "Kilka historii zamiast setki zdjęć",
        "portfolio": (
            "Zbuduj krótką, spójną serię na jeden temat. Zadbaj o kolejność i podpisy.",
            "Pokaż fotografię przedmiotu w kontrolowanym świetle oraz wybrany przykład świadomej obróbki.",
            "Dodaj małą publikację multimedialną i opisz swój udział w jej przygotowaniu.",
        ),
        "entry": "Zacznij od konkretnego zadania, na przykład dokumentacji wystawy. Ustal sposób wykorzystania materiału, wykonaj selekcję i przygotuj pliki zgodnie z potrzebami odbiorcy.",
        "source_label": "Zadania technika fotografii w ZPE",
        "source": "https://zpe.gov.pl/a/zadania-zawodowe/D1CYqGPCC",
        "gallery": "page-260",
        "route": "/ZSP6/szkola/kierunki/fotografia-i-multimedia/",
        "bridge_title": "Ułóż własną historię obrazem",
        "bridge": "Portret, plener i fotograficzny plakat pokazują różne strony warsztatu. W portfolio wybierz krótkie serie, które mają wspólny temat, zamiast zbierać wszystkie udane kadry.",
        "bridge_points": ("Zadbaj o kolejność i rytm zdjęć", "Opisz pomysł oraz pracę ze światłem", "Pokaż tylko materiały, które możesz publikować"),
    },
    "page-23255": {
        "icon": "scissors",
        "title": "Z pracowni do pracy z klientem",
        "intro": "Precyzja wykonania jest równie ważna jak rozmowa o oczekiwaniach. W zawodzie rozwijasz zarówno technikę, jak i umiejętność dobrania fryzury do konkretnej osoby.",
        "roles": (
            ("Salon fryzjerski", "Pielęgnacja, strzyżenie, koloryzacja i modelowanie włosów. Początkiem może być praca asystencka przy doświadczonym fryzjerze, z coraz większą samodzielnością w wykonywaniu usług."),
            ("Pracownia fryzur okolicznościowych", "Projekt i wykonanie upięcia dopasowanego do okazji oraz stylizacji. Przydają się próby różnych rozwiązań, plan pracy i umiejętność omówienia pomysłu z klientem."),
            ("Zespół sesji, teatru lub filmu", "Przygotowanie fryzur do zdjęć lub występu i poprawki podczas realizacji. Po zdobyciu doświadczenia możesz szukać współpracy przy takich projektach, zaczynając od pomocy w zespole."),
        ),
        "portfolio_title": "Pokaż formę, detal i technikę",
        "portfolio": (
            "Udokumentuj kilka różnych fryzur, także ćwiczenia wykonane na główce treningowej.",
            "Fotografuj pracę z kilku stron, w równym świetle, żeby było widać linię i dokładność wykonania.",
            "Opisz zastosowaną technikę, założenia stylizacji oraz czas potrzebny na realizację.",
        ),
        "entry": "Podczas praktyk ćwicz konsultację, organizację stanowiska i bezpieczną pracę. Portfolio uzupełnia pokaz umiejętności, o który może poprosić salon podczas rekrutacji.",
        "source_label": "O zawodzie w Wojewódzkim Urzędzie Pracy",
        "source": "https://wuplodz.praca.gov.pl/ulotki-statystyki/-/asset_publisher/Q37UqkSUK3Xq/content/15427357-technik-uslug-fryzjerskich",
        "gallery": "page-262",
        "route": "/ZSP6/szkola/kierunki/fryzjerstwo/",
        "bridge_title": "Zachowaj efekt swojej pracy",
        "bridge": "Konkursowa stylizacja i ćwiczenie w pracowni mogą być początkiem portfolio. Pokaż różne techniki, precyzję wykonania i własny pomysł na fryzurę.",
        "bridge_points": ("Fotografuj fryzurę z kilku stron", "Opisz technikę oraz czas wykonania", "Do publikacji wybieraj materiały z potrzebnymi zgodami"),
    },
}
_GALLERIES = {data["gallery"]: key for key, data in _COURSES.items()}


def _text(value):
    return escape(value, quote=True)


def _section(data, gallery=False):
    if gallery:
        points = "".join(f"<li>{_text(item)}</li>" for item in data["bridge_points"])
        return f'''
<section class="career-paths career-bridge" id="od-pracy-do-portfolio" data-career-paths="gallery" aria-labelledby="career-title">
  <div class="career-wrap career-bridge-grid">
    <div><p class="career-kicker">{icon(data["icon"])} Od pracy do portfolio</p>
      <h2 id="career-title">{_text(data["bridge_title"])}</h2>
      <p>{_text(data["bridge"])}</p>
    </div>
    <div class="career-bridge-next"><ul>{points}</ul>
      <a class="career-link" href="{_text(data["route"])}#po-szkole">Zobacz, co możesz robić po tym kierunku {icon("work")}</a>
    </div>
  </div>
</section>
'''
    roles = "".join(
        f'<article class="career-role"><h3>{_text(title)}</h3><p>{_text(body)}</p></article>'
        for title, body in data["roles"]
    )
    portfolio = "".join(f"<li>{_text(item)}</li>" for item in data["portfolio"])
    return f'''
<section class="career-paths career-offer" id="po-szkole" data-career-paths="offer" aria-labelledby="career-title">
  <div class="career-wrap">
    <header class="career-heading">
      <div><p class="career-kicker">{icon(data["icon"])} Po szkole</p><h2 id="career-title">{_text(data["title"])}</h2></div>
      <p>{_text(data["intro"])}</p>
    </header>
    <div class="career-grid">
      <div class="career-roles" aria-label="Przykładowe miejsca pracy i zadania">{roles}</div>
      <aside class="career-portfolio" aria-labelledby="career-portfolio-title">
        <p class="career-kicker">{icon("education")} Twoje portfolio</p>
        <h3 id="career-portfolio-title">{_text(data["portfolio_title"])}</h3>
        <ul>{portfolio}</ul>
        <div class="career-entry"><h4>Od czego zacząć</h4><p>{_text(data["entry"])}</p></div>
      </aside>
    </div>
    <p class="career-source">Poznaj zakres kształcenia: <a href="{_text(data["source"])}">{_text(data["source_label"])}</a>.</p>
  </div>
</section>
'''


def add_career_paths(key, markup):
    """Add the relevant career or portfolio section to one complete main.

    Known galleries retain their role as reports, linking to the full career
    section in the corresponding offer. All other records are byte unchanged.
    """
    if key not in _COURSES and key not in _GALLERIES:
        return markup
    if not isinstance(markup, str):
        raise TypeError("Career paths expects main HTML")
    if re.search(r'\bdata-career-paths=["\'](?:offer|gallery)["\']', markup):
        return markup
    if len(re.findall(r"<main\b", markup)) != 1 or markup.count("</main>") != 1:
        raise ValueError("Career paths expects one complete main")
    if re.search(r'\bid=["\'](?:po-szkole|od-pracy-do-portfolio|career-title|career-portfolio-title)["\']', markup):
        raise ValueError("An existing career section needs editorial integration")
    # All eight audited sources end with a school/course invitation. Insert
    # before it, preserving the original invitation and its working links.
    invites = list(re.finditer(r'<section\b(?=[^>]*\bclass="[^"]*\bband\b)[^>]*>', markup))
    if not invites:
        raise ValueError("The source needs its existing final invitation section")
    data = _COURSES[_GALLERIES.get(key, key)]
    at = invites[-1].start()
    return markup[:at] + _section(data, key in _GALLERIES) + markup[at:]


CSS = r"""
.career-paths {
  --career-ink: #202821;
  --career-paper: #f7f5ef;
  --career-accent: #e76415;
  color: var(--career-ink);
  background: var(--career-paper);
  padding-block: clamp(2.5rem, 6vw, 5rem);
  border-top: 1px solid #d5d9cd;
  scroll-margin-top: 2rem;
}
.career-paths *, .career-paths *::before, .career-paths *::after { box-sizing: border-box; }
.career-paths .career-wrap { width: min(1120px, calc(100% - 40px)); margin-inline: auto; }
.career-paths .career-heading { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem 4rem; align-items: end; margin-bottom: 2.5rem; }
.career-paths .career-heading > *, .career-paths .career-grid > *, .career-paths .career-bridge-grid > * { min-width: 0; }
.career-paths .career-kicker { display: flex; gap: .65rem; align-items: center; margin: 0 0 .85rem; font-size: .9375rem; font-weight: 700; }
.career-paths .school-icon { flex: 0 0 1.5rem; width: 1.5rem; height: 1.5rem; }
.career-paths h2 { margin: 0; max-width: 18ch; font: 500 clamp(2rem, 4vw, 3.2rem)/1.08 Georgia, serif; text-wrap: balance; }
.career-paths p { margin: 0; font-size: 1rem; line-height: 1.7; }
.career-paths .career-grid { display: grid; grid-template-columns: 1.12fr 1fr; gap: clamp(1.5rem, 4vw, 3.5rem); }
.career-paths .career-role { padding: 1.35rem 0; border-top: 1px solid #c6ccbd; }
.career-paths .career-role:first-child { padding-top: 0; border-top: 0; }
.career-paths .career-role:last-child { padding-bottom: 0; }
.career-paths .career-role h3 { margin: 0 0 .6rem; font: 600 1.4rem/1.25 Georgia, serif; }
.career-paths .career-portfolio { padding: clamp(1.3rem, 3vw, 2rem); background: #e8edde; border-top: 4px solid var(--career-accent); }
.career-paths .career-portfolio h3 { margin: 0 0 1.1rem; font: 500 1.65rem/1.2 Georgia, serif; }
.career-paths ul { margin: 0; padding-left: 1.2em; font-size: 1rem; line-height: 1.65; }
.career-paths li { padding-left: .2em; margin: 0 0 .7rem; }
.career-paths li::marker { color: #8b3c10; }
.career-paths .career-entry { margin-top: 1.35rem; padding-top: 1.15rem; border-top: 1px solid #b6c1a8; }
.career-paths .career-entry h4 { margin: 0 0 .45rem; font: 700 1rem/1.35 Arial, sans-serif; }
.career-paths .career-source { margin-top: 1.8rem; font-size: .9375rem; }
.career-paths a { color: inherit; text-decoration: underline; text-underline-offset: .2em; text-decoration-thickness: 1px; overflow-wrap: anywhere; }
.career-paths a:hover { text-decoration-thickness: 2px; }
.career-paths a:focus-visible { outline: 3px solid #a84208; outline-offset: 4px; }
.career-paths .career-source a { display: inline-block; padding-block: .7rem; }
.career-paths .career-bridge-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem 4rem; }
.career-paths .career-bridge-grid h2 { margin-bottom: 1.2rem; }
.career-paths .career-bridge-next { border-left: 3px solid var(--career-accent); padding: .25rem 0 .25rem 1.8rem; align-self: center; }
.career-paths .career-link { display: inline-flex; gap: .75rem; align-items: center; min-height: 44px; margin-top: .7rem; padding-block: .6rem; font-size: 1rem; font-weight: 700; line-height: 1.5; }
@media (max-width: 760px) {
  .career-paths .career-heading, .career-paths .career-grid, .career-paths .career-bridge-grid { grid-template-columns: 1fr; gap: 1.5rem; }
  .career-paths .career-heading { margin-bottom: 2rem; }
  .career-paths h2 { max-width: 22ch; }
  .career-paths .career-bridge-next { padding-left: 1.2rem; }
}
@media (forced-colors: active) {
  .career-paths, .career-paths .career-portfolio { border-color: CanvasText; }
}
"""
