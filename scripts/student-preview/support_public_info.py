"""Public information without clinical directories or named staff/cohort rosters.

Apply after redact_support where applicable, to the original reviewed content.
School consultation tables and educational event topics remain intact. This
module contains only public role/subject labels, never source personal values.
"""

from html import escape, unescape
import re
from urllib.parse import parse_qs, urlsplit

from support_content import _Tree, _text, _inside, _omit, _one, _link


KEYS = {"page-297", "page-316", "page-295", "page-3458"}
SUBJECTS = (
    "język polski", "język angielski", "język niemiecki", "matematyka", "informatyka",
    "biologia", "edukacja zdrowotna", "fizyka", "chemia", "geografia", "historia sztuki",
    "historia", "wiedza o społeczeństwie", "edukacja obywatelska", "muzyka", "religia",
    "wychowanie fizyczne", "edukacja dla bezpieczeństwa", "zajęcia rewalidacyjne",
    "rysunek i malarstwo", "rzeźba", "podstawy projektowania", "podstawy fotografii i filmu",
    "projektowanie graficzne", "projektowanie przestrzeni", "plastyka", "social media",
    "zajęcia kosmetyczne", "praktyczne przedmioty fryzjerskie", "biznes i zarządzanie",
    "podstawy przedsiębiorczości", "doradztwo zawodowe", "WOS",
    "technik fotografii i multimediów", "technik grafiki i poligrafii cyfrowej",
    "technik usług fryzjerskich",
)
ROLES = (
    ("wicedyrektor", "Wicedyrektor"), ("dyrektor", "Dyrektor"),
    ("pedagog szkolny", "Pedagog szkolny"), ("psycholog szkolny", "Psycholog szkolny"),
    ("bibliotekarz", "Bibliotekarz"),
)
ADMIN_ROLES = (
    ("główna księgowa", "Główna księgowa"), ("księgowa", "Księgowość"),
    ("sekretarz szkoły", "Sekretarz szkoły"), ("sekretarz", "Sekretariat"),
    ("starszy referent", "Starszy referent"), ("samodzielny referent", "Samodzielny referent"),
    ("referent", "Referent"), ("pracownik biurowy", "Pracownik biurowy"),
    ("kierownik gospodarczy", "Kierownik gospodarczy"), ("specjalista", "Specjalista"),
)

# These are public article titles and neutral accounts of school activities,
# not an index of the personal or clinical information removed from the source.
ARCHIVE_NOTES = {
    "page-297": {
        "Zdrowie psychiczne": "Archiwalny materiał poświęcony dbaniu o dobre samopoczucie i szukaniu wsparcia.",
        "Przemoc w rodzinie": "Archiwalny materiał dotyczący bezpieczeństwa i możliwości uzyskania wsparcia. Jeśli potrzebujesz pomocy, możesz porozmawiać z pedagogiem lub psychologiem w szkole.",
        "Czym jest samoocena i jak podnieść poczucie własnej wartości?": "Archiwalny materiał o samoocenie i poczuciu własnej wartości. Temat możesz omówić podczas rozmowy ze szkolnym pedagogiem lub psychologiem.",
        "Radzenie sobie z krytyką": "Archiwalny materiał poświęcony rozmowie, krytyce i relacjom z innymi. Szkolny pedagog lub psycholog może pomóc w omówieniu trudnej sytuacji.",
    },
    "page-316": {
        "Dzień Empatii": "Dzień Empatii przypomina o uważności na innych, życzliwości i wzajemnym zrozumieniu.",
        "Dzień Zdrowia Psychicznego – 2024": "Społeczność szkoły zaproszono do losowania karteczek z pozytywnymi cytatami, sentencjami i afirmacjami. Na drzwiach sal zawieszono motywujące myśli. Uczniowie mogli również obejrzeć film i zapoznać się z gazetką tematyczną.",
        "Dzień Zdrowia Psychicznego – 2023": "W ramach obchodów na szkolnym korytarzu wyeksponowano plakaty tematyczne. Uczniowie wykorzystali umiejętności zawodowe, przygotowując sesję fotograficzną „Kolory emocji”, plakaty oraz rysunki.",
        "Dzień Zdrowia Psychicznego": "Archiwalny materiał związany z Dniem Zdrowia Psychicznego i znaczeniem rozmowy o dobrym samopoczuciu oraz wsparciu.",
        "Kilka rad na stres maturalny": "Archiwalny materiał o przygotowaniu do matury i radzeniu sobie z napięciem przed egzaminem. O swoich potrzebach możesz porozmawiać ze szkolnym psychologiem lub pedagogiem.",
        "DZIEŃ POZYTYWNEGO MYŚLENIA": "Archiwalny materiał związany z Dniem Pozytywnego Myślenia, życzliwością wobec siebie i dobrym samopoczuciem.",
    },
}
CALENDAR_DATE = re.compile(
    r"\b\d{1,2}\s+(?:stycznia|lutego|marca|kwietnia|maja|czerwca|lipca|sierpnia|"
    r"września|października|listopada|grudnia)(?:\s+20\d{2})?", re.I)


def _archive_content(tree, article, key, contact):
    summary = _one([n for n in tree.descendants(article) if n.tag == "summary"],
                   f"{key}: review changed archive heading")
    title = _text(tree, summary)
    value = _text(tree, article)
    dates = list(dict.fromkeys(CALENDAR_DATE.findall(value)))
    summary_html = tree.markup[summary.start:summary.end]
    if key == "page-297" and "Wyprawka szkolna" in title:
        year = re.search(r"\b20\d{2}/20\d{2}\b", value)
        suffix = " — " + year[0] if year else ""
        summary_html = '<summary>Program „Wyprawka szkolna”' + escape(suffix) + '</summary>'
        note = 'Archiwalna informacja o programie wsparcia uczniów' + (
            ' w roku szkolnym ' + year[0] if year else '') + (
            '. O dostępne formy wsparcia i aktualne informacje o programie możesz zapytać pedagoga szkolnego.')
    else:
        note = ARCHIVE_NOTES[key].get(title)
        if note is None:
            raise ValueError(f"{key}: review an unrecognised support archive article")
    date_note = ('<p class="archive-note">Data wskazana w materiale archiwalnym: '
                 + escape(' · '.join(dates)) + '.</p>') if dates else ''
    return (summary_html + '<div class="source-text reading">' + date_note
            + '<p>' + escape(note) + '</p><p>'
            + _link(contact, "Kontakt ze szkołą w sprawie wsparcia") + '</p></div>')


def _section(tree, ident, key):
    return _one([n for n in tree.nodes if n.tag == "section" and n.attrs.get("id") == ident],
                f"{key}: review changed information section {ident}")


def _list(labels):
    return '<ul class="list">' + "".join("<li>" + escape(label) + "</li>" for label in labels) + "</ul>"


def _labels(value, choices):
    return [label for needle, label in choices if re.search(r"\b" + re.escape(needle) + r"\b", value, re.I)]


def redact_support_public_info(key, markup, url_for):
    """Return public information for 297/316/295/3458, after narrow redaction.

    Existing IDs remain. No school schedule row is changed. Old-source links for
    these four records are removed so the restricted detail is not reintroduced.
    """
    if key not in KEYS:
        return markup
    tree = _Tree(markup)
    version = "2" if key in {"page-297", "page-316"} else "1"
    if any(n.attrs.get("data-public-support-info") == version for n in tree.nodes):
        return markup
    contact = url_for("page-318")
    patches = []
    if key in {"page-297", "page-316"}:
        places = _section(tree, "placowki", key)
        info = ('<h2>Informacje o wsparciu</h2><p data-public-support-info="2">'
                'Jeśli potrzebujesz wsparcia lub informacji o dostępnej pomocy, '
                'porozmawiaj ze szkolnym pedagogiem albo psychologiem. '
                'Godziny konsultacji znajdziesz na tej stronie.</p><p>'
                '<a href="#godziny">Sprawdź godziny konsultacji</a> · '
                + _link(contact, "Skontaktuj się ze szkołą") + '</p>')
        patches.append(_inside(tree, places, info))
        articles = [n for n in tree.nodes if n.tag == "details"]
        if len(articles) != (5 if key == "page-297" else 6):
            raise ValueError(f"{key}: review changed support archive structure")
        for article in articles:
            patches.append(_inside(tree, article, _archive_content(tree, article, key, contact)))
        if key == "page-297":
            telephone = _section(tree, "telefon", key)
            patches.append(_inside(tree, telephone,
                '<h2>Kontakt w sprawie wsparcia</h2><p>Jeśli chcesz porozmawiać o swojej '
                'sytuacji, zwróć się do szkolnego pedagoga lub psychologa.</p><p>'
                '<a href="#godziny">Godziny konsultacji w szkole</a> · '
                + _link(contact, "Skontaktuj się ze szkołą") + '</p>'))
        materials = _one([n for n in tree.nodes if n.tag == "section" and any(
            c.tag == "h2" and _text(tree, c) == "Materiały informacyjne"
            for c in tree.descendants(n))], f"{key}: review changed materials section")
        patches.append(_inside(tree, materials,
            '<h2>Materiały informacyjne</h2><p>O materiały związane ze szkolnym wsparciem '
            'możesz zapytać pedagoga lub psychologa.</p><p>'
            + _link(contact, "Zapytaj szkołę o materiały") + '</p>'))
    elif key == "page-295":
        teaching = _section(tree, "s0", key)
        value = _text(tree, teaching)
        roles = _labels(value, ROLES)
        subjects = [subject for subject in SUBJECTS if re.search(
            r"\b" + re.escape(subject) + r"\b", value, re.I)]
        if "biologia" not in subjects or not roles:
            raise ValueError(f"{key}: review changed public staff roles and subjects")
        body = ('<h2>Rada pedagogiczna</h2><p data-public-support-info="1">'
                'Szkołę tworzą nauczyciele, dyrekcja oraz osoby pełniące funkcje wspierające. '
                'Poznaj funkcje pełnione w szkole oraz nauczane przedmioty.</p>'
                '<h3>Funkcje w szkole</h3>' + _list(roles)
                + '<h3>Przedmioty i obszary kształcenia</h3>' + _list(subjects)
                + '<p>' + _link(contact, "Kontakt w sprawie nauczycieli i zajęć") + '</p>')
        patches.append(_inside(tree, teaching, body))
        administration = _section(tree, "s1", key)
        roles = _labels(_text(tree, administration), ADMIN_ROLES)
        body = '<h2>Administracja</h2>' + _list(roles) if roles else '<h2>Administracja</h2>'
        body += '<p>W sprawach administracyjnych skontaktuj się ze szkołą.</p><p>' + _link(contact) + '</p>'
        patches.append(_inside(tree, administration, body))
        service = _section(tree, "s2", key)
        patches.append(_inside(tree, service, '<h2>Obsługa</h2><p>Pracownicy obsługi wspierają '
            'codzienne funkcjonowanie szkoły. Sprawy organizacyjne możesz zgłosić przez sekretariat.</p><p>'
            + _link(contact) + '</p>'))
    else:
        for ident, school in (("s0", "Liceum Sztuk Plastycznych"), ("s1", "Technikum nr 5")):
            section = _section(tree, ident, key)
            body = ('<h2>' + school + '</h2><p data-public-support-info="1">'
                    'W sprawach wychowawstwa i kontaktu z wychowawcą skontaktuj się ze szkołą. '
                    'Sekretariat pomoże skierować sprawę do właściwej osoby.</p><p>'
                    + _link(contact, "Kontakt ze szkołą w sprawie wychowawstwa") + '</p>')
            patches.append(_inside(tree, section, body))
    for node in tree.nodes:
        if node.tag != "a" or any(start <= node.start and node.end <= end for start, end, _ in patches):
            continue
        parsed = urlsplit(node.attrs.get("href", ""))
        if (parsed.hostname in {"zsp6tom.pl", "www.zsp6tom.pl"} and parsed.path in {"", "/"}
                and parse_qs(parsed.query).get("page_id") == [key.split("-")[1]]):
            patches.append(_omit(tree, node))
    for start, end, replacement in sorted(patches, reverse=True):
        markup = markup[:start] + replacement + markup[end:]
    result = _Tree(markup)
    if not {n.attrs["id"] for n in tree.nodes if "id" in n.attrs}.issubset(
            {n.attrs["id"] for n in result.nodes if "id" in n.attrs}):
        raise ValueError(f"{key}: public information lost an anchor")
    if key in {"page-297", "page-316"}:
        original_hours = _section(tree, "godziny", key)
        final_hours = _section(result, "godziny", key)
        original_tables = [tree.markup[n.start:n.end] for n in tree.descendants(original_hours) if n.tag == "table"]
        final_tables = [markup[n.start:n.end] for n in result.descendants(final_hours) if n.tag == "table"]
        if len(original_tables) != 1 or original_tables != final_tables:
            raise ValueError(f"{key}: school consultation hours must remain unchanged")
        outside_hours = markup[:final_hours.start] + markup[final_hours.end:]
        outside_text = unescape(re.sub(r"<[^>]*>", " ", outside_hours))
        if re.search(r"\b\d{1,2}[.:]\d{2}\b", outside_text):
            raise ValueError(f"{key}: review a time outside the school consultation table")
    return markup
