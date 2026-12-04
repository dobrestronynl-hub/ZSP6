"""A separate, unassigned student gallery landing page.

API: render_gallery(url_for) returns only main#school-main; GALLERY_CSS is scoped
to that main. The caller supplies school chrome, metadata and review versioning.
Content is based on the redacted gallery views page-256, page-258, page-260 and
page-262. No photo, authorship, publication date or new WordPress ID is implied.
All reader-facing copy deliberately avoids hyphens and dash characters.
"""

from html import escape
from urllib.parse import urlsplit


_COLLECTIONS = (
    {
        "slug": "fotografia",
        "title": "Fotografia",
        "subject": "Portret bez twarzy",
        "brief": "Wybrana praca konkursowa pokazująca gest, detal lub otoczenie. Zachowaj oryginalny kadr pracy.",
        "size": "2400 × 1600 px · kadr poziomy",
        "description": "Jak opowiedzieć o człowieku bez pokazania twarzy? Taki temat podjęli uczniowie w konkursie fotograficznym. W dziale znajdziesz również opisy plenerów i ćwiczeń z kompozycji.",
        "key": "page-260",
        "fragment": "#portrait-title",
        "link": "Przejdź do fotografii",
    },
    {
        "slug": "plastyka",
        "title": "Plastyka",
        "subject": "Rysunek i forma",
        "brief": "Zdjęcie szkicu obok modelu przestrzennego lub fragmentu pracy malarskiej na jasnym tle.",
        "size": "2400 × 1600 px · kadr poziomy",
        "description": "Rysunek, malarstwo, projekty graficzne i przestrzenne. Poznaj ćwiczenia, dyplomy i wystawy Liceum Sztuk Plastycznych.",
        "key": "page-256",
        "fragment": "#wybrane",
        "link": "Przejdź do plastyki",
    },
    {
        "slug": "grafika",
        "title": "Grafika",
        "subject": "Litera i przedmiot",
        "brief": "Ćwiczenia kaligraficzne obok projektu opakowania lub nadruku. Pokaż detal oraz gotową formę.",
        "size": "2400 × 1600 px · kadr poziomy",
        "description": "Od kaligrafii i monogramów po opakowania, nadruki i modele 3D. Zobacz, jak graficzny pomysł staje się przedmiotem.",
        "key": "page-258",
        "fragment": "#wybrane",
        "link": "Przejdź do grafiki",
    },
    {
        "slug": "fryzjerstwo",
        "title": "Fryzjerstwo",
        "subject": "Fryzura i detal",
        "brief": "Detal uczniowskiej stylizacji na główce treningowej. Zadbaj o neutralne tło i czytelny kształt fryzury.",
        "size": "2400 × 1600 px · kadr poziomy",
        "description": "Zajęcia zawodowe, pokazy i konkursowe wyzwania. Poznaj pracę uczniów kierunku fryzjerskiego oraz relację z konkursu „Akcja Kreacja”.",
        "key": "page-262",
        "fragment": "#competition-title",
        "link": "Przejdź do fryzjerstwa",
    },
)


def _href(url_for, key, fragment):
    value = url_for(key)
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError("The gallery needs a non-empty internal destination")
    parsed = urlsplit(value)
    if (parsed.scheme or parsed.netloc or parsed.fragment or "\\" in value
            or any(ord(char) < 32 for char in value)):
        raise ValueError("The gallery needs an internal path without a fragment")
    return escape(value + fragment, quote=True)


def _collection(item, url_for, *, featured=False):
    slug = item["slug"]
    extra = " student-gallery-feature" if featured else ""
    return (f'<section class="student-gallery-collection{extra}" id="{slug}" '
            f'data-gallery-section="{slug}" aria-labelledby="gallery-{slug}-title">'
            f'<h2 id="gallery-{slug}-title">{escape(item["title"])}</h2>'
            f'<figure class="student-gallery-frame" data-gallery-placeholder="{slug}">'
            '<div class="student-gallery-space"><div class="student-gallery-frame-label">'
            '<strong>' + escape(item["subject"]) + '</strong>'
            '<p class="student-gallery-resolution">' + escape(item["size"]) + '</p></div></div>'
            '<figcaption><p class="student-gallery-brief">' + escape(item["brief"]) + '</p></figcaption></figure>'
            '<div class="student-gallery-context"><p>' + escape(item["description"]) + '</p>'
            '<a class="student-gallery-link" data-student-gallery-link="' + slug + '" href="'
            + _href(url_for, item["key"], item["fragment"]) + '">' + escape(item["link"])
            + '<span aria-hidden="true">↗</span></a></div></section>')


def render_gallery(url_for):
    """Render four honest photo briefs and four verified school destinations.

    Empty frames are HTML blocks with a topic and requested size, not images.
    Visible captions distinguish future images from existing reports.
    Every external-to-this-page school route is supplied by url_for.
    """
    jumps = ''.join('<a href="#' + item["slug"] + '">' + escape(item["title"]) + '</a>'
                    for item in _COLLECTIONS)
    feature = _collection(_COLLECTIONS[0], url_for, featured=True)
    remaining = ''.join(_collection(item, url_for) for item in _COLLECTIONS[1:])
    return ('''<main id="school-main" class="z6 student-gallery" tabindex="-1" data-student-gallery>
<header class="student-gallery-intro">
  <div class="student-gallery-heading"><h1>Galeria prac<br>uczniów</h1><p>Tutaj pojawią się prace wybrane przez szkołę.</p></div>
  <nav class="student-gallery-jump" data-gallery-jump aria-label="Pracownie w galerii">'''
            + jumps + '</nav></header><div class="student-gallery-content">' + feature
            + '<div class="student-gallery-grid">' + remaining + '</div>'
            + '<p class="student-gallery-note">Fotografie przygotuje szkolna klasa fotograficzna. '
              'Pokażemy materiały wybrane i zatwierdzone przez szkołę.</p></div></main>')


GALLERY_CSS = """
body { margin: 0; color: #202821; background: #f7f5ef; font: 1rem/1.65 Arial, Helvetica, sans-serif; }
.student-gallery { color: #202821; background: #f7f5ef; font-family: Arial, Helvetica, sans-serif; font-size: 1rem; line-height: 1.65; }
.student-gallery, .student-gallery * { box-sizing: border-box; }
.student-gallery .student-gallery-intro, .student-gallery .student-gallery-content { width: min(76rem, calc(100% - clamp(2rem, 8vw, 8rem))); margin-inline: auto; }
.student-gallery .student-gallery-intro { padding-top: 40px; padding-bottom: 30px; }
.student-gallery .student-gallery-heading { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); align-items: end; gap: 48px; }
.student-gallery h1 { margin: 0; font: 400 clamp(3rem, 5.7vw, 5.25rem)/1.01 Georgia, "Times New Roman", serif; letter-spacing: -.045em; }
.student-gallery .student-gallery-heading > p { max-width: 32ch; margin: 0 0 5px; font-size: 1.125rem; line-height: 1.65; }
.student-gallery .student-gallery-jump { display: flex; flex-wrap: wrap; gap: 0 36px; margin-top: 28px; padding-top: 6px; border-top: 1px solid #aeb8a4; }
.student-gallery .student-gallery-jump a { display: inline-flex; align-items: center; min-height: 44px; color: inherit; font-size: 1rem; text-decoration: underline; text-underline-offset: .3em; text-decoration-color: #e76415; }
.student-gallery .student-gallery-collection { min-width: 0; scroll-margin-top: 24px; }
.student-gallery .student-gallery-collection h2 { margin: 0 0 18px; font: 400 clamp(1.8rem, 2.8vw, 2.75rem)/1.15 Georgia, "Times New Roman", serif; letter-spacing: -.025em; }
.student-gallery .student-gallery-frame { display: block; min-width: 0; margin: 0; }
.student-gallery .student-gallery-space { display: flex; flex-direction: column; justify-content: flex-end; width: 100%; aspect-ratio: 3 / 2; padding: clamp(16px, 2vw, 28px); border: 1px solid #a1ab98; background: #e7ebdf; }
.student-gallery .student-gallery-frame-label { min-width: 0; }
.student-gallery .student-gallery-frame figcaption { padding-top: 17px; }
.student-gallery .student-gallery-frame strong { display: block; margin-bottom: 9px; font: 400 1.5rem/1.2 Georgia, "Times New Roman", serif; letter-spacing: -.015em; }
.student-gallery .student-gallery-frame p { margin: 0; }
.student-gallery .student-gallery-brief { color: #4a5444; font-size: .9375rem; line-height: 1.6; }
.student-gallery .student-gallery-frame .student-gallery-resolution { margin-top: 9px; color: #485241; font-size: .875rem; line-height: 1.5; font-variant-numeric: tabular-nums; }
.student-gallery .student-gallery-context { min-width: 0; margin-top: 24px; }
.student-gallery .student-gallery-context > p { margin: 0; font-size: 1rem; line-height: 1.7; }
.student-gallery .student-gallery-link { display: inline-flex; align-items: center; justify-content: space-between; gap: 14px; min-height: 48px; margin-top: 12px; color: #202821; font-size: .9375rem; font-weight: 650; text-decoration: underline; text-underline-offset: .25em; }
.student-gallery .student-gallery-link span { flex: 0 0 auto; }
.student-gallery a:hover { text-decoration-thickness: .14em; }
.student-gallery a:focus-visible { outline: 3px solid #202821; outline-offset: 4px; }
.student-gallery .student-gallery-feature { display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr); grid-template-rows: auto 1fr; gap: 0 clamp(30px, 5vw, 72px); padding-block: 4px 48px; border-bottom: 1px solid #aeb8a4; }
.student-gallery .student-gallery-feature h2 { grid-column: 2; grid-row: 1; align-self: end; margin-top: 25px; padding-top: 18px; border-top: 3px solid #e76415; font-size: clamp(2.2rem, 3.8vw, 3.5rem); }
.student-gallery .student-gallery-feature .student-gallery-frame { grid-column: 1; grid-row: 1 / span 2; }
.student-gallery .student-gallery-feature .student-gallery-context { grid-column: 2; grid-row: 2; margin-top: 0; }
.student-gallery .student-gallery-feature .student-gallery-frame strong { font-size: 1.8rem; }
.student-gallery .student-gallery-feature .student-gallery-brief { max-width: 63ch; }
.student-gallery .student-gallery-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 34px; padding-top: 44px; }
.student-gallery .student-gallery-grid .student-gallery-space { background: #eeeee4; }
.student-gallery .student-gallery-note { max-width: 48rem; margin: 42px 0 0; padding-block: 22px 40px; border-top: 1px solid #aeb8a4; color: #485241; font-size: .9375rem; line-height: 1.65; }
@media (max-width: 60rem) {
  .student-gallery .student-gallery-heading { gap: 30px; }
  .student-gallery .student-gallery-feature { grid-template-columns: minmax(0, 1.3fr) minmax(0, 1fr); gap: 0 30px; }
  .student-gallery .student-gallery-feature h2 { margin-top: 0; }
  .student-gallery .student-gallery-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 38px 28px; }
}
@media (max-width: 44rem) {
  .student-gallery .student-gallery-intro { padding-top: 26px; padding-bottom: 24px; }
  .student-gallery .student-gallery-heading { grid-template-columns: minmax(0, 1fr); gap: 15px; }
  .student-gallery h1 { font-size: clamp(2.7rem, 7.5vw, 3.5rem); }
  .student-gallery .student-gallery-heading > p { margin: 0; max-width: 40ch; font-size: 1rem; line-height: 1.55; }
  .student-gallery .student-gallery-jump { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 20px; margin-top: 19px; padding-top: 3px; }
  .student-gallery .student-gallery-jump a { font-size: .9375rem; }
  .student-gallery .student-gallery-feature { display: flex; flex-direction: column; padding-top: 0; padding-bottom: 32px; }
  .student-gallery .student-gallery-feature h2 { align-self: stretch; margin: 0 0 14px; padding-top: 0; border-top: 0; font-size: 2rem; }
  .student-gallery .student-gallery-feature .student-gallery-context { margin-top: 20px; }
  .student-gallery .student-gallery-feature .student-gallery-frame strong { font-size: 1.6rem; }
  .student-gallery .student-gallery-grid { grid-template-columns: minmax(0, 1fr); gap: 34px; padding-top: 30px; }
  .student-gallery .student-gallery-grid .student-gallery-collection + .student-gallery-collection { padding-top: 30px; border-top: 1px solid #aeb8a4; }
  .student-gallery .student-gallery-collection h2 { font-size: 2rem; margin-bottom: 14px; }
  .student-gallery .student-gallery-context { margin-top: 18px; }
  .student-gallery .student-gallery-note { margin-top: 30px; padding-bottom: 30px; }
}
@media (max-width: 22rem) {
  .student-gallery .student-gallery-intro { padding-top: 22px; padding-bottom: 20px; }
  .student-gallery h1 { font-size: 2.5rem; }
  .student-gallery .student-gallery-heading { gap: 12px; }
  .student-gallery .student-gallery-jump { margin-top: 16px; }
}
"""
