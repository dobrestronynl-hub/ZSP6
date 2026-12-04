"""Student task layout for the already redacted page-3042 main fragment.

Integration: render_students(markup, url_for, agenda_html), then load
STUDENTS_CSS after the existing page stylesheet. The caller supplies the
confirmed agenda and its local downloadable ICS files. This module has no I/O,
JavaScript, tracking, publication or calendar-generation behavior.

All seven source sections and their anchors survive. Only the obsolete intro
is replaced; the source sections are regrouped and dated material is labelled.
The two statute URLs are the documents linked from the reviewed page-2906.
"""

from html import escape
from school_icons import icon
from school_shortcuts import JOURNAL_URL
import re
from urllib.parse import urlsplit

from declaration_privacy import validate_public_copy
from support_content import _Tree


STATUTES = (
    ("Statut Technikum nr 5",
     "https://zsp6tom.pl/wp-content/uploads/2026/11/STATUT-TECHNIKUM.docx"),
    ("Statut Liceum Sztuk Plastycznych",
     "https://zsp6tom.pl/wp-content/uploads/2026/11/STATUT-Liceum-Sztuk-Plastycznych-im.-S.-Wyspianskiego.docx"),
)


def _one(nodes, label):
    if len(nodes) != 1:
        raise ValueError("Student layout: expected one " + label)
    return nodes[0]


def _raw(tree, node):
    return tree.markup[node.start:node.end]


def _opening(tree, node, classes=(), attrs=None):
    attributes = dict(node.attrs)
    attributes["class"] = " ".join(dict.fromkeys(
        attributes.get("class", "").split() + list(classes)))
    attributes.update(attrs or {})
    return "<" + node.tag + "".join(
        " " + name if value is None else
        ' ' + name + '="' + escape(value, quote=True) + '"'
        for name, value in attributes.items()
    ) + ">"


def _local_link(url_for, key, label):
    address = url_for(key)
    parsed = urlsplit(address)
    if not address or parsed.scheme or parsed.netloc or parsed.query or "\\" in address:
        raise ValueError("Student layout: a local school route is required")
    return '<a href="' + escape(address, quote=True) + '">' + escape(label) + '</a>'


def _check_agenda(markup):
    tree = _Tree(markup)
    allowed = {"div", "ul", "ol", "li", "time", "span", "a", "p", "strong", "em", "br"}
    if not tree.nodes or any(n.tag not in allowed for n in tree.nodes):
        raise ValueError("Student layout: provide the prepared agenda fragment")
    if not any("survey-agenda" in n.attrs.get("class", "").split() for n in tree.nodes):
        raise ValueError("Student layout: agenda wrapper is missing")
    links = [n for n in tree.nodes if n.tag == "a"]
    if not links or not any(n.tag == "time" for n in tree.nodes):
        raise ValueError("Student layout: confirmed dates and calendar downloads are required")
    for node in tree.nodes:
        if any(name.lower().startswith("on") or name in {"style", "src", "srcset"}
               for name in node.attrs):
            raise ValueError("Student layout: agenda must contain static markup only")
    for link in links:
        address = link.attrs.get("href", "")
        parsed = urlsplit(address)
        if ("download" not in link.attrs or not address or parsed.scheme or parsed.netloc
                or parsed.query or parsed.fragment or "\\" in address
                or not parsed.path.lower().endswith(".ics")):
            raise ValueError("Student layout: agenda links must download local ICS files")


def _decorate_section(tree, node, label, status):
    opening = _opening(tree, node, ("student-section",), {"data-student-status": status})
    return (opening + '<p class="student-kicker">' + escape(label) + '</p>'
            + tree.markup[node.opening_end:node.end])


def _mark_past_calendar_row(markup):
    """Label the exact historic row without changing its source date or text."""
    tree = _Tree(markup)
    rows = [n for n in tree.nodes if n.tag == "tr"]
    matches = [n for n in rows if re.search(r"\b1\s+września\s+2026\b", tree.text(n))]
    if len(matches) != 1:
        raise ValueError("Student layout: review the changed start-of-year date")
    row = matches[0]
    cells = [n for n in tree.descendants(row) if n.tag == "td"]
    if len(cells) != 2:
        raise ValueError("Student layout: review the changed calendar table")
    cell = cells[-1]
    closing = markup.rfind("</", cell.opening_end, cell.end)
    badge = '<span class="student-date-status">Termin minął</span>'
    result = markup[:closing] + badge + markup[closing:]
    opening = _opening(tree, row, ("student-past-date",), {"data-student-period": "past"})
    return result[:row.start] + opening + result[row.opening_end:]


def render_students(markup, url_for, agenda_html):
    """Return a dedicated student layout from an already anonymised main.

    Call after redact_student and redact_declaration, not on raw WordPress.
    url_for supplies internal Contact and Dla maturzystów routes. agenda_html
    is the caller's confirmed <div class="survey-agenda"> with time elements
    and local <a download href="...ics"> links. Dates are never inferred here.
    Source timing labels refer to the reviewed state of 3 December 2026.
    """
    validate_public_copy("page-3042", markup)
    _check_agenda(agenda_html)
    tree = _Tree(markup)
    main = _one([n for n in tree.nodes if n.tag == "main"], "main element")
    if main.attrs.get("data-survey-students") == "1":
        return markup
    ids_before = {n.attrs["id"] for n in tree.nodes if "id" in n.attrs}
    sections = {ident: _one([n for n in tree.nodes if n.tag == "section"
                            and n.attrs.get("id") == ident], ident)
                for ident in ("s0", "s1", "s2", "s3", "s4", "s5", "s6")}
    if not all(token in tree.text(sections["s0"]) for token in ("496", "354", "9,00")):
        raise ValueError("Student layout: complete redacted duplicate-photo instructions are required")
    if not all(token in tree.text(sections["s1"]) for token in ("250", "350", "3,5", "4,5")):
        raise ValueError("Student layout: complete redacted candidate-photo instructions are required")
    parent = sections["s0"].parent
    if parent is None or any(n.parent is not parent for n in sections.values()):
        raise ValueError("Student layout: source sections must share a container")
    direct = [n for n in tree.nodes if n.parent is parent]
    if {n.start for n in direct} != {n.start for n in sections.values()}:
        raise ValueError("Student layout: new source content requires explicit placement")
    parent_close = markup.rfind("</", parent.opening_end, parent.end)
    remaining = markup[parent.opening_end:parent_close]
    for node in sorted(sections.values(), key=lambda n: n.start, reverse=True):
        start, end = node.start-parent.opening_end, node.end-parent.opening_end
        remaining = remaining[:start] + remaining[end:]
    if re.sub(r"<!--[\s\S]*?-->", "", remaining).strip():
        raise ValueError("Student layout: unplaced source text requires review")
    intro = _one([n for n in tree.nodes if n.tag == "header"
                  and "page-intro" in n.attrs.get("class", "").split()], "source intro")
    if any("id" in n.attrs for n in [intro] + tree.descendants(intro)):
        raise ValueError("Student layout: preserve new intro anchors before replacing it")

    shortcuts = (("s2", "Kalendarz"), ("s4", "Praktyki"),
                 ("student-documents", "Statuty i dokumenty"),
                 ("s6", "Podania"), ("s0", "Legitymacje i zdjęcia"), ("s5", "Egzaminy"))
    quick_links = "".join('<li><a href="#' + key + '">' + label + '</a></li>'
                          for key, label in shortcuts)
    services = "".join(
        '<article class="student-service" data-survey-pending="' + value
        + '" data-service="' + service + '" data-status="unconfirmed">'
        '<h3>' + title + '</h3></article>'
        for value, service, title in (
            ("plan", "timetable", "Plan lekcji"),
            ("zastepstwa", "substitutions", "Zastępstwa"),

        )
    )
    services += ('<article class="student-service" data-service="journal" data-status="published">'
                 f'<h3><a href="{escape(JOURNAL_URL, quote=True)}">{icon("journal")} Dziennik elektroniczny</a></h3></article>')
    new_intro = (
        '<header class="student-shell student-intro">'
        '<h1>Dla uczniów</h1><p class="lead">Terminy, dokumenty i sprawy do załatwienia w szkole.</p>'
        '<nav class="student-shortcuts" data-student-shortcuts aria-label="Skróty dla ucznia"><ul>'
        + quick_links + '</ul></nav></header>'
        '<div class="student-shell student-overview">'
        '<section id="student-upcoming" class="student-upcoming" aria-labelledby="student-upcoming-title">'
        '<h2 id="student-upcoming-title">Najbliższe terminy</h2>' + agenda_html
        + '<p class="student-calendar-note">Plik kalendarza możesz zapisać i zaimportować w swojej aplikacji. '
        'Nie włącza automatycznych aktualizacji.</p></section>'
        '<section id="student-daily" class="student-daily" aria-labelledby="student-daily-title">'
        '<h2 id="student-daily-title">Na co dzień</h2><p id="student-daily-status" class="student-service-note">'
        'Adresy planu lekcji i zastępstw czekają na potwierdzenie szkoły.</p>'
        '<div class="student-services" aria-describedby="student-daily-status">'
        + services + '</div></section></div>'
    )
    rendered = {}
    for ident, label, status in (
        ("s0", "Instrukcja • aktualną opłatę potwierdź w sekretariacie", "check-current-fee"),
        ("s1", "Dla kandydatów • odrębne parametry zdjęcia", "candidate-instruction"),
        ("s2", "Opublikowany kalendarz • 2026/2027", "published"),
        ("s3", "Propozycje • niepotwierdzone dni wolne", "proposal"),
        ("s4", "Harmonogram • terminy bieżące i archiwalne", "mixed"),
        ("s5", "Egzaminy • informacje i przygotowanie", "published-material"),
        ("s6", "Pliki do pobrania", "documents"),
    ):
        rendered[ident] = _decorate_section(tree, sections[ident], label, status)
    rendered["s2"] = _mark_past_calendar_row(rendered["s2"])
    rendered["s3"] = rendered["s3"].replace(
        '<p><strong>14 października 2026 r.</strong></p>',
        '<p class="student-past-date"><strong>14 października 2026 r.</strong>'
        '<span class="student-date-status">Propozycja archiwalna — data minęła</span></p>',
    )
    statute_links = "".join(
        '<li><a href="' + escape(address, quote=True) + '"><span>' + escape(label)
        + '</span><span class="student-file-type">DOCX</span></a></li>'
        for label, address in STATUTES)
    documents = (
        '<section id="student-documents" class="student-section student-statutes">'
        '<p class="student-kicker">Dokumenty szkoły</p><h2>Statuty</h2>'
        '<p>Wybierz dokument swojej szkoły.</p><ul class="student-document-list">'
        + statute_links + '</ul><p class="student-calendar-note">Pliki opublikowane przez szkołę w listopadzie 2026 roku.</p>'
        + '</section>'
    )
    exam_link = ('<p class="student-exam-link">'
                 + _local_link(url_for, "page-2889", "Informacje dla maturzystów") + '</p>')
    last_section_end = rendered["s5"].rfind("</section>")
    rendered["s5"] = rendered["s5"][:last_section_end] + exam_link + rendered["s5"][last_section_end:]
    # Keep every original section, including both independent photo instructions.
    new_body = (
        _opening(tree, parent, ("student-shell", "student-body"))
        + '<div class="student-calendar-grid">' + rendered["s2"]
        + '<div class="student-date-side">' + rendered["s4"] + rendered["s3"] + '</div></div>'
        + '<div class="student-documents-grid">' + documents + rendered["s6"] + '</div>'
        + '<div class="student-photo-grid">' + rendered["s0"] + rendered["s1"] + '</div>'
        + rendered["s5"] + markup[parent_close:parent.end]
    )
    edits = [(intro.start, intro.end, new_intro), (parent.start, parent.end, new_body),
             (main.start, main.opening_end,
              _opening(tree, main, ("survey-students",), {"data-survey-students": "1"}))]
    result = markup
    for start, end, replacement in sorted(edits, reverse=True):
        result = result[:start] + replacement + result[end:]
    output = _Tree(result)
    ids_after = [n.attrs["id"] for n in output.nodes if "id" in n.attrs]
    if not ids_before.issubset(set(ids_after)) or len(ids_after) != len(set(ids_after)):
        raise ValueError("Student layout: missing or duplicate source anchor")
    if len([n for n in output.nodes if n.tag == "h1"]) != 1:
        raise ValueError("Student layout: expected exactly one page heading")
    validate_public_copy("page-3042", result)
    return result


STUDENTS_CSS = r"""
.survey-students{--student-ink:#19271f;--student-muted:#4d5b52;--student-line:#c9d1c9;--student-paper:#fff;--student-soft:#f1f4ef;--student-orange:#e76415;color:var(--student-ink);background:var(--student-soft);padding-bottom:32px}
.survey-students .student-shell{width:min(1180px,calc(100% - 48px));max-width:1180px;margin-inline:auto;min-width:0}
.survey-students .student-intro{padding:42px 0 26px}
.survey-students .student-intro h1{font-family:inherit;font-weight:750;font-size:clamp(2.4rem,5vw,4rem);line-height:1.04;letter-spacing:-.04em;margin:0 0 16px}
.survey-students .student-intro .lead{max-width:48rem;font-size:1.125rem;margin:0;line-height:1.55}
.survey-students .student-shortcuts ul{display:flex;flex-wrap:wrap;list-style:none;padding:0;margin:24px 0 0;gap:8px}
.survey-students .student-shortcuts li{padding:0;margin:0}
.survey-students .student-shortcuts a{display:flex;align-items:center;min-height:44px;padding:10px 16px;background:var(--student-paper);border:1px solid var(--student-line);border-radius:4px;color:var(--student-ink);font-weight:650;font-size:1rem;text-decoration:none;line-height:1.35}
.survey-students .student-shortcuts a:hover{border-color:var(--student-ink);background:#e8eee6}
.survey-students a:focus-visible{outline:3px solid var(--student-ink);outline-offset:4px}
.survey-students .student-overview{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:24px;align-items:start;margin-bottom:32px}
.survey-students .student-upcoming,.survey-students .student-daily{min-width:0;background:var(--student-paper);border:1px solid var(--student-line);padding:26px;border-radius:6px}
.survey-students .student-upcoming{border-top:5px solid var(--student-orange);padding-top:22px}
.survey-students .student-overview h2{font-family:inherit;font-weight:700;font-size:1.6rem;letter-spacing:-.025em;line-height:1.2;margin:0 0 16px}
.survey-students .student-kicker{font-size:.875rem;line-height:1.5;font-weight:650;color:var(--student-muted);margin:0 0 10px}
.survey-students .student-calendar-note,.survey-students .student-service-note{font-size:.9375rem;color:var(--student-muted);line-height:1.5;margin:16px 0 0}
.survey-students .student-service-note{margin-top:-4px;margin-bottom:18px}
.survey-students .survey-agenda ul,.survey-students .survey-agenda ol{list-style:none;padding:0;margin:0}
.survey-students .survey-agenda [hidden]{display:none!important}
.survey-students .survey-agenda li{padding:16px 0;border-top:1px solid var(--student-line);margin:0;display:grid;grid-template-columns:minmax(0,1fr) auto;column-gap:18px;row-gap:8px;align-items:center}
.survey-students .survey-agenda time{display:block;font-weight:750;line-height:1.4;font-size:1rem}
.survey-students .survey-agenda li>span{display:block;grid-column:1;line-height:1.5;font-size:1rem}
.survey-students .survey-agenda a[download]{grid-column:2;grid-row:1 / span 2;display:flex;align-items:center;justify-content:center;min-height:44px;padding:10px 12px;max-width:12rem;border-radius:4px;color:var(--student-ink);background:var(--student-orange);font-weight:700;font-size:.9375rem;line-height:1.35;text-decoration:none;text-align:center}
.survey-students .survey-agenda a[download]:hover{background:#f27b34}
.survey-students .student-services{display:grid;gap:0}
.survey-students .student-service{border-top:1px solid var(--student-line);padding:15px 0;min-width:0}
.survey-students .student-service:last-child{padding-bottom:0}
.survey-students .student-service h3{font-family:inherit;font-weight:700;font-size:1.0625rem;line-height:1.4;margin:0;align-self:center}
.survey-students .student-body{display:grid;gap:24px}
.survey-students .student-calendar-grid{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:24px;align-items:start}
.survey-students .student-date-side{display:grid;gap:24px;min-width:0}
.survey-students .student-documents-grid,.survey-students .student-photo-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px;align-items:start}
.survey-students .student-body .student-section{background:var(--student-paper);border:1px solid var(--student-line);border-radius:6px;padding:26px;min-width:0;margin:0;scroll-margin-top:24px}
.survey-students .student-body .student-section>h2{font-family:inherit;font-weight:700;font-size:1.6rem;line-height:1.25;letter-spacing:-.025em;margin:0 0 20px;max-width:none}
.survey-students .student-body .student-section h3{font-family:inherit;font-weight:700;font-size:1.125rem;line-height:1.4;margin:24px 0 12px}
.survey-students .student-body .student-section p,.survey-students .student-body .student-section li{font-size:1rem;line-height:1.65;overflow-wrap:anywhere}
.survey-students .student-body .student-section>p{margin:0 0 16px}
.survey-students .student-body .student-section>.student-kicker{font-size:.875rem;line-height:1.5;margin:0 0 10px}
.survey-students .student-body .student-section a{color:#24533b;text-underline-offset:3px;text-decoration-thickness:1px}
.survey-students .student-body .student-section .notice{max-width:none;padding:16px 18px;margin:20px 0;background:#f1f4ef;border-left:3px solid #6b826e}
.survey-students .student-body .student-section .notice p{font-size:.9375rem;line-height:1.6;margin:0}
.survey-students .student-body [data-student-status="proposal"]{border-top:4px solid #aa761e;padding-top:23px}
.survey-students .student-body [data-student-status="proposal"] .notice{background:#fff5df;border-color:#aa761e}
.survey-students .student-body .table-scroll{margin:18px 0 0;max-width:100%;overflow:auto}
.survey-students .student-body table{width:100%;border-collapse:collapse;line-height:1.5}
.survey-students .student-body th,.survey-students .student-body td{padding:12px 10px;font-size:.9375rem;vertical-align:top;overflow-wrap:anywhere;border-bottom:1px solid var(--student-line)}
.survey-students .student-body th{color:#fff;background:var(--student-ink);font-weight:650}
.survey-students .student-body td:first-child{width:45%}
.survey-students .student-body td p{font-size:.9375rem;line-height:1.5;margin:0 0 12px}
.survey-students .student-body td p:last-child{margin-bottom:0}
.survey-students .student-body .student-past-date{background:#eef1ed;color:var(--student-muted)}
.survey-students .student-date-status{display:block;font-size:.875rem;line-height:1.4;font-weight:500;margin-top:8px;color:var(--student-muted)}
.survey-students .student-body p.student-past-date{padding:12px 14px;border-radius:3px}
.survey-students .student-body .student-document-list{list-style:none;padding:0;margin:20px 0}
.survey-students .student-document-list li{margin:0;border-top:1px solid var(--student-line)}
.survey-students .student-document-list li:last-child{border-bottom:1px solid var(--student-line)}
.survey-students .student-document-list a{display:flex;align-items:center;justify-content:space-between;gap:18px;min-height:60px;padding:14px 0;font-weight:650}
.survey-students .student-file-type{flex-shrink:0;font-size:.875rem;font-weight:500;color:var(--student-muted)}
.survey-students .student-body #s6 p{padding:14px 0;border-top:1px solid var(--student-line);margin:0;display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center}
.survey-students .student-body #s6 p>a{min-height:44px;display:inline-flex;align-items:center}
.survey-students .student-body #s6 p>a:first-child{flex:1 1 200px}
.survey-students .student-body #s6 p>a:last-child{font-weight:650}
.survey-students .student-body #s6>.student-kicker{border:0;display:block;padding:0;margin-bottom:10px}
.survey-students .student-body #s5>p:not(.student-kicker){max-width:70ch}
.survey-students .student-body .student-exam-link a{display:inline-flex;min-height:44px;align-items:center;font-weight:650}
.survey-students .source-foot{width:min(1180px,calc(100% - 48px));max-width:1180px;margin-inline:auto;padding-top:28px}
.survey-students .source-foot a{display:inline-flex;align-items:center;min-height:44px;font-size:1rem;color:#24533b}
@media(max-width:980px){
 .survey-students .student-overview,.survey-students .student-calendar-grid{grid-template-columns:1fr}
 .survey-students .student-date-side{grid-template-columns:repeat(2,minmax(0,1fr))}
 .survey-students .student-services{grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
 .survey-students .student-service{padding:14px 0 0}
}
@media(max-width:700px){
 .survey-students .student-shell,.survey-students .source-foot{width:calc(100% - 32px)}
 .survey-students .student-intro{padding-block:30px 22px}
 .survey-students .student-shortcuts ul{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
 .survey-students .student-shortcuts a{font-size:.9375rem;padding:10px 12px;height:100%}
 .survey-students .student-overview,.survey-students .student-body,.survey-students .student-date-side,.survey-students .student-photo-grid,.survey-students .student-documents-grid,.survey-students .student-calendar-grid{grid-template-columns:1fr;gap:18px}
 .survey-students .student-services{display:block}
 .survey-students .student-service{padding:14px 0}
 .survey-students .student-upcoming,.survey-students .student-daily,.survey-students .student-body .student-section{padding:20px}
 .survey-students .student-body .student-section>h2,.survey-students .student-overview h2{font-size:1.4rem}
 .survey-students .student-body .student-section .notice{padding:14px}
 .survey-students .survey-agenda li{grid-template-columns:1fr}
 .survey-students .survey-agenda a[download]{grid-column:1;grid-row:auto;justify-self:start;max-width:none}
 .survey-students .student-body th,.survey-students .student-body td{padding:10px 8px}
}
@media(max-width:380px){
 .survey-students .student-upcoming,.survey-students .student-daily,.survey-students .student-body .student-section{padding:16px}
}
@media(prefers-contrast:more){.survey-students{--student-muted:#19271f;--student-line:#19271f}.survey-students .student-body .student-section a,.survey-students .source-foot a{color:#102a1b}}
@media print{.survey-students{background:#fff}.survey-students .student-shell{width:100%}.survey-students .student-overview,.survey-students .student-calendar-grid,.survey-students .student-date-side,.survey-students .student-documents-grid,.survey-students .student-photo-grid{display:block}.survey-students .student-section{break-inside:avoid;margin-bottom:20px}.survey-students .student-shortcuts,.survey-students .student-daily{display:none}}
"""
