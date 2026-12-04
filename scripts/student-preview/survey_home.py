"""Student-first homepage, layered over the reviewed, redacted school content.

Call render_home(main_markup, url_for, agenda_html) once for page-13211.
The caller supplies the shared, generated agenda; this module owns no dates.
Load CSS after the original homepage stylesheet and the shared agenda stylesheet.
"""

from html import escape
from school_icons import icon
from school_shortcuts import JOURNAL_URL
from urllib.parse import urlsplit
import re


def _href(url_for, key, fragment=""):
    value = url_for(key)
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError("The homepage needs a non-empty internal destination")
    parsed = urlsplit(value)
    if (parsed.scheme or parsed.netloc or parsed.fragment or "\\" in value
            or any(ord(char) < 32 for char in value)):
        raise ValueError("The homepage needs an internal path without a fragment")
    return escape(value + fragment, quote=True)


def render_home(markup, url_for, agenda_html):
    """Return the complete transformed main, preserving later source sections.

    ``agenda_html`` must be trusted output from survey_agenda.render_agenda(),
    not user input. The calendar module supplies dates and downloadable files.
    The school publishes the journal URL. Unconfirmed services remain text.
    """
    if not isinstance(markup, str) or not isinstance(agenda_html, str):
        raise TypeError("Homepage and agenda markup must be strings")
    if 'data-survey-home="true"' in markup:
        raise ValueError("The survey homepage must be built from its source main")
    if not re.search(r'<div\b[^>]*class="survey-agenda"', agenda_html):
        raise ValueError("The shared agenda wrapper is missing")
    if re.search(r'<(?:script|form|main|h1)\b|\son[a-z]+\s*=', agenda_html, re.I):
        raise ValueError("The shared agenda contains unexpected markup")

    heroes = list(re.finditer(
        r'<header\b(?=[^>]*\bclass="[^"]*\bhome-hero\b)[^>]*>.*?</header>',
        markup, re.S,
    ))
    shortcuts = list(re.finditer(
        r'<nav\b(?=[^>]*\bid="na-co-dzien")[^>]*>.*?</nav>', markup, re.S,
    ))
    if len(heroes) != 1 or len(shortcuts) != 1:
        raise ValueError("Expected one original homepage hero and audience navigation")
    hero, audience = heroes[0], shortcuts[0]
    if hero.end() > audience.start() or markup[hero.end():audience.start()].strip():
        raise ValueError("Unexpected content between the homepage hero and navigation")
    old_hero = hero.group(0)
    if len(re.findall(r'<h1\b', old_hero)) != 1:
        raise ValueError("The original homepage hero must contain one main heading")

    # Keep the school description, motto, photo brief and recruitment anchor.
    # The complete pupil destination remains in the audience navigation below.
    story = re.sub(r'^<header\b[^>]*>',
                   '<section class="wrap section split home-hero survey-school-intro" '
                   'aria-labelledby="school-story-title">', old_hero, count=1)
    story = re.sub(r'</header>$', '</section>', story)
    story = re.sub(r'<h1\b[^>]*>', '<h2 id="school-story-title">', story, count=1)
    story = story.replace('</h1>', '</h2>', 1)
    story = re.sub(r'\s*<a\b[^>]*>Jestem uczniem</a>', '', story, count=1)

    calendar = _href(url_for, "page-3042", "#s2")
    practice = _href(url_for, "page-3042", "#s4")
    news = _href(url_for, "post-23120")
    dashboard = f'''<section id="sprawy-ucznia" class="survey-student-home" data-survey-home="true" aria-labelledby="survey-home-title">
  <div class="wrap survey-home-layout">
    <div class="survey-home-daily">
      <p class="eyebrow">ZSP nr 6 · Dla uczniów</p>
      <h1 id="survey-home-title">Szkoła na co dzień</h1>
      <ul class="survey-services" aria-describedby="survey-pending-note">
        <li data-survey-pending="plan">{icon("timetable")}<strong>Plan lekcji</strong></li>
        <li data-survey-pending="zastepstwa">{icon("changes")}<strong>Zastępstwa</strong></li>
        <li data-service="journal"><a href="{escape(JOURNAL_URL, quote=True)}">{icon("journal")}<strong>Dziennik elektroniczny</strong></a></li>
      </ul>
      <p id="survey-pending-note">Plan lekcji i zastępstwa udostępnimy po potwierdzeniu adresów przez szkołę</p>
      <nav class="survey-quick-links" aria-label="Skróty dla uczniów">
        <a data-survey-shortcut="calendar" href="{calendar}">{icon("calendar")}<span>Kalendarz</span></a>
        <a data-survey-shortcut="practice" href="{practice}">{icon("work")}<span>Praktyki</span></a>
        <a data-survey-shortcut="news" href="{news}">{icon("news")}<span>Aktualności</span></a>
      </nav>
    </div>
    <section class="survey-home-agenda" aria-labelledby="survey-home-agenda-title">
      <h2 id="survey-home-agenda-title">Najbliższe terminy</h2>
      {agenda_html}
      <a class="survey-all-dates" href="{calendar}">Cały kalendarz szkolny <span aria-hidden="true">→</span></a>
    </section>
  </div>
</section>'''
    return (markup[:hero.start()] + dashboard + "\n" + audience.group(0)
            + "\n" + story + markup[audience.end():])


CSS = """
.z6 .survey-student-home { padding: clamp(24px, 3.2vw, 48px) 0 32px; }
.z6 .survey-home-layout { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); gap: clamp(24px, 4vw, 64px); align-items: start; }
.z6 .survey-home-daily, .z6 .survey-home-agenda { min-width: 0; }
.z6 .survey-home-daily > .eyebrow { margin: 0 0 10px; font-size: .875rem; }
.z6 .survey-home-daily h1 { margin: 0 0 24px; font-size: clamp(2.15rem, 3.7vw, 3.5rem); line-height: 1.06; letter-spacing: -.035em; }
.z6 .survey-services { list-style: none; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin: 0; padding: 0; }
.z6 .survey-services li { min-width: 0; border-top: 2px solid #87917f; padding: 10px 0 0; }
.z6 .survey-services strong { display: block; font-size: 1.125rem; line-height: 1.35; font-weight: 650; overflow-wrap: anywhere; }
.z6 #survey-pending-note { margin: 14px 0 20px; color: #4a5444; font-size: .875rem; line-height: 1.45; }
.z6 .survey-quick-links { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }
.z6 .survey-quick-links a { display: flex; align-items: center; justify-content: space-between; gap: 7px; min-width: 0; min-height: 52px; padding: 11px 12px; border: 1px solid #87917f; background: #eeeee4; color: #202821; font-size: 1rem; font-weight: 650; text-decoration: none; line-height: 1.25; }
.z6 .survey-quick-links a > span:first-child { overflow-wrap: anywhere; }
.z6 .survey-quick-links a > span:last-child { flex: 0 0 auto; }
.z6 .survey-quick-links a:hover { background: #e2e8d8; border-color: #202821; text-decoration: underline; text-underline-offset: .2em; }
.z6 .survey-home-agenda { padding: 22px 26px 13px; background: #202821; color: #f7f5ef; border-top: 4px solid #e76415; }
.z6 .survey-home-agenda h2 { margin: 0 0 14px; color: inherit; font: 400 clamp(1.6rem, 2.4vw, 2rem)/1.15 Georgia, serif; letter-spacing: -.02em; }
.z6 .survey-home-agenda .survey-event { grid-template-columns: minmax(0, 1fr) auto; gap: 3px 14px; padding: 12px 0; border-top-color: #778371; }
.z6 .survey-home-agenda .survey-event-date { grid-column: 1; font-size: .875rem; color: #e1e7d8; }
.z6 .survey-home-agenda .survey-event-title { grid-column: 1; font-size: 1rem; line-height: 1.4; }
.z6 .survey-home-agenda .survey-event-download { grid-column: 2; grid-row: 1 / span 2; max-width: 95px; font-size: .875rem; line-height: 1.35; }
.z6 .survey-home-agenda a { color: inherit; }
.z6 .survey-home-agenda [data-agenda-empty] { margin: 12px 0; font-size: 1rem; }
.z6 .survey-all-dates { display: inline-flex; gap: 10px; align-items: center; min-height: 44px; margin-top: 2px; font-size: .875rem; text-decoration-thickness: 1px; text-underline-offset: .2em; }
.z6 .survey-student-home a:focus-visible { outline: 3px solid #e76415; outline-offset: 3px; }
.z6 .survey-home-agenda a:focus-visible { outline-color: #f7f5ef; }
.z6 .survey-student-home + .home-shortcuts { margin-top: 0; margin-bottom: 0; }
.z6 .survey-student-home + .home-shortcuts > a { min-height: 92px; padding-block: 16px; }
.z6 .survey-school-intro { padding-top: clamp(38px, 6vw, 80px); }
.z6 .survey-school-intro h2 { margin: 0 0 20px; font-size: clamp(3rem, 6.7vw, 6rem); line-height: .98; letter-spacing: -.055em; }
.z6 .survey-school-intro h2 span { color: #e76415; }
@media (max-width: 60rem) {
  .z6 .survey-home-layout { grid-template-columns: minmax(0, 1fr); gap: 22px; }
  .z6 .survey-home-agenda .survey-event { grid-template-columns: minmax(0, .8fr) minmax(0, 1.5fr) auto; }
  .z6 .survey-home-agenda .survey-event-date, .z6 .survey-home-agenda .survey-event-title, .z6 .survey-home-agenda .survey-event-download { grid-column: auto; grid-row: auto; }
}
@media (max-width: 35rem) {
  .z6 .survey-student-home { padding: 20px 0 24px; }
  .z6 .survey-home-layout { gap: 20px; }
  .z6 .survey-home-daily > .eyebrow { margin-bottom: 7px; }
  .z6 .survey-home-daily h1 { margin-bottom: 18px; font-size: 2rem; }
  .z6 .survey-services { gap: 10px; }
  .z6 .survey-services li { padding-top: 7px; }
  .z6 .survey-services strong { font-size: 1rem; }
  .z6 #survey-pending-note { margin: 10px 0 14px; }
  .z6 .survey-quick-links { gap: 6px; }
  .z6 .survey-quick-links a { min-height: 48px; padding: 9px 7px; gap: 3px; font-size: .875rem; }
  .z6 .survey-home-agenda { padding: 16px 16px 8px; }
  .z6 .survey-home-agenda h2 { margin-bottom: 10px; font-size: 1.5rem; }
  .z6 .survey-home-agenda .survey-event { grid-template-columns: minmax(0, 1fr) 82px; gap: 3px 12px; padding: 10px 0; }
  .z6 .survey-home-agenda .survey-event-date, .z6 .survey-home-agenda .survey-event-title { grid-column: 1; }
  .z6 .survey-home-agenda .survey-event-download { grid-column: 2; grid-row: 1 / span 2; }
  .z6 .survey-student-home + .home-shortcuts > a { min-height: 90px; padding: 14px 12px; }
  .z6 .survey-school-intro h2 { font-size: clamp(3rem, 13vw, 4.5rem); }
  html[data-home-size]:not([data-home-size="100"]) .z6 .survey-quick-links { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  html[data-home-size]:not([data-home-size="100"]) .z6 .survey-quick-links a:last-child { grid-column: 1 / -1; }
  html[data-home-size]:not([data-home-size="100"]) .z6 .survey-home-agenda .survey-event { grid-template-columns: minmax(0, 1fr); }
  html[data-home-size]:not([data-home-size="100"]) .z6 .survey-home-agenda .survey-event-download { grid-column: 1; grid-row: auto; max-width: none; justify-self: start; }
}
@media (max-width: 22rem) {
  .z6 .survey-quick-links a { justify-content: center; padding-inline: 5px; }
  .z6 .survey-quick-links a > span[aria-hidden="true"] { display: none; }
  html[data-home-size]:not([data-home-size="100"]) .z6 .survey-services { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  html[data-home-size]:not([data-home-size="100"]) .z6 .survey-services li:last-child { grid-column: 1 / -1; }
}
"""
