"""Combined weekly hours from the two reviewed school timetables."""
from html import escape
import re

from support_content import _Tree

KEY = "pedagog-i-psycholog-szkolny"
TITLE = "Pedagog i psycholog szkolny"
SPECIALISTS = ("page-297", "page-316")
DAYS = ("Poniedziałek", "Wtorek", "Środa", "Czwartek", "Piątek")


def read_hours(document):
    tree = _Tree(document)
    section, = [n for n in tree.nodes if n.attrs.get("id") == "godziny"]
    table, = [n for n in tree.descendants(section) if n.tag == "table"]
    caption, = [n for n in tree.descendants(table) if n.tag == "caption"]
    years = re.search(r"\b\d{4}/\d{4}\b", tree.text(caption))
    if not years:
        raise ValueError("Missing school year in the source timetable")
    tbody, = [n for n in tree.descendants(table) if n.tag == "tbody"]
    hours = {}
    for row in (n for n in tree.descendants(tbody) if n.tag == "tr"):
        cells = [n for n in tree.descendants(row) if n.tag in ("td", "th")]
        day, slots = (" ".join(tree.text(n).split()) for n in cells)
        day = day.capitalize()
        if day not in DAYS or day in hours:
            raise ValueError("Unknown or duplicate weekday")
        intervals = slots.split(", ")
        if not all(re.fullmatch(r"od (?:[01]?\d|2[0-3])[.:][0-5]\d do (?:[01]?\d|2[0-3])[.:][0-5]\d", s) for s in intervals):
            raise ValueError("Review the updated timetable format")
        hours[day] = intervals
    if set(hours) != set(DAYS):
        raise ValueError("Incomplete school week")
    return years.group(), hours


def render(root, items, url_for):
    schedules = []
    for key in SPECIALISTS:
        commit = items[key]["reviewed_commit"]
        if not re.fullmatch(r"[a-f0-9]{40}", commit):
            raise ValueError("Invalid school review reference")
        source = root / "projekt" / "podglady" / key / commit / "index.html"
        schedules.append(read_hours(source.read_text(encoding="utf-8")))
    (year, educator), (other_year, psychologist) = schedules
    if year != other_year:
        raise ValueError("The two timetables refer to different school years")
    rows = []
    for day in DAYS:
        cells = ["".join(f'<span>{escape(slot.replace(".", ":"))}</span>' for slot in person[day])
                 for person in (educator, psychologist)]
        rows.append(f'<tr><th scope="row">{day}</th><td>{cells[0]}</td><td>{cells[1]}</td></tr>')
    return (f'<main id="godziny-pracy" class="support-week"><div class="school-wrap">'
            f'<h1>{TITLE}</h1><table><caption>Godziny pracy w roku szkolnym {year}</caption>'
            '<thead><tr><th scope="col">Dzień</th><th scope="col">Pedagog</th>'
            '<th scope="col">Psycholog</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table><p>Psycholog przyjmuje w gabinecie pedagoga szkolnego.</p>'
            '<nav aria-label="Więcej o pomocy w szkole">'
            f'<a href="{escape(url_for(SPECIALISTS[0]), quote=True)}">Jak pomaga pedagog</a>'
            f'<a href="{escape(url_for(SPECIALISTS[1]), quote=True)}">Jak pomaga psycholog</a>'
            '</nav></div></main>')


CSS = """
body:has(.support-week){margin:0;color:#183d35;background:#f7f5ef;font-family:Arial,Helvetica,sans-serif}
.support-week{padding:clamp(1.25rem,3vw,2.7rem) 0 3rem}
.support-week .school-wrap{max-width:62rem}
.support-week h1{margin:0 0 .65rem;font:400 clamp(1.8rem,4vw,3.8rem)/1.07 Georgia,serif;letter-spacing:-.025em}
.support-week table{width:100%;border-collapse:collapse;table-layout:fixed;text-align:left;background:#fff;font-size:clamp(.875rem,2vw,1.08rem)}
.support-week caption{text-align:left;padding:.3rem 0 1.1rem;background:#f7f5ef;font-weight:600}
.support-week th,.support-week td{padding:.75rem 1rem;border-bottom:1px solid #d5ddd8;vertical-align:top}
.support-week thead{color:#fff;background:#183d35;border-top:4px solid #e76415}
.support-week thead th:first-child{width:25%}
.support-week tbody tr:nth-child(even){background:#f0f3ed}
.support-week td span{display:block;line-height:1.55;font-variant-numeric:tabular-nums}
.support-week p{line-height:1.5}
.support-week nav{display:flex;flex-wrap:wrap;gap:.5rem 1.5rem}
.support-week nav a{display:inline-flex;align-items:center;min-height:44px;color:inherit;font-weight:bold;text-underline-offset:.2em}
.support-week a:focus-visible{outline:3px solid #e76415;outline-offset:3px}
@media(max-width:36rem){.support-week .school-wrap{width:calc(100% - 1.5rem)}.support-week th,.support-week td{padding:.55rem .32rem}.support-week thead th:first-child{width:26%}.support-week td span{line-height:1.38}.support-week td span+span{margin-top:.25rem}}
"""
