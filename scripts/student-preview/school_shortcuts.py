"""Shared, opt-in quick links. No embedded services, tracking or persistence.

API: render_shortcuts(url_for, asset_url=None), CSS, JS, JOURNAL_URL. Load the two assets once
after the shared navigation assets and render the fragment once outside main.
The disclosure works without JavaScript; JS adds Escape and outside dismissal.

Public sources checked anonymously on 2026-12-04:
* https://zsp6tom.pl/?page_id=318 links the exact VULCAN, Facebook, TikTok,
  MOL, BIP and Okresowe ABC destinations below. Their GET responses were 200.
* https://zsp6tom.pl/?page_id=3042 and ?page_id=2775 independently publish
  the same county VULCAN endpoint. It returns 'Dziennik VULCAN'. This confirms
  the school's public entry link, not any account or authenticated workflow.
* Facebook's returned title identifies ZSP nr 6 in Tomaszow Mazowiecki.
  BIP identifies the complete school name. MOL is the exact school-published
  catalogue, not an inferred account/login URL.
* https://zsp6tom.pl/?page_id=503 links the historical 2022 Perspektywy ranking.
  We use the existing local school record, without implying a current award.
* The complete live https://zsp6tom.pl/?page_id=260 links video bWGk-zhCZ54.
  YouTube oEmbed identifies the channel below; its public page returns 200,
  names the school and contains the school's zsp6tom.pl address.
* The public REST record at https://zsp6tom.pl/?rest_route=/wp/v2/pages/13211
  links instagram.com/zsp6tm and names that handle. The direct profile returns
  200. Its incidental fbclid parameter is omitted from the canonical URL.
  The unrelated old tiny.pl redirect failed (403) and is not reused.
* No confirmed timetable or substitution URL was found on the examined school
  pages. Both labels remain plain text, with no guessed destination.
* skutecznynauczyciel.pl currently identifies itself as a commercial shop.
  Its presence in the old sidebar is not evidence of a school project, so it
  is deliberately omitted. The educational poster is a school-hosted resource.

Only ordinary links navigate to external services. No remote image, iframe,
script, request, prefetch, cookie or storage call is added by this module.
"""

from html import escape
from pathlib import Path
from urllib.parse import urlsplit


JOURNAL_URL = "https://uonetplus.vulcan.net.pl/powiattomaszowski"
VERIFIED_DATE = "2026-12-04"
# Facebook and Instagram use the school's original media files. TikTok and
# YouTube use their official digital icon kits (TikTok developer design
# guidelines and brand.youtube/youtube-icon). PNGs retain their color and ratio.
SOCIAL_MARKS = {
    "facebook": "facebook.png",
    "instagram": "instagram.png",
    "tiktok": "tiktok-color.png",
    "youtube": "youtube-color.png",
}
SOCIAL_MARK_DIR = Path(__file__).resolve().with_name("social-marks")
FACEBOOK_URL = "https://www.facebook.com/zsp6tom"
INSTAGRAM_URL = "https://www.instagram.com/zsp6tm/"
TIKTOK_URL = "https://www.tiktok.com/@zsp6tm_wyspianski"
YOUTUBE_URL = "https://www.youtube.com/@wyspianskitomaszowmazowiec7700"
LIBRARY_URL = "https://m000835.molnet.mol.pl/?index=any"
BIP_URL = "https://zsp6tomaszow.bip.wikom.pl/"
PERIOD_POSTER_URL = "https://zsp6tom.pl/wp-content/uploads/2025/01/Okresowe_ABC_1.png"


def _href(value):
    parts = urlsplit(value)
    if parts.scheme:
        if parts.scheme != "https" or not parts.netloc or parts.username or parts.password:
            raise ValueError("School shortcuts require an HTTPS destination")
    elif not value.startswith("/") or value.startswith("//"):
        raise ValueError("School shortcuts require a root-relative local destination")
    return escape(value, quote=True)


SOCIAL_PROFILES = (
    ("facebook", "Facebook", FACEBOOK_URL),
    ("instagram", "Instagram", INSTAGRAM_URL),
    ("tiktok", "TikTok", TIKTOK_URL),
    ("youtube", "YouTube", YOUTUBE_URL),
)


def social_mark(key, asset_url, *, lazy=False):
    name = SOCIAL_MARKS[key]
    src = asset_url("social-" + name) if asset_url else "/ZSP6/scripts/student-preview/social-marks/" + name
    loading = ' loading="lazy"' if lazy else ""
    return (f'<img class="school-social-mark" src="{_href(src)}" width="24" height="24" '
            f'alt="" aria-hidden="true"{loading} decoding="async">')


def render_shortcuts(url_for, asset_url=None):
    """Return one closed, keyboard-operable disclosure with confirmed links."""
    from school_icons import icon

    def link(key, label, href, symbol, hint):
        if key in SOCIAL_MARKS:
            graphic = social_mark(key, asset_url, lazy=True)
        else:
            graphic = icon(symbol)
        return (f'<li><a data-school-shortcut="{key}" href="{_href(href)}">'
                f'{graphic}<span><strong>{escape(label)}</strong>'
                f'<small>{escape(hint)}</small></span></a></li>')

    def pending(key, label, symbol):
        return (f'<li class="school-shortcuts-pending" data-school-shortcut-pending="{key}">'
                f'{icon(symbol)}<span><strong>{escape(label)}</strong>'
                '<small>Adres czeka na potwierdzenie szkoły</small></span></li>')

    services = (
        link("journal", "Dziennik UONET+", JOURNAL_URL, "journal", "Logowanie w serwisie VULCAN"),
        link("library", "Katalog i konto biblioteki", LIBRARY_URL, "library", "Serwis MOL"),
        link("bip", "BIP szkoły", BIP_URL, "info", "Informacje publiczne"),
        link("ranking", "Perspektywy", url_for("page-503"), "trophy", "Historia wyróżnień technikum"),
        pending("timetable", "Plan lekcji", "timetable"),
        pending("changes", "Zastępstwa", "changes"),
    )
    media = (
        link("facebook", "Facebook", FACEBOOK_URL, None, "Profil szkoły"),
        link("tiktok", "TikTok", TIKTOK_URL, None, "Profil szkoły"),
        link("instagram", "Instagram", INSTAGRAM_URL, None, "Profil szkoły"),
        link("youtube", "YouTube", YOUTUBE_URL, None, "Kanał szkoły"),
    )
    projects = (
        link("eu-projects", "Projekty unijne", url_for("page-498"), "project", "Szkolne działania"),
        link("eu-funds", "Fundusze Europejskie", url_for("page-1749"), "education", "Informacje o finansowaniu"),
        link("eco", "Ekopracownia", url_for("page-3052"), "education", "Pracownia i jej program"),
        link("reading", "Program Rozwoju Czytelnictwa", url_for("post-3078"), "reading", "Archiwum szkolnego programu"),
        link("period", "Okresowe ABC", PERIOD_POSTER_URL, "health", "Szkolny plakat informacyjny, PNG"),
    )
    sections = "".join(
        f'<section class="school-shortcuts-group" aria-labelledby="school-shortcuts-{key}">'
        f'<h2 id="school-shortcuts-{key}">{label}</h2><ul>{"".join(entries)}</ul></section>'
        for key, label, entries in (("services", "Usługi", services), ("media", "Media", media),
                                    ("projects", "Projekty", projects))
    )
    return ('<details class="school-shortcuts" data-school-shortcuts>'
            '<summary aria-controls="school-shortcuts-panel">' + icon("shortcuts") +
            '<span class="school-shortcuts-closed-label">Na skróty</span>'
            '<span class="school-shortcuts-open-label">Zamknij skróty</span></summary>'
            '<nav id="school-shortcuts-panel" class="school-shortcuts-panel" '
            'aria-label="Szkolne usługi, media i projekty">'
            '<p class="school-shortcuts-intro">Szkolne usługi i profile</p>' + sections +
            '</nav></details>')


CSS = r"""
.school-shortcuts{position:fixed;right:max(1rem,env(safe-area-inset-right));bottom:max(1rem,env(safe-area-inset-bottom));z-index:90;color:#183d35;font-family:inherit;font-size:1rem;line-height:1.45}
.school-shortcuts,.school-shortcuts *{box-sizing:border-box}
.school-shortcuts>summary{list-style:none;display:flex;align-items:center;justify-content:center;gap:.55rem;min-height:48px;padding:.65rem 1rem;border:2px solid #183d35;border-radius:999px;background:#183d35;color:#fff;cursor:pointer;font:inherit;font-weight:750;box-shadow:0 3px 14px #183d3529}
.school-shortcuts>summary::-webkit-details-marker{display:none}
.school-shortcuts>summary:hover{background:#285247}
.school-shortcuts>summary:focus-visible,.school-shortcuts a:focus-visible{outline:3px solid #e76415;outline-offset:3px}
.school-shortcuts .school-shortcuts-open-label{display:none}
.school-shortcuts[open] .school-shortcuts-open-label{display:inline}
.school-shortcuts[open] .school-shortcuts-closed-label{display:none}
.school-shortcuts-panel{position:absolute;right:0;bottom:calc(100% + .6rem);width:min(23rem,calc(100vw - 2rem));max-height:calc(100vh - 7rem);max-height:calc(100dvh - 7rem);overflow:auto;overscroll-behavior:contain;scrollbar-gutter:stable;padding:1rem;border:2px solid #183d35;border-radius:1rem;background:#fff;box-shadow:0 12px 40px #183d352b;text-align:left}
.school-shortcuts .school-shortcuts-intro{margin:0 0 .85rem;font:inherit;font-weight:750;color:#183d35}
.school-shortcuts .school-shortcuts-group{margin:0;padding:0;border:0;background:transparent}
.school-shortcuts .school-shortcuts-group+.school-shortcuts-group{margin-top:1rem;padding-top:1rem;border-top:1px solid #d5ddd8}
.school-shortcuts .school-shortcuts-group h2{margin:0 0 .35rem;padding:0;font:inherit;font-size:.78rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:#50665c}
.school-shortcuts .school-shortcuts-group ul{display:grid;grid-template-columns:1fr;gap:.2rem;margin:0;padding:0;list-style:none}
.school-shortcuts .school-shortcuts-group li{margin:0;padding:0;list-style:none;min-width:0}
.school-shortcuts .school-shortcuts-group a,.school-shortcuts .school-shortcuts-group li.school-shortcuts-pending{display:flex;gap:.7rem;align-items:center;min-height:48px;padding:.6rem;border:0;border-radius:.5rem;color:#183d35;background:transparent;text-decoration:none}
.school-shortcuts .school-shortcuts-group a:hover{background:#f4f2e9}
.school-shortcuts .school-shortcuts-group a>span,.school-shortcuts .school-shortcuts-pending>span{display:block;min-width:0;overflow-wrap:anywhere}
.school-shortcuts strong{display:block;margin:0;font:inherit;font-size:.95rem;font-weight:750;color:inherit}
.school-shortcuts small{display:block;margin:.1rem 0 0;font:inherit;font-size:.8rem;color:#50665c}
.school-shortcuts svg{display:block;width:24px;height:24px;flex:0 0 24px;color:inherit}
.school-shortcuts .school-social-mark{display:block;flex:0 0 24px;width:24px;height:24px;object-fit:contain;forced-color-adjust:none}
/* The YouTube asset includes its transparent clear space inside the PNG. */
.school-shortcuts [data-school-shortcut="youtube"] .school-social-mark{transform:scale(1.5)}
.school-shortcuts .school-shortcuts-group li.school-shortcuts-pending{background:#f5f5f1;color:#58665e}
@media(max-width:360px){.school-shortcuts{right:.75rem;bottom:.75rem}.school-shortcuts-panel{width:calc(100vw - 1.5rem);padding:.8rem}}
@media(forced-colors:active){.school-shortcuts>summary,.school-shortcuts-panel{border-color:ButtonText}.school-shortcuts>summary{background:ButtonFace;color:ButtonText}.school-shortcuts a{color:LinkText}}
@media print{.school-shortcuts{display:none}}
"""


JS = r"""
(() => {
  "use strict";
  document.querySelectorAll("[data-school-shortcuts]").forEach((drawer) => {
    const trigger = drawer.querySelector("summary");
    if (!trigger) return;
    document.addEventListener("keydown", (event) => {
      if (event.key !== "Escape" || !drawer.open || document.querySelector("dialog[open]")) return;
      event.preventDefault();
      drawer.open = false;
      trigger.focus({ preventScroll: true });
    });
    document.addEventListener("click", (event) => {
      if (drawer.open && event.target instanceof Node && !drawer.contains(event.target)) {
        const restoreFocus = drawer.contains(document.activeElement);
        drawer.open = false;
        if (restoreFocus) trigger.focus({ preventScroll: true });
      }
    });
    drawer.addEventListener("focusout", (event) => {
      if (drawer.open && event.relatedTarget instanceof Node && !drawer.contains(event.relatedTarget)) drawer.open = false;
    });
  });
})();
"""
