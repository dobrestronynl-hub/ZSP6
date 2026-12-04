"""Demonstration FAQ and an explicitly requested Google school map.

API: add_help(key, markup, url_for), CSS, JS, FAQ_ANCHOR, MAP_ANCHOR.
Apply to one already redacted main after render_home/contact transformations,
before editorial cleanup and signing. Only page-13211 and page-318 change.
Load the assets once. The Contact addition is last inside main. No existing
content, contact demo, identifier or link is rewritten. FAQ works without JS.

Verified 2026-12-04:
* https://zsp6tom.pl/?page_id=318 and https://zsp6tomaszow.bip.wikom.pl/
  agree on the institution and its public address, Strefowa 3 in Tomaszow.
* Google returned the same institution/address and PLACE_ID at COORDINATES.
  The coordinate-only embed returned 200 without X-Frame-Options. It avoids
  copying the business listing's contact fields into this site's markup.
  MAP_EMBED_URL is the exact final URL returned by that public map request.
* Maps URLs require no key: https://developers.google.com/maps/documentation/urls/get-started
  Search and directions use the observed Place ID and verified address.
  No starting point or visitor location is read or sent by this site.
* https://sp9konin.edu.pl/ supplies only the question/expandable-answer format.
  None of that school's rules, services, contacts or answers are imported.
* Answers point to the existing ZSP6 recruitment, student documents/calendar,
  library and support pages. Journal entry is the independently verified
  JOURNAL_URL in school_shortcuts.py. Timetable/substitution links remain unconfirmed.

No form, account, API key, automatic external request, geolocation, cookie or
storage is introduced. One iframe is created only after the visitor clicks.
Its content belongs to Google; useful external map links remain without JS.
"""

from html import escape
from urllib.parse import urlencode, urlsplit

from school_shortcuts import JOURNAL_URL
from support_content import _Tree


FAQ_ANCHOR = "faq"
MAP_ANCHOR = "mapa"
SCHOOL_NAME = "Zespół Szkół Ponadpodstawowych nr 6"
SCHOOL_ADDRESS = "ul. Strefowa 3, 97-200 Tomaszów Mazowiecki"
COORDINATES = "51.552566,20.013841"
PLACE_ID = "ChIJ_fRe_MOEGUcRgZANZiVlA2E"
MAP_QUERY = SCHOOL_NAME + ", Strefowa 3, 97-200 Tomaszów Mazowiecki"
MAP_OPEN_URL = "https://www.google.com/maps/search/?" + urlencode({
    "api": 1, "query": MAP_QUERY, "query_place_id": PLACE_ID,
})
MAP_DIRECTIONS_URL = "https://www.google.com/maps/dir/?" + urlencode({
    "api": 1, "destination": MAP_QUERY, "destination_place_id": PLACE_ID,
})
MAP_EMBED_URL = (
    "https://www.google.com/maps/embed?origin=mfe&pb="
    "!1m3!2m1!1s51.552566,20.013841!6i16!3m1!1spl!5m1!1spl"
)


def _local(url_for, key, fragment=""):
    value = url_for(key)
    if not isinstance(value, str) or not value.startswith("/") or value.startswith("//"):
        raise ValueError("School help requires an internal root-relative route")
    parts = urlsplit(value)
    if (parts.scheme or parts.netloc or parts.query or parts.fragment or "\\" in value
            or any(ord(char) < 32 for char in value)):
        raise ValueError("School help received an unsafe internal route")
    return escape(value + ("#" + fragment if fragment else ""), quote=True)


def _faq(url_for):
    def link(key, label, fragment=""):
        return f'<a href="{_local(url_for, key, fragment)}">{escape(label)}</a>'

    entries = (
        ("Gdzie zalogować się do dziennika?",
         '<p>Szkoła udostępnia wejście do dziennika w serwisie VULCAN. '
         'Przejdź do strony logowania, korzystając z poniższego odnośnika.</p>'
         f'<p><a href="{escape(JOURNAL_URL, quote=True)}">Dziennik UONET+</a></p>'),
        ("Gdzie znajdę plan lekcji i zastępstwa?",
         '<p>W tym podglądzie adresy planu lekcji i zastępstw czekają na potwierdzenie szkoły. '
         'Nie udostępniamy niezweryfikowanych odnośników. Pozostałe sprawy ucznia zebrano w osobnym dziale.</p>'
         '<p>' + link("page-3042", "Przejdź do spraw ucznia", "student-daily") + '</p>'),
        ("Gdzie są terminy, praktyki i dokumenty?",
         '<p>W dziale Dla uczniów znajdują się kalendarz roku szkolnego, informacje o praktykach '
         'oraz odsyłacze do statutów. Przy terminach sprawdź rok szkolny i oznaczenie materiału archiwalnego.</p>'
         '<ul><li>' + link("page-3042", "Kalendarz roku szkolnego", "s2") + '</li><li>'
         + link("page-3042", "Praktyki zawodowe", "s4") + '</li><li>'
         + link("page-3042", "Statuty i dokumenty", "student-documents") + '</li></ul>'),
        ("Gdzie szukać informacji o rekrutacji?",
         '<p>Opisy kierunków i opublikowane materiały naboru znajdują się w dziale Rekrutacja. '
         'Zwróć uwagę na rok szkolny podany przy informacji lub dokumencie.</p>'
         '<p>' + link("page-2537", "Sprawdź rekrutację") + '</p>'),
        ("Jak sprawdzić godziny i katalog biblioteki?",
         '<p>Strona biblioteki zawiera godziny otwarcia, odnośnik do katalogu MOL '
         'oraz informacje o koncie czytelnika.</p><ul><li>'
         + link("page-2775", "Godziny biblioteki", "godziny") + '</li><li>'
         + link("page-2775", "Katalog i konto czytelnika", "katalog") + '</li></ul>'),
        ("Gdzie znajdę informacje o szkolnym wsparciu?",
         '<p>Na stronach pedagoga i psychologa zamieszczono informacje o ich pracy '
         'oraz opublikowane godziny dostępności.</p><ul><li>'
         + link("page-297", "Godziny pracy pedagoga", "godziny") + '</li><li>'
         + link("page-316", "Godziny pracy psychologa", "godziny") + '</li></ul>'),
        ("Gdzie znajdę kontakt i dojazd do szkoły?",
         '<p>W dziale Kontakt znajdziesz adres szkoły, przydatne odsyłacze i mapę dojazdu. '
         'Pomoc poprzedzająca kontakt w tym podglądzie ma charakter demonstracyjny.</p><ul><li>'
         + link("page-318", "Przejdź do Kontaktu") + '</li><li>'
         + link("page-318", "Zobacz mapę dojazdu", MAP_ANCHOR) + '</li></ul>'),
    )
    accordions = "".join(
        f'<details class="school-help-question" name="school-help-faq">'
        f'<summary>{escape(question)}</summary><div class="school-help-answer">{answer}</div></details>'
        for question, answer in entries
    )
    return (f'<section id="{FAQ_ANCHOR}" class="school-help school-help-faq" '
            'data-school-help="faq" aria-labelledby="school-help-faq-title">'
            '<div class="school-help-wrap school-help-faq-layout"><header>'
            '<p class="school-help-kicker">Wersja demonstracyjna</p>'
            '<h2 id="school-help-faq-title">Pytania i odpowiedzi</h2>'
            '<p>Zestaw pytań i treść odpowiedzi czekają na zatwierdzenie szkoły. '
            'Odnośniki prowadzą do informacji dostępnych w tym podglądzie.</p>'
            '</header><div class="school-help-questions">' + accordions + '</div></div></section>')


def _contact(url_for):
    return (
        '<section class="school-help school-help-contact" data-school-help="contact" '
        'aria-labelledby="school-help-contact-title"><div class="school-help-wrap school-help-contact-layout">'
        '<div><p class="school-help-kicker">Pytania i odpowiedzi</p>'
        '<h2 id="school-help-contact-title">Sprawdź, zanim napiszesz</h2>'
        '<p>Na stronie głównej znajdziesz demonstracyjne FAQ z odsyłaczami do szkolnych informacji.</p></div>'
        f'<a class="school-help-button" href="{_local(url_for, "page-13211", FAQ_ANCHOR)}">Zobacz FAQ</a>'
        '</div></section>'
        f'<section id="{MAP_ANCHOR}" class="school-help school-help-map" '
        'aria-labelledby="school-help-map-title"><div class="school-help-wrap">'
        '<div class="school-help-map-heading"><div><p class="school-help-kicker">Dojazd</p>'
        '<h2 id="school-help-map-title">Znajdziesz nas przy Strefowej</h2>'
        f'<p>{escape(SCHOOL_NAME)}<br>{escape(SCHOOL_ADDRESS)}</p></div>'
        '<div class="school-help-map-actions">'
        f'<a class="school-help-button" href="{escape(MAP_OPEN_URL, quote=True)}">Otwórz w Mapach Google</a>'
        f'<a class="school-help-button school-help-button-outline" href="{escape(MAP_DIRECTIONS_URL, quote=True)}">Wyznacz trasę</a>'
        '</div></div>'
        f'<div class="school-help-map-stage" data-school-map data-map-src="{escape(MAP_EMBED_URL, quote=True)}">'
        '<div class="school-help-map-placeholder" data-map-placeholder>'
        '<p>Mapa Google połączy się z zewnętrznym serwisem dopiero po jej wczytaniu.</p>'
        '<button type="button" class="school-help-button" data-map-load aria-controls="school-help-map-frame" '
        'aria-describedby="school-help-map-note" hidden>Wczytaj mapę Google</button>'
        '<noscript><p>Otwórz mapę za pomocą odnośnika powyżej.</p></noscript></div>'
        '<div id="school-help-map-frame" class="school-help-map-frame" data-map-frame hidden></div></div>'
        '<p id="school-help-map-note" class="school-help-map-note">Jeśli mapa się nie wyświetla, '
        'skorzystaj z odnośnika Otwórz w Mapach Google.</p>'
        '<p class="school-help-map-status" data-map-status role="status" aria-live="polite"></p>'
        '</div></section>'
    )


def add_help(key, markup, url_for):
    """Append help to an already redacted main, preserving every existing byte."""
    if key not in {"page-13211", "page-318"}:
        return markup
    tree = _Tree(markup)
    mains = [node for node in tree.nodes if node.tag == "main"]
    if len(mains) != 1:
        raise ValueError("School help requires one complete main element")
    main = mains[0]
    # The contact dialog follows main in the assembled document.
    marker = "faq" if key == "page-13211" else "contact"
    if any(n.attrs.get("data-school-help") == marker for n in tree.nodes):
        return markup
    if any(n.attrs.get("id") in {FAQ_ANCHOR, MAP_ANCHOR} for n in tree.nodes):
        raise ValueError("School help found a conflicting existing anchor")
    closing = markup.rfind("</main>", main.opening_end, main.end)
    if closing < main.opening_end:
        raise ValueError("School help requires a complete main closing tag")
    addition = _faq(url_for) if key == "page-13211" else _contact(url_for)
    return markup[:closing] + addition + "\n" + markup[closing:]


CSS = r"""
main .school-help{color:#183d35;background:#f7f5ef;padding:clamp(2rem,5vw,4.5rem) 0;border-top:1px solid #d5ddd8;scroll-margin-top:8rem}
main .school-help,main .school-help *{box-sizing:border-box}
main .school-help-wrap{width:min(76rem,calc(100% - clamp(2rem,8vw,8rem)));margin-inline:auto}
main .school-help h2{margin:0 0 1rem;font:400 clamp(1.9rem,3.8vw,3rem)/1.15 Georgia,serif;color:#183d35}
main .school-help p{margin:0 0 1rem;font:400 1rem/1.65 Arial,sans-serif;color:inherit}
main .school-help .school-help-kicker{font-size:.8rem;letter-spacing:.07em;text-transform:uppercase;font-weight:700;color:#50665c}
main .school-help-faq-layout{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.35fr);gap:clamp(1.5rem,5vw,5rem);align-items:start}
main .school-help-faq-layout>header{max-width:37ch}
main .school-help-questions{min-width:0;border-top:2px solid #183d35}
main .school-help-question{margin:0;padding:0;border-bottom:1px solid #aeb8a4;background:transparent}
main .school-help-question summary{min-height:52px;padding:1.05rem .3rem;cursor:pointer;font:700 1rem/1.5 Arial,sans-serif;color:#183d35;overflow-wrap:anywhere}
main .school-help-question summary::marker{color:#b8430a}
main .school-help-question summary:hover{color:#80501f}
main .school-help-answer{padding:.1rem .3rem 1rem;font:400 1rem/1.65 Arial,sans-serif}
main .school-help-answer p:last-child{margin-bottom:0}
main .school-help-answer ul{margin:.5rem 0 0;padding-left:1.25rem}
main .school-help-answer li{margin:.3rem 0;padding:0}
main .school-help-answer a{color:#183d35;text-decoration:underline;text-underline-offset:.2em;overflow-wrap:anywhere}
main .school-help summary:focus-visible,main .school-help a:focus-visible,main .school-help button:focus-visible{outline:3px solid #b8430a;outline-offset:4px}
main .school-help-contact{background:#e8ede7}
main .school-help-contact-layout{display:flex;align-items:center;justify-content:space-between;gap:2rem}
main .school-help-contact-layout>div{max-width:65ch}
main .school-help-button{display:inline-flex;align-items:center;justify-content:center;min-height:48px;max-width:100%;margin:0;padding:.75rem 1rem;border:2px solid #183d35;border-radius:.2rem;background:#183d35;color:#fff;text-align:center;text-decoration:none;font:700 .95rem/1.5 Arial,sans-serif;text-transform:none;cursor:pointer;overflow-wrap:anywhere}
main .school-help-button:hover{background:#285247;color:#fff}
main .school-help-button-outline{background:transparent;color:#183d35}
main .school-help-map{background:#fff}
main .school-help-map-heading{display:flex;justify-content:space-between;align-items:center;gap:2rem;margin-bottom:1.5rem}
main .school-help-map-heading>div{min-width:0}
main .school-help-map-actions{display:flex;flex-wrap:wrap;gap:.7rem;align-items:center}
main .school-help-map-stage{height:clamp(280px,44vw,430px);width:100%;border:1px solid #aeb8a4;background:#e8ede7}
main .school-help-map-placeholder{display:flex;height:100%;flex-direction:column;justify-content:center;align-items:center;gap:.75rem;padding:1.5rem;text-align:center}
main .school-help-map-placeholder p{max-width:55ch;margin:0}
main .school-help-map-frame,main .school-help-map-frame iframe{display:block;width:100%;height:100%;padding:0;margin:0;border:0}
main .school-help .school-help-map-note,main .school-help .school-help-map-status{margin:.75rem 0 0;font-size:.875rem;line-height:1.6;color:#50665c}
main .school-help-map-status:empty{display:none}
main .school-help [hidden]{display:none!important}
@media(max-width:48rem){main .school-help-faq-layout{grid-template-columns:minmax(0,1fr)}main .school-help-contact-layout,main .school-help-map-heading{flex-direction:column;align-items:flex-start;gap:1rem}main .school-help-map-actions{width:100%}main .school-help-map-placeholder{padding:1rem}}
@media(forced-colors:active){main .school-help-button{border-color:ButtonText;background:ButtonFace;color:ButtonText}main .school-help-answer a{color:LinkText}}
@media print{main .school-help-map-stage,main .school-help-map-note,main .school-help-map-status{display:none}}
"""


JS = r"""(() => {
  "use strict";
  document.querySelectorAll("[data-school-map]").forEach((map) => {
    const load = map.querySelector("[data-map-load]");
    const placeholder = map.querySelector("[data-map-placeholder]");
    const target = map.querySelector("[data-map-frame]");
    const status = map.parentElement?.querySelector("[data-map-status]");
    if (!load || !placeholder || !target || !status) return;
    let destination;
    try { destination = new URL(map.dataset.mapSrc); } catch { return; }
    if (destination.origin !== "https://www.google.com" || destination.pathname !== "/maps/embed") return;
    load.hidden = false;
    load.addEventListener("click", () => {
      if (target.querySelector("iframe")) return;
      const frame = document.createElement("iframe");
      frame.title = "Mapa Google. Szkoła przy Strefowej 3 w Tomaszowie Mazowieckim";
      frame.referrerPolicy = "no-referrer";
      frame.allowFullscreen = true;
      frame.loading = "lazy";
      frame.addEventListener("load", () => {
        status.textContent = "Mapa Google została wczytana.";
      }, { once: true });
      frame.addEventListener("error", () => {
        status.textContent = "Mapa jest niedostępna. Użyj odnośnika Otwórz w Mapach Google.";
      }, { once: true });
      frame.src = destination.href;
      target.replaceChildren(frame);
      target.hidden = false;
      placeholder.hidden = true;
      status.textContent = "Wczytywanie mapy Google.";
      frame.focus();
    });
  });
})();
"""
