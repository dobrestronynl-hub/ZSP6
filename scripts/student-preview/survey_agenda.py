"""Upcoming dates drawn from the school's published 2026/27 student calendar."""
from datetime import date, timedelta
from html import escape

# End dates here are inclusive, just as on the school calendar.
EVENTS = (
    ("praktyki-grudzien", "2026-12-14", "2026-12-14", "Zakończenie grudniowego terminu praktyk", "14 grudnia 2026"),
    ("przerwa-swiateczna", "2026-12-23", "2026-12-31", "Zimowa przerwa świąteczna", "od 23 do 31 grudnia 2026"),
    ("egzaminy-zimowe", "2027-01-05", "2027-01-21", "Zimowa sesja egzaminów zawodowych", "od 5 do 21 stycznia 2027"),
    ("teoria-zimowa", "2027-01-08", "2027-01-08", "Część teoretyczna egzaminu zawodowego", "8 stycznia 2027"),
    ("ferie", "2027-01-18", "2027-01-29", "Ferie zimowe", "od 18 do 29 stycznia 2027"),
    ("egzaminy-zimowe-dodatkowe", "2027-01-28", "2027-01-29", "Dodatkowy termin egzaminu zawodowego", "od 28 do 29 stycznia 2027"),
    ("przerwa-wiosenna", "2027-03-25", "2027-03-30", "Wiosenna przerwa świąteczna", "od 25 do 30 marca 2027"),
    ("dyplom-historia-a", "2027-04-15", "2027-04-16", "Egzamin dyplomowy LSP z historii sztuki", "od 15 do 16 kwietnia 2027"),
    ("dyplom-historia-b", "2027-04-19", "2027-04-20", "Egzamin dyplomowy LSP z historii sztuki", "od 19 do 20 kwietnia 2027"),
    ("dyplom-praktyczny-a", "2027-04-21", "2027-04-21", "Część praktyczna egzaminu dyplomowego LSP", "21 kwietnia 2027"),
    ("dyplom-praktyczny-b", "2027-04-23", "2027-04-23", "Część praktyczna egzaminu dyplomowego LSP", "23 kwietnia 2027"),
    ("klasy-programowo-najwyzsze", "2027-04-30", "2027-04-30", "Zakończenie zajęć klas maturalnych", "30 kwietnia 2027"),
    ("matury", "2027-05-04", "2027-05-31", "Egzaminy maturalne", "od 4 do 31 maja 2027"),
    ("egzaminy-letnie", "2027-06-01", "2027-06-21", "Letnia sesja egzaminów zawodowych", "od 1 do 21 czerwca 2027"),
    ("zakonczenie-zajec", "2027-06-25", "2027-06-25", "Zakończenie zajęć dydaktycznych", "25 czerwca 2027"),
    ("egzaminy-letnie-dodatkowe", "2027-06-28", "2027-06-29", "Dodatkowy termin egzaminu zawodowego", "od 28 do 29 czerwca 2027"),
    ("ferie-letnie", "2027-06-28", "2027-08-31", "Ferie letnie", "od 28 czerwca do 31 sierpnia 2027"),
)

def calendar_file(slug, start, end, title):
    exclusive_end = date.fromisoformat(end) + timedelta(days=1)
    summary = title.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//ZSP6//Kalendarz szkolny//PL",
             "CALSCALE:GREGORIAN", "BEGIN:VEVENT", f"UID:2026-27-{slug}@zsp6tom.pl",
             "DTSTAMP:20261203T000000Z", "DTSTART;VALUE=DATE:" + start.replace("-", ""),
             "DTEND;VALUE=DATE:" + exclusive_end.strftime("%Y%m%d"), "SUMMARY:" + summary,
             "END:VEVENT", "END:VCALENDAR"]
    if any(len(line.encode("utf-8")) > 75 for line in lines):
        raise ValueError(f"{slug}: fold long iCalendar lines before export")
    return ("\r\n".join(lines) + "\r\n").encode("utf-8")

def render_agenda(publish):
    rows = []
    for index, (slug, start, end, title, display) in enumerate(EVENTS):
        path = publish(slug + ".ics", calendar_file(slug, start, end, title))
        hidden = " hidden" if index >= 2 else ""
        rows.append(f'<li class="survey-event" data-event-start="{start}" data-event-end="{end}"{hidden}>'
                    f'<time class="survey-event-date" datetime="{start}">{escape(display)}</time>'
                    f'<span class="survey-event-title">{escape(title)}</span>'
                    f'<a class="survey-event-download" download href="{escape(path, quote=True)}" '
                    f'aria-label="Dodaj do kalendarza: {escape(title, quote=True)}">Dodaj do kalendarza</a></li>')
    return ('<div class="survey-agenda"><ul>' + "".join(rows) + '</ul>'
            '<p data-agenda-empty hidden>W opublikowanym kalendarzu roku 2026/2027 nie ma kolejnych terminów.</p></div>')

AGENDA_JS = """
(() => {
  const format = new Intl.DateTimeFormat('sv-SE', {timeZone: 'Europe/Warsaw', year: 'numeric', month: '2-digit', day: '2-digit'});
  function refresh() {
    const today = format.format(new Date());
    for (const agenda of document.querySelectorAll('.survey-agenda')) {
      let count = 0;
      for (const row of agenda.querySelectorAll('[data-event-end]')) {
        row.hidden = row.dataset.eventEnd < today || count >= 2;
        if (!row.hidden) count++;
      }
      agenda.querySelector('[data-agenda-empty]').hidden = count !== 0;
    }
  }
  refresh();
  window.addEventListener('pageshow', refresh);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) refresh(); });
})();
"""

AGENDA_CSS = """
.survey-agenda ul { list-style:none; margin:0; padding:0; }
.survey-agenda .survey-event { display:grid; grid-template-columns:minmax(0, .85fr) minmax(0, 1.65fr) auto; gap:.3rem 1rem; align-items:center; padding:.75rem 0; border-top:1px solid currentColor; }
.survey-agenda [hidden] { display:none !important; }
.survey-event-date { font-variant-numeric:tabular-nums; }
.survey-event-title { font-weight:650; }
.survey-event-download { display:inline-flex; align-items:center; min-height:44px; color:inherit; text-decoration:underline; text-underline-offset:.2em; }
@media (max-width:45rem) {
 .survey-agenda .survey-event { grid-template-columns:minmax(0,1fr); gap:.125rem; }
 .survey-agenda .survey-event-download { justify-self:start; }
}
"""

