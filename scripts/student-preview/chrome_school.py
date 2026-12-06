"""Shared, progressively enhanced navigation for the public school preview.

The caller supplies page-relative URLs and loads navigation.css/navigation.js.
The enclosing document must provide a focusable main landmark with id=school-main.
No route, approval state or publication operation is managed by this module.
"""

from html import escape
from typing import Callable
from urllib.parse import urlsplit

from school_help import FAQ_ANCHOR
from school_shortcuts import SOCIAL_PROFILES, social_mark
from support_schedule import KEY as SUPPORT, TITLE as HUB_TITLE

URLFor = Callable[[str], str]

TITLES = {
    "page-13211": "Strona główna",
    "post-23120": "Aktualności",
    "page-2537": "Rekrutacja",
    "page-3467": "Plastyk — Liceum Sztuk Plastycznych",
    "page-3520": "Technik grafiki i poligrafii cyfrowej",
    "page-23259": "Technik fotografii i multimediów",
    "page-23255": "Technik usług fryzjerskich",
    "page-256": "Galeria LSP",
    "page-258": "Galeria grafiki",
    "page-260": "Galeria fotografii",
    "page-262": "Galeria fryzjerstwa",
    "page-3042": "Dla uczniów",
    "page-2906": "Dla rodziców",
    "page-2889": "Dla maturzystów",
    "page-2775": "Biblioteka",
    "page-306": "Samorząd uczniowski",
    "page-297": "Pedagog szkolny",
    "page-316": "Psycholog szkolny",
    "page-304": "Doradca zawodowy",
    "post-351": "Uroczystości",
    "post-2504": "Kultura",
    "post-492": "Sport",
    "post-494": "Konkursy",
    "post-705": "Wycieczki",
    "post-2524": "Rozwój zawodowy",
    "post-689": "Ekologia",
    "post-695": "Wolontariat",
    "post-2396": "Zdrowie",
    "post-2496": "PCK, HDK i TPD",
    "post-3463": "Promocja szkoły",
    "page-291": "Dyrekcja",
    "page-295": "Grono pedagogiczne",
    "page-3458": "Wychowawcy",
    "page-308": "Patron",
    "page-2803": "Prasa o nas",
    "page-503": "Srebrna tarcza — historia wyróżnienia",
    "page-498": "Projekty unijne",
    "page-1749": "Fundusze Europejskie",
    "page-3052": "Ekopracownia",
    "post-3078": "Narodowy Program Rozwoju Czytelnictwa",
    "page-318": "Kontakt i dojazd",
    "page-226": "Deklaracja dostępności",
    "page-25858": "Informacja administratora",
}

# Each page belongs to exactly one site-map group. Navigation keeps the same roles.
MENU_GROUPS = (
    ("kierunki", "Kierunki", (
        ("Oferta nauki", ("page-2537", "page-3467", "page-3520", "page-23259", "page-23255")),
        ("Pracownie i galerie", ("page-256", "page-258", "page-260", "page-262")),
    )),
    ("uczen", "Dla uczniów i rodziców", (
        ("Sprawy szkolne", ("page-3042", "page-2906", "page-2889", "page-2775", "page-306")),
        ("Wsparcie", ("page-297", "page-316", "page-304")),
    )),
    ("zycie", "Życie szkoły", (
        ("Wydarzenia i rozwój", ("post-351", "post-2504", "post-492", "post-494", "post-705", "post-2524")),
        ("Wspólne działania", ("post-689", "post-695", "post-2396", "post-2496", "post-3463")),
    )),
    ("szkola", "O szkole", (
        ("Ludzie", ("page-291", "page-295", "page-3458")),
        ("Nasza szkoła", ("page-308", "page-2803", "page-503")),
    )),
    ("projekty", "Projekty", (
        ("Programy i inicjatywy", ("page-498", "page-1749", "page-3052", "post-3078")),
    )),
)

SITEMAP_GROUPS = (
    ("Najważniejsze informacje", ("page-13211", "post-23120", "page-318", "page-226", "page-25858")),
    *((label, tuple(key for _, keys in sections for key in keys)) for _, label, sections in MENU_GROUPS),
)
_listed_keys = [key for _, keys in SITEMAP_GROUPS for key in keys]
if len(_listed_keys) != 43 or len(set(_listed_keys)) != 43 or set(_listed_keys) != set(TITLES):
    raise RuntimeError("School navigation must cover each of the 43 records once")


def _relative_href(value: str) -> str:
    """Accept only internal relative/root-relative URLs, then escape the attribute."""
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError("An internal URL must be a non-empty relative path")
    if "\\" in value or any(ord(char) < 32 for char in value):
        raise ValueError("Invalid characters in an internal URL")
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc or value.startswith("//"):
        raise ValueError("Internal navigation requires relative URLs")
    return escape(value, quote=True)


def _review_href(value: str) -> str:
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError("Invalid review URL")
    if "\\" in value or any(ord(char) < 32 for char in value):
        raise ValueError("Invalid review URL")
    parsed = urlsplit(value)
    if not parsed.scheme and not parsed.netloc:
        return _relative_href(value)
    if (parsed.scheme != "https" or parsed.hostname not in {"github.com", "dobrestronynl-hub.github.io"}
            or parsed.username or parsed.password or parsed.port not in {None, 443}):
        raise ValueError("Review URLs must use the project's trusted HTTPS hosts")
    return escape(value, quote=True)


def _link(destination: str, current: str, url_for: URLFor, label: str | None = None) -> str:
    active = ' aria-current="page"' if destination == current else ""
    return f'<a href="{_relative_href(url_for(destination))}"{active}>{escape(label or TITLES[destination])}</a>'


def _check_key(key: str) -> None:
    if key not in TITLES and key not in {"galeria-prac", SUPPORT}:
        raise ValueError(f"Unknown school page key: {key!r}")


def social_topbar(url_for: URLFor, asset_url: URLFor) -> str:
    profiles = "".join(
        f'<a data-social="{key}" href="{escape(address, quote=True)}" aria-label="{name}">'
        f'{social_mark(key, asset_url)}<span aria-hidden="true">{name}</span></a>'
        for key, name, address in SOCIAL_PROFILES
    )
    faq = _relative_href(url_for("page-13211") + "#" + FAQ_ANCHOR)
    return (f'<div class="school-topbar"><div class="school-wrap school-topbar-inner">'
            f'<a class="school-topbar-faq" href="{faq}"><b aria-hidden="true">?</b>FAQ'
            f'<span>Najczęstsze pytania</span></a>'
            f'<nav aria-label="Profile społecznościowe szkoły">{profiles}</nav></div></div>')


def header(key: str, url_for: URLFor, asset_url: URLFor, *, tools: str = "", coat_of_arms: str = "", bulletin: str = "") -> str:
    """Render school header, skip link and native disclosure menu groups."""
    _check_key(key)
    groups = []
    for group_id, label, sections in MENU_GROUPS:
        is_current = any(key in keys for _, keys in sections) or (key == SUPPORT and group_id == "uczen")
        group_class = "school-menu-group is-current-group" if is_current else "school-menu-group"
        current_hint = '<span class="school-sr-only"> — bieżący dział</span>' if is_current else ""
        panels = []
        for index, (section_label, destinations) in enumerate(sections):
            label_id = f"school-menu-{group_id}-{index}"
            links = "".join(f"<li>{_link(destination, key, url_for)}</li>" for destination in destinations)
            if group_id == "uczen" and section_label == "Wsparcie":
                links = f'<li>{_link(SUPPORT, key, url_for, HUB_TITLE)}</li>' + links
            panels.append(
                f'<div class="school-menu-column" role="group" aria-labelledby="{label_id}">'
                f'<p class="school-menu-label" id="{label_id}">{escape(section_label)}</p>'
                f'<ul>{links}</ul></div>'
            )
        groups.append(
            f'<li><details class="{group_class}">'
            f'<summary>{escape(label)}{current_hint}<span class="school-disclosure-icon" aria-hidden="true">+</span></summary>'
            f'<div class="school-dropdown">{"".join(panels)}</div></details></li>'
        )
    brand_current = ' aria-current="page"' if key == "page-13211" else ""
    return f'''<a class="school-skip" href="#school-main">Przejdź do treści</a>
{social_topbar(url_for, asset_url)}
{tools}
<header class="school-header">
  <div class="school-wrap school-brand-row">
    {coat_of_arms}
    <a class="school-logo" href="{_relative_href(url_for('page-13211'))}" aria-label="ZSP nr 6 — strona główna"{brand_current}><img src="{_relative_href(asset_url('logo.webp'))}" width="440" height="94" alt="Zespół Szkół Ponadpodstawowych nr 6 w Tomaszowie Mazowieckim"></a>
    <p class="school-motto">Atmosfera Rozwój Pasja</p>
    {bulletin}
    <button class="school-menu-toggle" type="button" aria-controls="school-navigation" aria-expanded="false" hidden><span>Menu</span><span class="school-toggle-symbol" aria-hidden="true">+</span></button>
  </div>
  <nav class="school-wrap school-navigation" id="school-navigation" aria-label="Menu główne">
    <ul class="school-navigation-list">
      <li class="school-nav-direct">{_link('post-23120', key, url_for)}</li>
      {''.join(groups)}
      <li class="school-nav-direct school-nav-contact">{_link('page-318', key, url_for, 'Kontakt')}</li>
    </ul>
  </nav>
</header>'''


FUNDING = (
    ("page-498", "program-regionalny.jpg", 201, 85, "Fundusze Europejskie. Program Regionalny", "Projekty regionalne"),
    ("page-1749", "wiedza-edukacja-rozwoj.png", 331, 152, "Fundusze Europejskie. Wiedza Edukacja Rozwój", "Praktyki zagraniczne"),
    ("page-3052", "fundusz-lodz.jpg", 400, 142, "Wojewódzki Fundusz Ochrony Środowiska i Gospodarki Wodnej w Łodzi", "Szkolna ekopracownia"),
    ("post-3078", "program-czytelnictwa.jpg", 200, 83, "Narodowy Program Rozwoju Czytelnictwa", "15 000 zł na zakup książek"),
)


def funding_links(url_for: URLFor, asset_url: URLFor) -> str:
    cards = []
    for key, image, width, height, alternative, label in FUNDING:
        cards.append(
            f'<li><a href="{_relative_href(url_for(key))}">'
            f'<img src="{_relative_href(asset_url(image))}" width="{width}" height="{height}" '
            f'loading="lazy" decoding="async" alt="{escape(alternative)}">'
            f'<span>{escape(label)}</span></a></li>'
        )
    return ('<section class="school-funding" aria-labelledby="school-funding-title">'
            '<div class="school-wrap"><h2 id="school-funding-title">Programy i dofinansowanie</h2>'
            '<ul>' + ''.join(cards) + '</ul></div></section>')


def footer(key: str, url_for: URLFor, review_url: str | None, issue_url: str | None, *, logo_url: str, extra_pages=(), bulletin: str = "", funding: str = "") -> str:
    """Render the school identity and the permanent page directory."""
    _check_key(key)
    menu = {name: sections for name, _, sections in MENU_GROUPS}
    gallery = ("galeria-prac",) if "galeria-prac" in extra_pages else ()
    support = (SUPPORT,) if SUPPORT in extra_pages else ()
    groups = (
        ("Najważniejsze informacje", SITEMAP_GROUPS[0][1]),
        ("Rekrutacja i kierunki", menu["kierunki"][0][1]),
        ("Galerie prac uczniów", gallery + menu["kierunki"][1][1]),
        ("Dla uczniów i rodziców", menu["uczen"][0][1]),
        ("Pomoc i doradztwo", support + menu["uczen"][1][1]),
        ("O szkole", SITEMAP_GROUPS[4][1]),
        ("Życie szkoły", SITEMAP_GROUPS[3][1]),
        ("Projekty i programy", SITEMAP_GROUPS[5][1]),
    )
    labels = {"galeria-prac": "Galeria prac uczniów", SUPPORT: HUB_TITLE,
              "page-3467": "Plastyk, Liceum Sztuk Plastycznych", "page-503": "Historia Srebrnej Tarczy"}
    sitemap = []
    for index, (label, destinations) in enumerate(groups):
        links = "".join(f"<li>{_link(destination, key, url_for, labels.get(destination))}</li>" for destination in destinations)
        sitemap.append(f'<section aria-labelledby="school-map-{index}"><h3 id="school-map-{index}">{escape(label)}</h3><ul>{links}</ul></section>')
    review = []
    if review_url:
        review.append(f'<a href="{_review_href(review_url)}">Stały link do tej wersji</a>')
    if issue_url:
        review.append(f'<a href="{_review_href(issue_url)}">Zgłoś uwagi lub akceptację</a>')
    review_markup = ('<div class="school-review"><span>Ocena projektu</span><nav aria-label="Recenzja tej strony">'
                     + "".join(review) + "</nav></div>") if review else ""
    return f'''<footer class="school-footer">
{funding}
  <div class="school-wrap">
    <div class="school-footer-intro">
      <div><a class="footer-school-logo" href="{_relative_href(url_for('page-13211'))}" aria-label="Strona główna ZSP nr 6"><img src="{_relative_href(logo_url)}" width="440" height="94" alt="Zespół Szkół Ponadpodstawowych nr 6 w Tomaszowie Mazowieckim"></a><p class="school-footer-name">ZSP nr 6 w Tomaszowie Mazowieckim</p><p class="school-footer-motto">Atmosfera Rozwój Pasja</p><address>ul. Strefowa 3 · 97-200 Tomaszów Mazowiecki</address></div>
      <nav class="school-footer-quick" aria-label="Przydatne informacje">{_link('page-318', key, url_for)}{_link('page-226', key, url_for)}{_link('page-25858', key, url_for)}{bulletin}</nav>
    </div>
    <div class="footer-directory" id="school-sitemap" tabindex="-1"><h2 id="footer-directory-title">Mapa strony</h2><nav class="school-map-grid" aria-labelledby="footer-directory-title">{''.join(sitemap)}</nav></div>
    {review_markup}
  </div>
</footer>'''
