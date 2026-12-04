"""One accessible entrance to the two existing school support pages.

API: add_support_hub(key, markup, url_for), CSS, HUB_KEY, HUB_ANCHOR.
Apply after render_students / the existing content redactions, before final
copy normalization and signing. Only page-3042 and page-2906 are extended.
Existing bytes are retained; school schedules are linked, never duplicated.

Reviewed current anonymized pages on 4 December 2026:
* page-297: /pedagog-szkolny/#godziny, one school timetable, "Godziny pracy".
* page-316: /psycholog-szkolny/#godziny, one school timetable, "Godziny pracy".
The role descriptions summarize those pages' general school support topics.
No individual contacts, clinical advice, appointment procedure, or third-party
directory is introduced. No JavaScript, form, external request or publication.
"""

from html import escape
from urllib.parse import urlsplit

from school_icons import icon
from support_content import _Tree
from support_schedule import KEY as SCHEDULE_KEY


HUB_KEY = "page-3042"
HUB_ANCHOR = "pedagog-i-psycholog"
HUB_TITLE = "Pedagog i psycholog szkolny"
KEYS = frozenset((HUB_KEY, "page-2906"))
SUPPORT_TARGETS = (("page-297", "godziny"), ("page-316", "godziny"))


def _url(url_for, key, anchor=None):
    value = url_for(key)
    parsed = urlsplit(value)
    if (not value.startswith("/") or value.startswith("//") or parsed.scheme
            or parsed.netloc or parsed.query or parsed.fragment or "\\" in value):
        raise ValueError("School support hub requires a local school route")
    return escape(value + ("#" + anchor if anchor else ""), quote=True)


def _hub(url_for):
    cards = []
    for key, role, description, hours_label, page_label in (
        ("page-297", "Pedagog szkolny",
         "Rozmowa o trudnościach w szkole, relacjach z innymi i dostępnych formach wsparcia.",
         "Godziny pracy pedagoga", "Strona pedagoga"),
        ("page-316", "Psycholog szkolny",
         "Rozmowa o samopoczuciu, emocjach i radzeniu sobie z napięciem, także przed egzaminami.",
         "Godziny pracy psychologa", "Strona psychologa"),
    ):
        cards.append(
            f'<article class="school-support-card" data-support-role="{key}">'
            f'<h3>{role}</h3><p>{description}</p>'
            '<div class="school-support-actions">'
            f'<a class="school-support-hours" href="{_url(url_for, key, "godziny")}">'
            f'{icon("timetable")}<span>{hours_label}</span></a>'
            f'<a class="school-support-page" href="{_url(url_for, key)}">{page_label}</a>'
            '</div></article>'
        )
    return (
        f'<section class="student-shell school-support-hub" id="{HUB_ANCHOR}" '
        'data-support-hub="students" aria-labelledby="school-support-title">'
        '<header class="school-support-intro">'
        f'<p class="school-support-kicker">{icon("community")} Wsparcie w szkole</p>'
        f'<h2 id="school-support-title">{HUB_TITLE}</h2>'
        '<p>Potrzebujesz rozmowy lub wsparcia? Tutaj znajdziesz obie strony '
        'oraz odsyłacze do godzin pracy w szkole.</p>'
        f'<a href="{_url(url_for, SCHEDULE_KEY)}">Godziny obu specjalistów</a></header>'
        '<div class="school-support-cards">' + ''.join(cards) + '</div>'
        '<p class="school-support-contact">W sprawach organizacyjnych: '
        f'<a href="{_url(url_for, "page-318")}">Kontakt ze szkołą</a>.</p></section>'
    )


def _parents(url_for):
    return (
        '<aside class="wrap school-support-parent" data-support-hub="parents" '
        'aria-label="Wsparcie w szkole">'
        '<p><strong>Wsparcie dla ucznia</strong> Informacje o pedagogu i psychologu '
        'oraz godziny ich pracy znajdziesz na wspólnej stronie.</p>'
        f'<a href="{_url(url_for, SCHEDULE_KEY)}">{HUB_TITLE}</a></aside>'
    )


def add_support_hub(key, markup, url_for):
    """Insert the two-card hub or the parents' link; retain all source bytes."""
    if key not in KEYS:
        return markup
    tree = _Tree(markup)
    marker = "students" if key == HUB_KEY else "parents"
    existing = [n for n in tree.nodes if n.attrs.get("data-support-hub") == marker]
    if existing:
        if len(existing) != 1:
            raise ValueError("School support hub must occur exactly once")
        return markup
    if any(n.attrs.get("id") in {HUB_ANCHOR, "school-support-title"} for n in tree.nodes):
        raise ValueError("School support hub would duplicate an existing anchor")
    if key == HUB_KEY:
        anchors = [n for n in tree.nodes if n.tag == "div"
                   and "student-overview" in n.attrs.get("class", "").split()]
        addition = _hub(url_for)
    else:
        anchors = [n for n in tree.nodes if n.tag == "header"
                   and "page-intro" in n.attrs.get("class", "").split()]
        addition = _parents(url_for)
    if len(anchors) != 1:
        raise ValueError("School support hub: review the changed page layout")
    position = anchors[0].end
    return markup[:position] + addition + markup[position:]


CSS = r"""
.school-support-hub,.school-support-hub *,.school-support-parent,.school-support-parent *{box-sizing:border-box}
.school-support-hub{margin:0 auto 32px;padding:28px;border:1px solid #d6ddd6;background:#f0f3ed;color:#202821;scroll-margin-top:96px;min-width:0}
.school-support-hub .school-support-intro{max-width:760px;margin:0 0 24px;padding:0;background:transparent}
.school-support-hub .school-support-kicker{display:flex;align-items:center;gap:.55rem;margin:0 0 12px;font-size:.85rem;font-weight:750;color:#183d35}
.school-support-hub h2{margin:0 0 12px;font-family:inherit;font-weight:750;font-size:1.75rem;line-height:1.2;letter-spacing:-.025em}
.school-support-hub .school-support-intro>p:last-child{margin:0;font-size:1rem;line-height:1.65}
.school-support-cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.school-support-hub .school-support-card{display:flex;flex-direction:column;min-width:0;padding:24px;border:1px solid #d6ddd6;background:#fff;color:inherit}
.school-support-hub .school-support-card h3{margin:0 0 12px;font-family:inherit;font-size:1.35rem;font-weight:750;line-height:1.25;color:inherit}
.school-support-hub .school-support-card>p{margin:0 0 24px;font-size:1rem;line-height:1.65}
.school-support-actions{display:flex;flex-direction:column;align-items:flex-start;gap:14px;margin-top:auto;min-width:0}
.school-support-hub a,.school-support-parent a{color:#183d35;text-decoration:underline;text-underline-offset:.2em;overflow-wrap:anywhere}
.school-support-hub .school-support-hours{display:flex;align-items:center;gap:.6rem;min-height:44px;max-width:100%;padding:10px 14px;background:#183d35;color:#fff;font-weight:700;line-height:1.45;text-decoration:none}
.school-support-hub .school-support-hours>span{min-width:0}
.school-support-hub .school-support-hours:hover{background:#285247}
.school-support-hub .school-support-page{padding:3px 0;font-weight:650;line-height:1.5}
.school-support-hub a:focus-visible,.school-support-parent a:focus-visible{outline:3px solid #e76415;outline-offset:4px}
.school-support-hub .school-support-contact{margin:22px 0 0;font-size:.95rem;line-height:1.6}
.school-support-parent{display:flex;align-items:center;justify-content:space-between;gap:24px;margin-top:0;margin-bottom:32px;padding:20px 24px;border:1px solid #d6ddd6;background:#f0f3ed;color:#202821}
.school-support-parent p{margin:0;max-width:760px;font-size:1rem;line-height:1.6}
.school-support-parent strong{display:block;margin-bottom:4px;color:inherit}
.school-support-parent>a{flex:0 1 270px;min-width:0;padding:8px 0;font-weight:700;line-height:1.5}
@media(max-width:680px){.school-support-hub{padding:20px}.school-support-cards{grid-template-columns:1fr;gap:16px}.school-support-hub .school-support-card{padding:20px}.school-support-hub h2{font-size:1.45rem}.school-support-parent{display:block;padding:20px}.school-support-parent>a{display:inline-block;margin-top:10px}}
@media(max-width:360px){.school-support-hub{padding:16px}.school-support-hub .school-support-card{padding:16px}.school-support-hub .school-support-hours{padding:10px;gap:.45rem}}
@media print{.school-support-hub,.school-support-hub .school-support-card,.school-support-parent{background:#fff;color:#000}.school-support-card{break-inside:avoid}}
"""
