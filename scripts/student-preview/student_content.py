"""Preserve practical instructions without payment, cohort or health-data details.

Input must be the full reviewed main, before the former section-wide replacement.
Only page-3042 and page-2906 are changed. This module has no I/O or deployment code.
Public source facts were checked on 2026-12-03; historical amounts are not asserted
to be current charges. Contact details are reached through the Contact page.
"""

from html import escape, unescape
from html.parser import HTMLParser
import re

_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
         "meta", "param", "source", "track", "wbr"}
_BANK = re.compile(r"(?<!\d)(?:PL\s*)?\d{2}(?:[\s\u00a0-]*\d{4}){6}(?!\d)")
_EMAIL = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")
_PHONE = re.compile(r"(?<![\w\d])(?:\+48[\s-]*)?(?:\d[\s-]*){8}\d(?![\w\d])")


class _Node:
    def __init__(self, tag, attrs, start, opening_end, parent):
        self.tag, self.attrs = tag, dict(attrs)
        self.start, self.opening_end, self.end = start, opening_end, opening_end
        self.parent = parent


class _Tree(HTMLParser):
    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.markup, self.nodes, self.stack = markup, [], []
        self.offsets = [0] + [m.end() for m in re.finditer("\n", markup)]
        self.feed(markup)
        self.close()

    def _offset(self):
        line, column = self.getpos()
        return self.offsets[line - 1] + column

    def handle_starttag(self, tag, attrs):
        start = self._offset()
        node = _Node(tag, attrs, start, start + len(self.get_starttag_text()),
                     self.stack[-1] if self.stack else None)
        self.nodes.append(node)
        if tag not in _VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in _VOID:
            self.stack.pop()

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index].tag == tag:
                end = self.markup.find(">", self._offset()) + 1
                for node in self.stack[index:]:
                    node.end = end
                del self.stack[index:]
                break

    def text(self, node):
        return re.sub(r"\s+", " ", unescape(re.sub(
            r"<[^>]*>", " ", self.markup[node.start:node.end]))).strip()

    def section(self, ident):
        found = [n for n in self.nodes if n.tag == "section" and n.attrs.get("id") == ident]
        if len(found) != 1:
            raise ValueError(f"Student content: expected one source section {ident}")
        return found[0]

    def within(self, parent, tag=None):
        return [n for n in self.nodes if n.start > parent.start and n.end <= parent.end
                and (tag is None or n.tag == tag)]


def _link(url, label):
    return '<a href="' + escape(url, quote=True) + '">' + escape(label) + '</a>'


def _inner(tree, node, content):
    closing = tree.markup.rfind("</", node.opening_end, node.end)
    if closing < node.opening_end:
        raise ValueError("Student content: malformed replacement element")
    return (node.start, node.end, tree.markup[node.start:node.opening_end]
            + content + tree.markup[closing:node.end])


def _notice(tree, section, marker, content):
    if any(n.attrs.get("data-student-note") == marker for n in tree.within(section)):
        return None
    notice = '<aside class="notice" data-student-note="' + marker + '"><p>' + content + '</p></aside>'
    existing = [n for n in tree.within(section, "aside") if "notice" in n.attrs.get("class", "").split()]
    if existing:
        old = existing[0]
        return (old.start, old.end, notice)
    headings = tree.within(section, "h2")
    if not headings:
        raise ValueError("Student content: instruction heading missing")
    return (headings[0].end, headings[0].end, notice)


def _apply(markup, patches):
    patches = sorted((p for p in patches if p is not None), reverse=True)
    for (start, end, _), (_, previous_end, _) in zip(patches, patches[1:]):
        if previous_end > start:
            raise ValueError("Student content: overlapping redactions")
    for start, end, replacement in patches:
        markup = markup[:start] + replacement + markup[end:]
    return markup


def _private_contacts(markup, contact):
    tree = _Tree(markup)
    patches = []
    for node in tree.nodes:
        if node.tag != "a":
            continue
        href = unescape(node.attrs.get("href", ""))
        if not href.lower().startswith(("mailto:", "tel:")) and not _EMAIL.search(tree.text(node)):
            continue
        patches.append((node.start, node.end, _link(contact, "Kontakt z sekretariatem")))
    markup = _apply(markup, patches)
    # Operate on text only, never on document URLs or image dimensions/attributes.
    chunks = re.split(r"(<[^>]*>)", markup)
    for index in range(0, len(chunks), 2):
        value = unescape(chunks[index])
        value = _PHONE.sub("kontakt przez szkołę", value)
        chunks[index] = _EMAIL.sub(lambda _: _link(contact, "Kontakt z sekretariatem"),
                                   escape(value, quote=False))
    return "".join(chunks)


def redact_student(key, markup, url_for):
    """Return useful instructions without the specifically rejected sensitive parts.

    Unknown account data anywhere in the resulting HTML raises a value-free
    exception. Existing anchors, documents, photo requirements and non-sensitive
    steps remain; detailed identification and health-record requests do not.
    Calls on another key are intentionally a no-op.
    """
    if key not in {"page-3042", "page-2906"}:
        return markup
    tree = _Tree(markup)
    before_ids = {n.attrs["id"] for n in tree.nodes if "id" in n.attrs}
    contact = url_for("page-318")
    patches = []
    if key == "page-3042":
        duplicate, candidate = tree.section("s0"), tree.section("s1")
        if not all(token in tree.text(duplicate) for token in ("496", "354", "9,00")) or not all(
                token in tree.text(candidate) for token in ("250", "350", "Badania wstępne")):
            raise ValueError("page-3042: pass the complete reviewed instructions before minimisation")
        for paragraph in tree.within(duplicate, "p"):
            text = tree.text(paragraph)
            if _BANK.search(text) or re.search(r"Opłatę wnosi się na rachunek|Numer konta", text, re.I):
                patches.append(_inner(tree, paragraph,
                    "Aktualne dane do wpłaty uzyskasz w sekretariacie. " + _link(contact, "Kontakt ze szkołą")))
            elif text.startswith("W tytule przelewu"):
                patches.append(_inner(tree, paragraph,
                    "Przed wykonaniem płatności potwierdź w sekretariacie wymagany opis wpłaty."))
        for paragraph in tree.within(candidate, "p"):
            text = tree.text(paragraph)
            if _EMAIL.search(text):
                photo_instruction = text.split(", należy wysłać", 1)[0]
                if not all(token in photo_instruction for token in ("250", "350", "3,5", "4,5")):
                    raise ValueError("page-3042: photo contact instruction requires review; value omitted")
                patches.append(_inner(tree, paragraph, escape(photo_instruction) + ". "
                    "Sposób dostarczenia fotografii potwierdź w sekretariacie. "
                    + _link(contact, "Kontakt z sekretariatem")))
            elif text.startswith("Wykonuje tylko"):
                patches.append(_inner(tree, paragraph,
                    "Skierowanie na wymagane badania medycyny pracy uzyskasz w szkole. "
                    "Sposób umówienia badań i dalsze kroki potwierdź w sekretariacie. "
                    + _link(contact, "Kontakt ze szkołą")))
            elif text.startswith("W tytule maila"):
                patches.append(_inner(tree, paragraph,
                    "Sposób przekazania przygotowanego zdjęcia potwierdź w sekretariacie."))
            elif (text.startswith("Zdjęcie –") or text.startswith("plastyk, foto,")
                  or text.startswith("Np.")):
                patches.append((paragraph.start, paragraph.end, ""))
        calendar = tree.section("s2")
        cohort_prefix = re.compile(r"\b(?:[1-5]|[IVX]{1,3})\s*[A-Z][A-Za-z]*(?:\s*[ab])?\s*:\s*")
        for paragraph in tree.within(calendar, "p"):
            text = tree.text(paragraph)
            if cohort_prefix.search(text):
                patches.append(_inner(tree, paragraph, escape(cohort_prefix.sub("", text))))
        for cell in tree.within(calendar, "td"):
            text = tree.text(cell)
            if "Zakończenie zajęć" in text and "klasach maturalnych" in text:
                patches.append(_inner(tree, cell,
                    "Zakończenie zajęć dydaktyczno-wychowawczych dla maturzystów"))
        patches.append(_notice(tree, duplicate, "duplicate-currentness",
            "Informacja źródłowa: wzmianka o legitymacjach papierowych w LSP „do lipca 2026” "
            "jest archiwalna. Kwota 9,00 zł oraz sposób przekazania fotografii pochodzą z "
            "opublikowanej instrukcji. Przed złożeniem wniosku potwierdź aktualną opłatę "
            "i sposób dostarczenia zdjęcia w sekretariacie."))
        patches.append(_notice(tree, candidate, "candidate-instructions",
            "To osobna instrukcja dla kandydatów, z innymi parametrami fotografii niż przy "
            "duplikacie legitymacji. Aktualny sposób przekazania zdjęcia i uzyskania "
            "skierowania potwierdź w szkole."))
        practices = tree.section("s4")
        patches.append(_inner(tree, practices,
            '<h2>Terminy praktyk zawodowych u pracodawców</h2>'
            '<aside class="notice" data-student-note="practice-dates"><p>'
            'Zbiorczy harmonogram praktyk w 2026 roku. Przydział do terminu potwierdź w szkole. '
            'Zakończone terminy pozostawiono jako archiwalne.</p></aside>'
            '<div class="table-scroll"><table><thead><tr><th scope="col">Termin</th>'
            '<th scope="col">Rodzaj i status</th></tr></thead><tbody>'
            '<tr><td>21 września – 16 października 2026</td><td>Praktyki zawodowe — termin archiwalny</td></tr>'
            '<tr><td>19 października – 16 listopada 2026</td><td>Praktyki zawodowe — termin archiwalny</td></tr>'
            '<tr><td>17 listopada – 14 grudnia 2026</td><td>Praktyki zawodowe</td></tr>'
            '</tbody></table></div>'))
    else:
        council = tree.section("s9")
        bands = [n for n in tree.within(council, "div") if "band" in n.attrs.get("class", "").split()]
        for band in bands:
            if _BANK.search(tree.text(band)) or re.search(r"Nr konta|Bank Spółdzielczy", tree.text(band), re.I):
                patches.append(_inner(tree, band,
                    "<p>Rada Rodziców Zespołu Szkół Ponadpodstawowych nr 6</p>"
                    "<p>Aktualne informacje o sprawach Rady Rodziców i zasadach wpłat "
                    "uzyskasz przez szkołę. " + _link(contact, "Kontakt ze szkołą") + "</p>"))
        patches.append(_notice(tree, tree.section("s4"), "meeting-dates",
            "Harmonogram zebrań i konsultacji dotyczy roku szkolnego 2026/2027. "
            "Terminy spotkań, które już się odbyły, pozostają informacją archiwalną."))
    patches.append(_notice(tree, tree.section("s2"), "school-calendar",
        "Kalendarz dotyczy roku szkolnego 2026/2027. Minione terminy mają charakter "
        "archiwalny; pozostałe daty zachowano zgodnie z kalendarzem opublikowanym przez szkołę."))
    # Do not refer readers to a rejected original text as a redaction workaround.
    for node in tree.nodes:
        if node.tag == "a" and re.fullmatch(
                r"https?://(?:www\.)?zsp6tom\.pl/\?page_id=" + key.split("-")[1],
                unescape(node.attrs.get("href", ""))):
            patches.append((node.start, node.end, ""))
    markup = _apply(markup, patches)
    # Check before phone redaction can touch a digit group in an unknown account.
    if _BANK.search(unescape(re.sub(r"<[^>]*>", " ", markup))) or _BANK.search(unescape(markup)):
        raise ValueError(f"{key}: unreviewed payment data remains; value omitted")
    markup = _private_contacts(markup, contact)
    if _EMAIL.search(unescape(markup)) or re.search(r"mailto\s*:", unescape(markup), re.I):
        raise ValueError(f"{key}: unreviewed direct contact remains; value omitted")
    if _BANK.search(unescape(re.sub(r"<[^>]*>", " ", markup))) or _BANK.search(unescape(markup)):
        raise ValueError(f"{key}: unreviewed payment data remains; value omitted")
    after_ids = {n.attrs["id"] for n in _Tree(markup).nodes if "id" in n.attrs}
    if not before_ids.issubset(after_ids):
        raise ValueError(f"{key}: redaction would remove a source anchor")
    return markup
