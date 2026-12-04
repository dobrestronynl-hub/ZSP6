"""Anonymous staff directory for page-295.

API: add_staff(key, main_markup, url_for), CSS. No JavaScript or network access.
Read before editing: the public ZSP6 staff, leadership and class-tutor previews
on 4 December 2026. The reference https://sp9konin.edu.pl/o-szkole/grono-pedagogiczne/
informs the grouped directory layout only. No people, portraits, qualifications
or staff counts from that school are reused.

The current source has five school roles, 35 subject/education-area labels and
six administration roles. These are categories, not a count of staff. Every
source list item is retained once, without creating an imaginary staff member.
"""

from collections import Counter
from html import escape
from html.parser import HTMLParser
import re


_ROLES = {
    "Dyrektor": "page-291",
    "Wicedyrektor": "page-291",
    "Pedagog szkolny": "page-297",
    "Psycholog szkolny": "page-316",
    "Bibliotekarz": "page-2775",
}
_GROUPS = (
    ("staff-languages", "Języki", (
        "język polski", "język angielski", "język niemiecki",
    )),
    ("staff-science", "Przedmioty ścisłe i przyrodnicze", (
        "matematyka", "informatyka", "biologia", "fizyka", "chemia", "geografia",
    )),
    ("staff-humanities", "Humanistyka i społeczeństwo", (
        "historia", "wiedza o społeczeństwie", "edukacja obywatelska", "muzyka", "religia",
    )),
    ("staff-art", "Sztuka i projektowanie", (
        "historia sztuki", "rysunek i malarstwo", "rzeźba", "podstawy projektowania",
        "podstawy fotografii i filmu", "projektowanie graficzne", "projektowanie przestrzeni", "plastyka",
    )),
    ("staff-vocational", "Kształcenie zawodowe", (
        "social media", "zajęcia kosmetyczne", "praktyczne przedmioty fryzjerskie",
        "technik fotografii i multimediów", "technik grafiki i poligrafii cyfrowej", "technik usług fryzjerskich",
    )),
    ("staff-enterprise", "Przedsiębiorczość i doradztwo", (
        "biznes i zarządzanie", "podstawy przedsiębiorczości", "doradztwo zawodowe",
    )),
    ("staff-health", "Zdrowie, ruch i wsparcie", (
        "edukacja zdrowotna", "wychowanie fizyczne", "edukacja dla bezpieczeństwa", "zajęcia rewalidacyjne",
    )),
)
_ADMIN = (
    "Sekretarz szkoły", "Sekretariat", "Samodzielny referent", "Referent",
    "Pracownik biurowy", "Kierownik gospodarczy",
)


class _ListItems(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.items = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        if tag == "li":
            if self.current is not None:
                raise ValueError("A nested staff list needs editorial review")
            self.current = []

    def handle_data(self, data):
        if self.current is not None:
            self.current.append(data)

    def handle_endtag(self, tag):
        if tag == "li" and self.current is not None:
            self.items.append(re.sub(r"\s+", " ", "".join(self.current)).strip())
            self.current = None


def _items(markup):
    parser = _ListItems()
    parser.feed(markup)
    parser.close()
    return parser.items


def _e(value):
    return escape(str(value), quote=True)


def _link(url_for, key, label, css="staff-text-link"):
    href = str(url_for(key))
    if not href or re.match(r"\s*(?:javascript|data|vbscript):", href, re.I):
        raise ValueError("A staff link needs a safe school destination")
    return f'<a class="{css}" href="{_e(href)}">{_e(label)}</a>'


def _section(markup, section_id):
    matches = list(re.finditer(
        r'<section\b(?=[^>]*\bid=["\']' + re.escape(section_id) + r'["\'])[^>]*>.*?</section>',
        markup, re.S,
    ))
    if len(matches) != 1:
        raise ValueError("The staff source needs its original sections s0, s1 and s2")
    return matches[0]


def _source_contact(section):
    # Retain the original useful contact paragraph and its exact destination.
    contacts = re.findall(r'<p\b[^>]*>\s*<a\b[^>]*>.*?</a>\s*</p>', section, re.S)
    if len(contacts) != 1:
        raise ValueError("Each staff section needs its existing contact paragraph")
    return contacts[0]


def add_staff(key, markup, url_for):
    """Reorganize only page-295, keeping its anchors and complete anonymous lists.

    Unknown list content fails closed rather than copying newly added personal
    information into the public directory. Other keys return their exact input.
    """
    if key != "page-295":
        return markup
    if not isinstance(markup, str):
        raise TypeError("The staff directory expects main HTML")
    if 'data-staff-directory="true"' in markup:
        return markup
    if len(re.findall(r"<main\b", markup)) != 1 or markup.count("</main>") != 1:
        raise ValueError("The staff directory expects one complete main")

    source = {sid: _section(markup, sid) for sid in ("s0", "s1", "s2")}
    teaching_lists = re.findall(r'<ul\b[^>]*>.*?</ul>', source["s0"][0], re.S)
    if len(teaching_lists) != 2:
        raise ValueError("The staff source needs its roles and subjects lists")
    roles, subjects = (_items(value) for value in teaching_lists)
    expected_subjects = [subject for _, _, group in _GROUPS for subject in group]
    if Counter(roles) != Counter(_ROLES.keys()) or Counter(subjects) != Counter(expected_subjects):
        raise ValueError("The school roles or subject list changed and need editorial review")
    if Counter(_items(source["s1"][0])) != Counter(_ADMIN):
        raise ValueError("The administration list changed and needs editorial review")
    if _items(source["s2"][0]):
        raise ValueError("New service staff entries need an anonymous editorial version")
    if re.search(r'\bid=["\']staff-[^"\']+["\']', markup):
        raise ValueError("A staff directory anchor already exists")

    role_links = "".join(
        "<li>" + _link(url_for, _ROLES[role], role, "staff-role-link") + "</li>"
        for role in _ROLES
    )
    groups = "".join(
        f'<article class="staff-subject-group" aria-labelledby="{group_id}">'
        f'<h3 id="{group_id}">{_e(title)}</h3><ul>'
        + "".join(f'<li data-staff-subject>{_e(subject)}</li>' for subject in subjects_in_group)
        + "</ul></article>"
        for group_id, title, subjects_in_group in _GROUPS
    )
    teaching = f'''
<section class="wrap staff-section" id="s0" aria-labelledby="staff-teaching-title">
  <div class="staff-section-heading">
    <div><p class="staff-eyebrow">Nauczyciele i wsparcie</p><h2 id="staff-teaching-title">Grono pedagogiczne</h2></div>
    <p>Przedmioty i funkcje z wykazu szkoły. Wybierz dział, aby przejść do informacji o kontakcie i pomocy.</p>
  </div>
  <div class="staff-roles" aria-labelledby="staff-roles-title">
    <h3 id="staff-roles-title">Funkcje w szkole</h3>
    <ul class="staff-role-list">{role_links}</ul>
    <div class="staff-related">{_link(url_for, "page-3458", "Wychowawcy klas")}{_link(url_for, "page-304", "Doradztwo zawodowe")}</div>
  </div>
  <div class="staff-subject-heading"><h3 id="staff-subjects-title">Przedmioty i obszary kształcenia</h3></div>
  <div class="staff-subjects" aria-labelledby="staff-subjects-title">{groups}</div>
  <div class="staff-contact-line">{_source_contact(source["s0"][0])}</div>
</section>
'''
    admin = f'''
<section class="wrap staff-section staff-administration" id="s1" aria-labelledby="staff-administration-title">
  <div class="staff-section-heading"><div><p class="staff-eyebrow">Organizacja szkoły</p><h2 id="staff-administration-title">Administracja</h2></div>
    <p>W sprawach administracyjnych skontaktuj się ze szkołą.</p></div>
  <ul class="staff-admin-list">{"".join(f"<li>{_e(role)}</li>" for role in _ADMIN)}</ul>
  <div class="staff-contact-line">{_source_contact(source["s1"][0])}</div>
</section>
'''
    # Service staff source contains only a general description, so preserve it
    # instead of inventing named positions or a count of employees.
    service = source["s2"][0]
    service = re.sub(r'<section\b[^>]*>', '<section class="wrap staff-section staff-service" id="s2" aria-labelledby="staff-service-title">', service, count=1)
    service = service.replace("<h2>Obsługa</h2>", '<h2 id="staff-service-title">Obsługa</h2>', 1)

    intro_matches = list(re.finditer(r'<header\b[^>]*>.*?</header>', markup, re.S))
    if len(intro_matches) != 1 or "<h1>" not in intro_matches[0][0]:
        raise ValueError("The staff source needs its original page introduction")
    intro = f'''
<header class="wrap staff-intro">
  <div><p class="staff-eyebrow">Zespół ZSP6</p><h1>Grono pedagogiczne</h1>
    <p class="staff-lead">Nauczyciele, funkcje w szkole i obszary nauczania. Administrację oraz obsługę znajdziesz w osobnych częściach katalogu.</p></div>
  <div class="staff-intro-contact"><p>Chcesz skontaktować się ze szkołą?</p>{_link(url_for, "page-318", "Przejdź do kontaktu", "staff-primary-link")}</div>
</header>
'''
    replacements = [(source["s0"].start(), source["s0"].end(), teaching),
                    (source["s1"].start(), source["s1"].end(), admin),
                    (source["s2"].start(), source["s2"].end(), service),
                    (intro_matches[0].start(), intro_matches[0].end(), intro)]
    result = markup
    for start, end, value in sorted(replacements, reverse=True):
        result = result[:start] + value + result[end:]
    result = result.replace('href="#s0">Rada pedagogiczna</a>', 'href="#s0">Grono pedagogiczne</a>')
    result = re.sub(r'<main\b([^>]*)>', r'<main\1 data-staff-directory="true">', result, count=1)
    if Counter(_items(teaching)) != Counter(roles + subjects):
        raise ValueError("The complete original teaching catalogue must remain")
    return result


CSS = r"""
[data-staff-directory] { --staff-ink: #202821; --staff-paper: #f7f5ef; --staff-line: #c9d0c3; color: var(--staff-ink); }
[data-staff-directory] .staff-intro { display: grid; grid-template-columns: minmax(0, 1fr) minmax(210px, .35fr); gap: 2rem 4rem; align-items: end; padding-block: clamp(2rem, 5vw, 4rem); }
[data-staff-directory] .staff-eyebrow { margin: 0 0 .75rem; font-size: .875rem; line-height: 1.5; font-weight: 700; letter-spacing: .07em; text-transform: uppercase; }
[data-staff-directory] .staff-intro h1 { margin: 0 0 1.25rem; font: 500 clamp(2.4rem, 6vw, 5rem)/1.04 Georgia, serif; text-wrap: balance; }
[data-staff-directory] .staff-lead { max-width: 46rem; margin: 0; font-size: 1.125rem; line-height: 1.65; }
[data-staff-directory] .staff-intro-contact { padding-left: 1.5rem; border-left: 3px solid #e76415; }
[data-staff-directory] .staff-intro-contact p { margin: 0 0 .6rem; font-size: 1rem; line-height: 1.6; }
[data-staff-directory] a { text-underline-offset: .2em; }
[data-staff-directory] a:focus-visible { outline: 3px solid #a84208; outline-offset: 4px; }
[data-staff-directory] .staff-primary-link { display: inline-flex; align-items: center; min-height: 44px; padding-block: .6rem; font-size: 1rem; font-weight: 700; color: inherit; }
[data-staff-directory] .section-nav { background: #e8edde; border-block: 1px solid var(--staff-line); }
[data-staff-directory] .section-nav a { min-height: 44px; display: flex; align-items: center; font-size: 1rem; }
[data-staff-directory] .staff-section { padding-block: clamp(2.25rem, 5vw, 4rem); scroll-margin-top: 1rem; }
[data-staff-directory] .staff-section-heading { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem 4rem; align-items: end; margin-bottom: 2rem; }
[data-staff-directory] .staff-section h2 { font: 500 clamp(1.9rem, 3.5vw, 2.8rem)/1.15 Georgia, serif; margin: 0; }
[data-staff-directory] .staff-section-heading > p { margin: 0; font-size: 1rem; line-height: 1.65; max-width: 44rem; }
[data-staff-directory] .staff-roles { padding: clamp(1.2rem, 3vw, 2rem); background: #202821; color: #fff; }
[data-staff-directory] .staff-roles h3 { margin: 0 0 1.25rem; font: 500 1.5rem/1.3 Georgia, serif; color: inherit; }
[data-staff-directory] .staff-role-list { list-style: none; display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: .75rem; padding: 0; margin: 0; }
[data-staff-directory] .staff-role-list li { margin: 0; min-width: 0; }
[data-staff-directory] .staff-role-link { display: flex; align-items: center; min-height: 64px; height: 100%; padding: .8rem 1rem; background: #f7f5ef; border-top: 3px solid #e76415; color: #202821; font-size: 1rem; font-weight: 650; line-height: 1.45; text-decoration: none; }
[data-staff-directory] .staff-role-link:hover { background: #fff; text-decoration: underline; }
[data-staff-directory] .staff-related { display: flex; flex-wrap: wrap; gap: .5rem 2rem; margin-top: 1rem; }
[data-staff-directory] .staff-text-link { display: inline-flex; align-items: center; min-height: 44px; padding-block: .5rem; font-size: 1rem; line-height: 1.5; color: inherit; }
[data-staff-directory] .staff-related a:focus-visible { outline-color: #fff; }
[data-staff-directory] .staff-subject-heading { margin: 2.5rem 0 1rem; }
[data-staff-directory] .staff-subject-heading > h3 { margin: 0; font-size: 1.125rem; line-height: 1.5; }
[data-staff-directory] .staff-subjects { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; }
[data-staff-directory] .staff-subject-group { padding: clamp(1.25rem, 3vw, 1.8rem); background: #fff; border: 1px solid var(--staff-line); border-top: 3px solid #7d8c71; min-width: 0; }
[data-staff-directory] .staff-subject-group h3 { margin: 0 0 1rem; max-width: 26ch; font: 500 1.5rem/1.25 Georgia, serif; }
[data-staff-directory] .staff-subject-group ul { list-style: none; margin: 0; padding: 0; }
[data-staff-directory] .staff-subject-group li { padding: .5rem 0; margin: 0; border-top: 1px solid #e2e6df; font-size: 1rem; line-height: 1.55; }
[data-staff-directory] .staff-subject-group li:first-child { border-top: 0; padding-top: 0; }
[data-staff-directory] .staff-subject-group:last-child { grid-column: 1 / -1; }
[data-staff-directory] .staff-subject-group:last-child ul { display: grid; grid-template-columns: 1fr 1fr; column-gap: 2rem; }
[data-staff-directory] .staff-subject-group:last-child li:nth-child(2) { border-top: 0; padding-top: 0; }
[data-staff-directory] .staff-contact-line { margin-top: 1.3rem; }
[data-staff-directory] .staff-contact-line p { margin: 0; }
[data-staff-directory] .staff-contact-line a, [data-staff-directory] .staff-service a { display: inline-flex; align-items: center; padding-block: .6rem; min-height: 44px; color: inherit; font-size: 1rem; line-height: 1.5; }
[data-staff-directory] .staff-administration { border-top: 2px solid #202821; }
[data-staff-directory] .staff-admin-list { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .75rem; list-style: none; margin: 0; padding: 0; }
[data-staff-directory] .staff-admin-list li { margin: 0; padding: 1rem; background: #e8edde; font-size: 1rem; line-height: 1.5; border-left: 3px solid #9aa88f; }
[data-staff-directory] .staff-service { border-top: 1px solid var(--staff-line); padding-top: 2rem; }
[data-staff-directory] .staff-service p { max-width: 48rem; font-size: 1rem; line-height: 1.7; margin-block: 1rem 0; }
@media (max-width: 1000px) {
  [data-staff-directory] .staff-role-list { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@media (max-width: 700px) {
  [data-staff-directory] .staff-intro, [data-staff-directory] .staff-section-heading, [data-staff-directory] .staff-subjects { grid-template-columns: 1fr; }
  [data-staff-directory] .staff-intro { gap: 1.4rem; }
  [data-staff-directory] .staff-intro h1 { font-size: clamp(2rem, 9.5vw, 3rem); }
  [data-staff-directory] .staff-intro-contact { padding-left: 1rem; }
  [data-staff-directory] .staff-role-list { grid-template-columns: 1fr 1fr; }
  [data-staff-directory] .staff-role-list li:last-child { grid-column: 1 / -1; }
  [data-staff-directory] .staff-role-link { padding: .75rem; }
  [data-staff-directory] .staff-admin-list { grid-template-columns: 1fr 1fr; }
  [data-staff-directory] .staff-subject-group:last-child ul { grid-template-columns: 1fr; }
  [data-staff-directory] .staff-subject-group:last-child li:nth-child(2) { border-top: 1px solid #e2e6df; padding-top: .5rem; }
}
@media (max-width: 360px) {
  [data-staff-directory] .staff-role-list, [data-staff-directory] .staff-admin-list { grid-template-columns: 1fr; }
  [data-staff-directory] .staff-role-link { min-height: 52px; }
}
"""
