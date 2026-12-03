"""Remove personal attribution from the current career and council archives.

API: redact_career_people(key, markup), after the existing participation/support
redactions and before editorial clean_html and the review signature. Input is
one complete main element. There is no I/O, publication or stored identity list.

Documented differences:
* page-304: rewrite twelve report paragraphs, including the invitation describing
  a course, and one private report title; remove an author credit. Preserve the
  nineteen details, dates, hours, learning topics, resources and document links.
* page-306: rewrite the two report paragraphs attributing school activities to
  named organisers. Keep all twenty two articles, headings, dates and activities.
* IDs and links are retained. Unknown structural changes stop the transformation
  rather than silently deleting new documents or additional content.
"""

from html import escape, unescape
import re

from support_content import _Tree


KEYS = {"page-304", "page-306"}
MARKER = 'data-career-people="1"'
_CAP = r"(?:[A-ZĄĆĘŁŃÓŚŹŻ]\.|[A-ZĄĆĘŁŃÓŚŹŻ][a-ząćęłńóśźż]+(?:[ -][A-ZĄĆĘŁŃÓŚŹŻ][a-ząćęłńóśźż]+)?)"
# Names are captured transiently from the supplied markup, never recorded here.
_PERSON = re.compile(
    r"(?:\b[Pp]ani(?:ą)?\s+|\b[Pp]an(?:em|a)?\s+|\bdr\s+(?:inż\.\s+)?|"
    r"\bmgr\s+|\bp\.\s*|pod opieką\s+|koordynowała\s+|[Tt]ekst:\s*|[Nn]auczyciel:\s*|"
    r"[Ss]potkanie z\s+)(?P<identity>" + _CAP + r"\s+" + _CAP + r")"
)
_SIGNATURE = re.compile(r"^\s*(?:Tekst|Nauczyciel)\s*:", re.I)


def _text(tree, node):
    return " ".join(tree.text(node).split())


def _only(nodes, label):
    if len(nodes) != 1:
        raise ValueError("Career privacy: expected one " + label)
    return nodes[0]


def _inner(tree, node, value):
    descendants = tree.descendants(node)
    if any(n.tag in {"a", "img", "table", "iframe", "form"} or "id" in n.attrs
           for n in descendants):
        raise ValueError("Career privacy: changed report contains a resource requiring review")
    if set(node.attrs) - {"class", "id"}:
        raise ValueError("Career privacy: review changed report attributes")
    closing = tree.markup.rfind("</", node.opening_end, node.end)
    if closing < node.opening_end:
        raise ValueError("Career privacy: malformed report element")
    return node.opening_end, closing, escape(value)


def _paragraphs(tree, block):
    return [n for n in tree.descendants(block) if n.tag == "p"
            and "archive-note" not in n.attrs.get("class", "").split()]


# Position is checked together with the existing topic and paragraph count.
# No personal name or initial is embedded in the selectors or replacement copy.
CAREER_REPORTS = (
    (1, "oferty", 1, 0,
     "Podczas spotkania informacyjnego przedstawiono ofertę edukacyjną uczelni w Piotrkowie Trybunalskim. Wykład o nowoczesnej logistyce poprowadził przedstawiciel uczelni."),
    (2, "program edukacyjny", 4, 2,
     "8 listopada 2024 roku odbyło się spotkanie z inspektorem pracy. Prelekcja dotyczyła podstaw prawa pracy. Po wykładzie można było uzyskać wyjaśnienia podczas indywidualnych rozmów."),
    (6, "doradcą zawodowym", 2, 0,
     "15 marca 2024 roku odbyło się spotkanie z doradcą zawodowym o rozpoczęciu pracy oraz znaczeniu kwalifikacji i kompetencji w rozwoju zawodowym."),
    (7, "bezpieczeństwa", 4, 2,
     "27 listopada 2023 roku odbyło się spotkanie edukacyjne z przedstawicielami Państwowej Inspekcji Pracy. Specjalistki omówiły prawa pracownicze, bezpieczeństwo i higienę pracy, zagrożenia zawodowe oraz prawną ochronę pracy młodych osób."),
    (8, "kariery", 3, 2,
     "Spotkanie z doradcą zawodowym zaplanowano na 23 października 2023 r., w godzinach od 9.00 do 10.30. Jest to termin archiwalny."),
    (9, "oferty edukacyjnej", 1, 0,
     "Podczas spotkania informacyjnego przedstawiono ofertę edukacyjną uczelni w Piotrkowie Trybunalskim. Przedstawiciel uczelni wygłosił wykład o nowoczesnej logistyce."),
    (13, "warsztaty z pup", 4, 1,
     "Warsztaty poprowadził doradca zawodowy z Powiatowego Urzędu Pracy w Tomaszowie Mazowieckim."),
    (14, "nowe media", 2, 0,
     "10 lutego odbyło się spotkanie prezentujące kierunek Nowe Media na Akademii Sztuk Pięknych w Łodzi. Omówiono połączenie sztuki z nowymi technologiami informatycznymi. Ofertę przedstawili pracownicy uczelni."),
    (15, "zus", 5, 0,
     "06.02.2023 r. odbyły się Lekcje z ZUS, projekt edukacyjny dla szkół ponadpodstawowych. Przedstawiciel instytucji omówił, czym są ubezpieczenia społeczne i co wynika z opłacania składek."),
    (16, "nowy kierunek", 2, 0,
     "Archiwalne zaproszenie dotyczy prezentacji kierunku Nowe Media na Akademii Sztuk Pięknych w Łodzi. Oferta łączy sztukę z technologiami informatycznymi. W opisie kształcenia wymieniono media cyfrowe, sztukę generatywną, instalacje interaktywne, videomapping oraz rozszerzoną i wirtualną rzeczywistość."),
    (17, "bezpieczeństwa", 5, 2,
     "3 lutego 2023 roku odbyło się spotkanie z przedstawicielami Państwowej Inspekcji Pracy. Specjalistki omówiły prawa pracownicze, bezpieczeństwo i higienę pracy, zagrożenia zawodowe oraz prawną ochronę pracy młodych osób."),
    (18, "spotkanie z", 1, 0,
     "Spotkanie z fotografem poświęcono fotografii mody, zainteresowaniom twórczym i warsztatowi pracy. Omówiono fotografię analogową oraz wykonywanie portretów aparatem wielkoformatowym z wykorzystaniem jednego negatywu. Była również okazja do rozmowy o własnych doświadczeniach fotograficznych."),
)


def redact_career_people(key, markup):
    """Return the narrowly redacted main for page-304/page-306; others unchanged."""
    if key not in KEYS:
        return markup
    tree = _Tree(markup)
    main = _only([n for n in tree.nodes if n.tag == "main"], "main element")
    if main.attrs.get("data-career-people") == "1":
        return markup
    original_ids = [n.attrs["id"] for n in tree.nodes if "id" in n.attrs]
    original_links = [n.attrs.get("href") for n in tree.nodes if n.tag == "a"]
    original_tables = [markup[n.start:n.end] for n in tree.nodes if n.tag == "table"]
    patches, edited = [], []
    if key == "page-304":
        reports = [n for n in tree.nodes if n.tag == "details"]
        if len(reports) != 19:
            raise ValueError("Career privacy: review the changed archive structure")
        for index, topic, expected, paragraph_index, copy in CAREER_REPORTS:
            report = reports[index]
            heading = _only([n for n in tree.descendants(report) if n.tag == "summary"], "report title")
            if topic not in _text(tree, heading).casefold():
                raise ValueError("Career privacy: review the changed archive ordering")
            paragraphs = _paragraphs(tree, report)
            if len(paragraphs) != expected:
                raise ValueError("Career privacy: review the changed report paragraphs")
            target = paragraphs[paragraph_index]
            patches.append(_inner(tree, target, copy))
            edited.append(target)
        title = _only([n for n in tree.descendants(reports[18]) if n.tag == "summary"], "photography title")
        patches.append(_inner(tree, title, "Spotkanie o warsztacie fotografa"))
        edited.append(title)
        credit = _paragraphs(tree, reports[15])[3]
        if not _SIGNATURE.search(_text(tree, credit)):
            raise ValueError("Career privacy: review changed author credit")
        # An empty credit adds no useful information. Keep a possible original ID.
        _inner(tree, credit, "")  # Refuse resources or nested anchors in a credit.
        anchor = ('<span id="' + escape(credit.attrs["id"], quote=True) + '"></span>'
                  if "id" in credit.attrs else '')
        patches.append((credit.start, credit.end, anchor))
        edited.append(credit)
    else:
        articles = [n for n in tree.nodes if n.tag == "article"]
        if len(articles) != 22:
            raise ValueError("Career privacy: review the changed council archive")
        rules = (
            (8, "andrzejki", "Uczniowie przygotowali andrzejkowe zabawy pod opieką nauczycieli. Poznawali tradycje związane z andrzejkowym wieczorem."),
            (17, "dobrych wiadomości", "Uczniowie otrzymywali karteczki z pozytywnymi wiadomościami. Przygotowano również dziesięć złotych biletów. Akcję koordynowano w szkole."),
        )
        for index, topic, copy in rules:
            article = articles[index]
            heading = _only([n for n in tree.descendants(article) if n.tag == "h3"], "council report title")
            if topic not in _text(tree, heading).casefold():
                raise ValueError("Career privacy: review the changed council report ordering")
            paragraph = _only(_paragraphs(tree, article), "council report paragraph")
            patches.append(_inner(tree, paragraph, copy))
            edited.append(paragraph)

    identities = {match["identity"].casefold() for node in edited
                  for match in _PERSON.finditer(_text(tree, node))}
    # Also capture a second named supervisor after the conjunction, only inside
    # the already selected supervision paragraph. Values remain in memory.
    for node in edited:
        value = _text(tree, node)
        if "pod opieką" in value:
            identities.update(m[1].casefold() for m in re.finditer(r"\bi\s+(" + _CAP + r"\s+" + _CAP + r")", value))
    opening = markup[main.start:main.opening_end]
    patches.append((main.start, main.opening_end, opening[:-1] + ' ' + MARKER + '>'))
    result = markup
    for start, end, replacement in sorted(patches, reverse=True):
        result = result[:start] + replacement + result[end:]
    final = _Tree(result)
    visible = " ".join(unescape(re.sub(r"<[^>]*>", " ", result)).split()).casefold()
    if any(identity in visible for identity in identities):
        raise ValueError("Career privacy: personal attribution remains; value omitted")
    if _PERSON.search(unescape(re.sub(r"<[^>]*>", " ", result))):
        raise ValueError("Career privacy: an additional personal context needs review; value omitted")
    if original_ids != [n.attrs["id"] for n in final.nodes if "id" in n.attrs]:
        raise ValueError("Career privacy: an original anchor was changed")
    if original_links != [n.attrs.get("href") for n in final.nodes if n.tag == "a"]:
        raise ValueError("Career privacy: an original resource link was changed")
    if original_tables != [result[n.start:n.end] for n in final.nodes if n.tag == "table"]:
        raise ValueError("Career privacy: a timetable was changed")
    return result
