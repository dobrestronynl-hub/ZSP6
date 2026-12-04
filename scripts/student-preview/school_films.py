"""Seven verified school-channel films, loaded only after an explicit click.

Verified anonymously on 2026-12-04 against the channel's /videos HTML, watch
player response and official oEmbed. All selected videos belong to CHANNEL_ID,
are public, and reported playabilityStatus=OK and playableInEmbed=true.
See SCHOOL-FILMS.md for exact source titles, publication dates and limitations.

Integration: register FILM_POSTERS with the existing content-addressed asset
helper, plus FILMS_CSS and FILMS_JS. Pass the same asset_url to add_school_films.
Apply before editorial normalization and content signing. No network work here.
"""
from html import escape
from pathlib import Path
import re

CHANNEL_ID = "UCk_QCemwblQN5pQikFXpJiw"
CHANNEL_URL = "https://www.youtube.com/@wyspianskitomaszowmazowiec7700"
HERE = Path(__file__).resolve().parent
FILMS = {
    "6pzAeoyKjdU": {
        "title": "Poznaj Wyspiańskiego", "published": "2025-03-19", "date": "19 marca 2025", "duration": "2:31",
        "description": "Krótka prezentacja szkoły przygotowana na szkolny kanał.",
        "source_title": "ZSP nr 6 w Tomaszowie Mazowieckim - prezentacja szkoły",
    },
    "BNqFxq_0M-4": {
        "title": "Grafika i poligrafia cyfrowa", "published": "2025-03-19", "date": "19 marca 2025", "duration": "1:32",
        "description": "Film promujący kierunek technik grafiki i poligrafii cyfrowej.",
        "source_title": "Technik Grafiki i Poligrafii Cyfrowej w ZSP 6 w Tomaszowie Maz - Film promuący",
    },
    "yuOiQcU65ww": {
        "title": "Fryzjerstwo w szkolnym obiektywie", "published": "2025-03-19", "date": "19 marca 2025", "duration": "1:20",
        "description": "Film promujący kierunek technik usług fryzjerskich.",
        "source_title": "Technik Usług Fryzjerskich w  ZSP 6 w Tomaszów Maz - Film promujący",
    },
    "RLTm0kJkxDE": {
        "title": "Piętnaście lat Liceum Sztuk Plastycznych", "published": "2026-03-24", "date": "24 marca 2026", "duration": "4:10",
        "description": "Jubileuszowy film o Liceum Sztuk Plastycznych w Tomaszowie Mazowieckim.",
        "source_title": "15-lecie Liceum Sztuk Plastycznych w Tomaszowie Mazowieckim",
    },
    "8Y5EDui6RTI": {
        "title": "Fotografia i multimedia", "published": "2023-03-09", "date": "9 marca 2023", "duration": "3:06",
        "description": "Prezentacja kierunku technik fotografii i multimediów.",
        "source_title": "Film promujący kierunek Technik fotografii i multimediów w ZSP nr 6 w Tomaszowie Mazowieckim",
    },
    "EHwk8kVoCRY": {
        "title": "Mural w Liceum Plastycznym", "published": "2022-11-17", "date": "17 listopada 2022", "duration": "3:53",
        "description": "Film poświęcony powstawaniu muralu w szkolnej przestrzeni.",
        "source_title": "Mural w Liceum Plastycznym ZSP nr 6 w Tomaszowie Mazowieckim  2022",
    },
    "0NXPPV9YYmA": {
        "title": "Miłośnicy czterech kółek", "published": "2023-04-20", "date": "20 kwietnia 2023", "duration": "1:20",
        "description": "Relacja z otwarcia wystawy fotograficznej „Miłośnicy czterech kółek”.",
        "source_title": 'Otwarcie wystawy fotograficznej "Miłośnicy czterech kółek" / ZSP 6 Tomaszów Maz.',
    },
}
PAGE_FILMS = {
    "page-2537": ("6pzAeoyKjdU",),
    "page-3520": ("BNqFxq_0M-4",),
    "page-23255": ("yuOiQcU65ww",),
    "page-3467": ("RLTm0kJkxDE",),
    "page-23259": ("8Y5EDui6RTI",),
    "page-256": ("EHwk8kVoCRY",),
    "page-260": ("0NXPPV9YYmA",),
}
NEUTRAL_POSTERS = frozenset({"yuOiQcU65ww", "8Y5EDui6RTI", "0NXPPV9YYmA"})


def _poster_name(video_id):
    return video_id + (".svg" if video_id in NEUTRAL_POSTERS else ".jpg")


FILM_POSTERS = {
    "school-film-" + _poster_name(video_id): HERE / "film-posters" / _poster_name(video_id)
    for video_id in FILMS
}


def _asset_url(name):
    return "/ZSP6/szkola/assets/" + name


def render_school_films(key, asset_url=None):
    """Return a fully usable no-JS section; unknown page keys return nothing."""
    selected = PAGE_FILMS.get(key, ())
    if not selected:
        return ""
    asset_url = asset_url or _asset_url
    cards = []
    for video_id in selected:
        film = FILMS[video_id]
        title = escape(film["title"])
        poster = asset_url("school-film-" + _poster_name(video_id))
        if not isinstance(poster, str) or poster.startswith("//") or re.match(r"^[a-z][a-z0-9+.-]*:", poster, re.I):
            raise ValueError("School-film posters must be served from this website")
        uid = "school-film-" + video_id
        cards.append(
            f'<article class="school-film" data-school-film="{video_id}" aria-labelledby="{uid}-title">'
            '<div class="school-film-media">'
            f'<img class="school-film-poster" data-film-poster src="{escape(poster, quote=True)}" '
            'width="480" height="360" loading="lazy" decoding="async" alt="">'
            f'<button class="school-film-load" type="button" data-film-load aria-controls="{uid}-player" '
            f'aria-describedby="school-films-privacy" aria-label="Wczytaj odtwarzacz: {title}" hidden>'
            '<svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true" focusable="false">'
            '<path d="M8 5v14l11-7z" fill="currentColor"></path></svg>'
            '<span>Wczytaj odtwarzacz</span></button>'
            f'<div class="school-film-player" id="{uid}-player" data-film-player hidden></div></div>'
            '<div class="school-film-copy"><p class="school-film-kicker">Film ze szkolnego kanału</p>'
            f'<h3 id="{uid}-title">{title}</h3>'
            f'<p class="school-film-description">{escape(film["description"])}</p>'
            '<p class="school-film-meta"><span>Opublikowano '
            f'<time datetime="{film["published"]}">{film["date"]}</time></span>'
            f'<span>Czas: {film["duration"]}</span></p>'
            '<div class="school-film-actions">'
            f'<a class="school-film-external" href="https://www.youtube.com/watch?v={video_id}" '
            'target="_blank" rel="noopener noreferrer">Otwórz film w YouTube'
            '<span class="school-film-sr"> w nowej karcie</span></a>'
            '<button type="button" class="school-film-close" data-film-close hidden>Zamknij odtwarzacz</button>'
            '</div><p class="school-film-status" data-film-status role="status" aria-live="polite"></p>'
            '</div></article>'
        )
    return (
        '<section class="school-films" data-school-films="true" aria-labelledby="school-films-title">'
        '<div class="school-films-wrap"><div class="school-films-heading">'
        '<h2 id="school-films-title">Zobacz na filmie</h2>'
        '<p>Materiał ze szkolnego archiwum. Pokazuje szkołę w roku publikacji.</p></div>'
        + ''.join(cards)
        + '<p class="school-films-privacy" id="school-films-privacy">'
        'Odtwarzacz połączy się z YouTube dopiero po wybraniu przycisku. '
        'Możesz też otworzyć film bezpośrednio w YouTube.</p></div></section>'
    )


def add_school_films(key, markup, asset_url=None):
    """Append the selected section inside main without changing existing bytes."""
    section = render_school_films(key, asset_url)
    if not section or 'data-school-films="true"' in markup:
        return markup
    if len(re.findall(r'<main\b', markup)) != 1 or markup.count('</main>') != 1:
        raise ValueError("School films require one complete main element")
    return markup.replace('</main>', section + '\n</main>', 1)


FILMS_CSS = r"""
main .school-films { padding: clamp(32px, 5vw, 64px) 0; border-top: 1px solid #aeb8a4; background: #f7f5ef; color: #202821; }
main .school-films-wrap { width: min(76rem, calc(100% - clamp(2rem, 8vw, 8rem))); margin-inline: auto; }
main .school-films-heading { margin-bottom: 24px; }
main .school-films-heading h2 { margin: 0 0 12px; font-family: Georgia, serif; font-size: clamp(1.9rem, 3.4vw, 3rem); line-height: 1.15; }
main .school-films-heading p { max-width: 62ch; margin: 0; font-size: 1rem; line-height: 1.65; }
main .school-film { display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); gap: clamp(24px, 4vw, 50px); align-items: center; padding: 24px 0; border-top: 2px solid #202821; }
main .school-film > * { min-width: 0; }
main .school-film-media { position: relative; width: 100%; max-width: 100%; min-width: 0; aspect-ratio: 16 / 9; min-height: 200px; overflow: hidden; background: #202821; }
main .school-film-poster { display: block; width: 100%; height: 100%; margin: 0; object-fit: cover; border: 0; }
main .school-film-load { position: absolute; inset: 0; width: 100%; height: 100%; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 12px; margin: 0; border: 0; border-radius: 0; padding: 16px; background: rgb(0 0 0 / .32); color: #fff; font: 600 1rem/1.5 Arial, sans-serif; text-transform: none; cursor: pointer; }
main .school-film-load svg { width: 58px; height: 58px; padding: 13px; border-radius: 50%; background: #e76415; color: #172019; box-sizing: border-box; }
main .school-film-load span { padding: 7px 12px; background: #202821; }
main .school-film-load:hover { background: rgb(0 0 0 / .45); color: #fff; }
main .school-film-load:focus-visible { outline: 4px solid #fff; outline-offset: -7px; }
main .school-film-player, main .school-film-player iframe { width: 100%; height: 100%; margin: 0; padding: 0; border: 0; }
main .school-film-player iframe { display: block; }
main .school-film-kicker { margin: 0 0 10px; font-size: .875rem; line-height: 1.5; font-weight: 700; }
main .school-film h3 { margin: 0 0 14px; font: 400 clamp(1.6rem, 2.5vw, 2.35rem)/1.2 Georgia, serif; overflow-wrap: anywhere; }
main .school-film-description { margin: 0 0 14px; font-size: 1rem; line-height: 1.65; }
main .school-film-meta { display: flex; flex-wrap: wrap; gap: 3px 20px; margin: 0 0 12px; color: #485241; font-size: .875rem; line-height: 1.6; }
main .school-film-actions { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 18px; }
main .school-film-external { display: inline-flex; align-items: center; min-height: 44px; color: #202821; font: 600 .9375rem/1.5 Arial, sans-serif; text-decoration: underline; text-underline-offset: .23em; }
main .school-film-close { min-height: 44px; margin: 0; border: 1px solid #485241; border-radius: 0; padding: 8px 12px; background: #f7f5ef; color: #202821; font: 400 .9375rem/1.5 Arial, sans-serif; text-transform: none; cursor: pointer; }
main .school-film-close:hover { background: #e9ede3; color: #202821; }
main .school-film-external:focus-visible, main .school-film-close:focus-visible { outline: 3px solid #202821; outline-offset: 3px; }
main .school-film-status { margin: 8px 0 0; font-size: .875rem; line-height: 1.6; }
main .school-film-status:empty { margin: 0; }
main .school-films-privacy { max-width: 80ch; margin: 15px 0 0; font-size: .875rem; line-height: 1.6; color: #485241; }
main .school-film-sr { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0,0,0,0); white-space: nowrap; border: 0; }
main .school-films [hidden] { display: none !important; }
@media (max-width: 48rem) {
 main .school-film { grid-template-columns: minmax(0, 1fr); gap: 20px; }
 main .school-film h3 { font-size: clamp(1.7rem, 6vw, 2.2rem); }
 main .school-films-heading { margin-bottom: 18px; }
}
@media (prefers-reduced-motion: reduce) { main .school-films * { scroll-behavior: auto; } }
"""

FILMS_JS = r"""(() => {
  'use strict';
  document.querySelectorAll('[data-school-film]').forEach(card => {
    const id = card.dataset.schoolFilm;
    const load = card.querySelector('[data-film-load]');
    const close = card.querySelector('[data-film-close]');
    const poster = card.querySelector('[data-film-poster]');
    const player = card.querySelector('[data-film-player]');
    const status = card.querySelector('[data-film-status]');
    const title = card.querySelector('h3')?.textContent.trim();
    if (!/^[A-Za-z0-9_-]{11}$/.test(id || '') || !load || !close || !poster || !player || !status || !title) return;
    load.hidden = false;
    load.addEventListener('click', () => {
      if (player.querySelector('iframe')) return;
      const frame = document.createElement('iframe');
      frame.title = 'Film: ' + title;
      frame.referrerPolicy = 'strict-origin-when-cross-origin';
      frame.allow = 'encrypted-media; picture-in-picture; fullscreen';
      frame.allowFullscreen = true;
      frame.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) + '?autoplay=0&playsinline=1&rel=0';
      player.replaceChildren(frame);
      player.hidden = false;
      poster.hidden = true;
      load.hidden = true;
      close.hidden = false;
      status.textContent = 'Odtwarzacz YouTube został wczytany. Uruchom film przyciskiem odtwarzania.';
      frame.focus();
    });
    close.addEventListener('click', () => {
      player.replaceChildren();
      player.hidden = true;
      poster.hidden = false;
      load.hidden = false;
      close.hidden = true;
      status.textContent = 'Odtwarzacz został zamknięty.';
      load.focus();
    });
  });
})();
"""
