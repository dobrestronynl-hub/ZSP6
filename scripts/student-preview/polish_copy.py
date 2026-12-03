"""Polish editorial copy without separator dashes, with lossless HTML handling.

clean_html(markup, key) accepts a document, main or arbitrary HTML fragment.
Only text and reader-facing attributes are edited. The key is accepted for the
build API; rules also cover the independent galeria-prac route. No mutable state.

Verbatim exceptions: URLs, email addresses, postal codes, Erasmus/ADE project
identifiers, literal filenames with extensions and the audited proper names in
PROPER_NAMES. The A− reading-size control uses a mathematical minus, not a dash.
script/style/pre/code/kbd/samp/textarea and explicitly technical/translate=no
subtrees are preserved, as are all data-* attributes and other machine values.
"""

from datetime import date
from difflib import SequenceMatcher
from html import escape, unescape
from html.parser import HTMLParser
import re


DASH = r"[-\u2010\u2011\u2012\u2013\u2014\u2015]"
MONTHS = ("", "stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca",
          "lipca", "sierpnia", "września", "października", "listopada", "grudnia")
_CAPITAL = r"[A-ZĄĆĘŁŃÓŚŹŻ][a-ząćęłńóśźż]+"
# Generic name morphology; no person's name is stored in this source module.
PROPER_NAMES = (_CAPITAL + "-" + _CAPITAL,)
_SPACED_NAME = re.compile(r"\b(" + _CAPITAL + r"\s+)(" + _CAPITAL + r")\s+[–—-]\s+(" + _CAPITAL + r")\b")
_PERSON_CONTEXT = re.compile(r"\b(?:pan|pani|panie|panią|panowie|mgr|dr|inż|autora|wnuczką)\b", re.I)
_ROLE = re.compile(r"^(?:dyrektor|naczelnik|przewodnicząc|starosta|zastępc|członek|prezes|proboszcz|reprezentując|artyst|asystent|doktorant|inspektor|pracownik|opiekun|nauczyciel|wykładowc|prodziekan)", re.I)
_TECHNICAL_PATTERNS = (
    r"(?:https?://|www\.)[^\s<>]+",
    r"[\w.!#$%&'*+/=?^`{|}~−-]+@[\w.-]+\.[A-Za-z]{2,}",
    r"(?<!\d)\d{2}-\d{3}(?!\d)",
    r"\b\d{4}(?:-\d+)?-PL\d{2}-KA\d{3}-(?:VET-)?\d+\b",
    r"\bAE:[A-Z]{2}(?:-[A-Z0-9]+)+\b",
    r"\b[\w.-]+\.(?:pdf|docx?|xlsx?|pptx?|zip|png|jpe?g|webp|ics)\b",
)
_TECHNICAL = re.compile("|".join(_TECHNICAL_PATTERNS), re.I)
_NAMES = re.compile("|".join(PROPER_NAMES))
_PROTECTED = re.compile("|".join((*_TECHNICAL_PATTERNS,
    *("(?-i:" + pattern + ")" for pattern in PROPER_NAMES))), re.I)

# These were filename-like link labels, not destinations or filesystem names.
_LABELS = {
    "ZESTAW-PODRECZNIKOW-dla-kl.-I-LSP-2026.27": "Zestaw podręczników dla klasy I LSP na rok 2026/2027",
    "STATUT-TECHNIKUM": "Statut Technikum nr 5",
    "STATUT-Liceum-Sztuk-Plastycznych-im.-S.-Wyspiańskiego": "Statut Liceum Sztuk Plastycznych im. Stanisława Wyspiańskiego",
    "POLITYKA-OCHRONY-MALOLETNICH-w-ZSP-nr-6": "Polityka ochrony małoletnich w ZSP nr 6",
    "Podanie-o-wydanie-duplikatu-legitymacji": "Podanie o wydanie duplikatu legitymacji",
    "Potwierdzenie-uczestnictwa-UODO-Twoje-Dane-Twoja-sprawa-2024-2025": "Potwierdzenie uczestnictwa w programie UODO „Twoje dane, Twoja sprawa” 2024/2025",
    "ulotka-zewn-Tomaszow": "Ulotka projektu, strona zewnętrzna",
    "ulotka-srodek-Tomaszow": "Ulotka projektu, strony wewnętrzne",
    "Regulamin-rekrutacji-ZSP-nr-6-Tomaszow-A24-10.2024": "Regulamin rekrutacji do projektu, październik 2024",
    "Formularz-zgloszeniowy-ZSP-nr-6-Tomaszow-A24-10.2024": "Formularz zgłoszeniowy do projektu, październik 2024",
    "Aktywnosc-na-rzecz-szkoly-tabela-POWER-24.25": "Aktywność na rzecz szkoły, tabela PO WER 2024/2025",
    "broszura-TomaszA³w-FINAL-do-internetu-skompresowany": "Broszura projektu w Tomaszowie Mazowieckim",
    "Regulamin-rekrutacji-do-projektu-2023-Tomaszow-09.2023-1": "Regulamin rekrutacji do projektu 2023, wrzesień 2023",
    "Formularz-zgloszeniowy-Tomaszow-09.2023-1": "Formularz zgłoszeniowy do projektu, wrzesień 2023",
}
_COURSE_LABELS = {
    "PLASTYK – LSP": "Liceum Sztuk Plastycznych",
    "GRAFIK – TGiPC": "Technik grafiki i poligrafii cyfrowej",
    "FRYZJER – TUF": "Technik usług fryzjerskich",
    "FOTO – TFiM": "Technik fotografii i multimediów",
}
_PHRASES = {
    **_COURSE_LABELS,
    "Sprawdź e-mail": "Sprawdź adres poczty elektronicznej",
    "Kontakt e-mailowy": "Kontakt pocztą elektroniczną",
    "odkryj poniżej telefon lub e-mail": "przejdź poniżej do danych kontaktowych",
    "chcą tworzyć — obrazem": "chcą tworzyć obrazem",
    "będziesz się uczyć — to właśnie": "będziesz się uczyć. To właśnie",
    "sposób jego przedstawienia — punkt wyjścia": "sposób jego przedstawienia. To punkt wyjścia",
    "ma charakter dobrowolny – oparty na": "ma charakter dobrowolny i opiera się na",
    "chodnika – 3 stopnie": "chodnika. Do wejścia prowadzą 3 stopnie",
    "należy pokonać schody – brak wind": "należy pokonać schody. W budynku nie ma wind",
    "znajduje się parking – brak wydzielonego miejsca": "znajduje się parking bez wydzielonego miejsca",
    "nie są dostępne cyfrowo – aktualnie": "nie są dostępne cyfrowo. Obecnie",
    "nie jest dostępna cyfrowo – zostały one umieszczone": "nie jest dostępna cyfrowo. Pliki umieszczono",
    "doradztwo edukacyjno – zawodowe": "doradztwo edukacyjne i zawodowe",
    "pracownię zawodową w nowoczesny sprzęt – pracownia komputerowych technik multimedialnych": "pracownię komputerowych technik multimedialnych w nowoczesny sprzęt",
    "w ekopracowni — doświadczenia": "w ekopracowni prezentowali doświadczenia",
    "godzina 9.00 – 10.30": "godziny od 9.00 do 10.30",
}
_COMPOUNDS = {
    "wnioskowo-skargowej": "składania wniosków i skarg",
    "dydaktyczno-wychowawczych": "dydaktycznych i wychowawczych",
    "dydaktyczno-wychowawcze": "dydaktyczne i wychowawcze",
    "dydaktyczno-wychowawczy": "dydaktyczny i wychowawczy",
    "dydaktyczno-wychowawcza": "dydaktyczna i wychowawcza",
    "edukacyjno-wspierającym": "edukacyjnym i wspierającym",
    "edukacyjno-rejestracyjnego": "edukacji i rejestracji",
    "społeczno-gospodarczym": "społecznym i gospodarczym",
    "multimedialno-dekoracyjna": "multimediów i dekoracji",
    "edukacyjno-krajoznawcze": "edukacyjne i krajoznawcze",
    "pielęgnacyjno-leczniczych": "pielęgnacyjnych i leczniczych",
    "krążeniowo-oddechową": "krążeniową i oddechową",
    "zielono-rdzawe": "zielone i rdzawe",
    "mini-słownik": "minisłownik", "ping-pong": "tenis stołowy",
    "2-godzinny": "dwugodzinny", "80-tych": "osiemdziesiątych", "n-li": "nauczycieli",
    "100-lecie": "stulecie", "20-lecie": "dwudziestolecie",
    "15-lecie": "piętnastolecie", "10-lecie": "dziesięciolecie",
}


def _case(original, replacement):
    if original.isupper():
        return replacement.upper()
    if original[:1].isupper():
        return replacement[:1].upper() + replacement[1:]
    return replacement


def _date_display(value):
    if "-" in value:
        year, month, day = map(int, value.split("-"))
    else:
        day, month, year = map(int, value.split("."))
    date(year, month, day)
    return f"{day} {MONTHS[month]} {year}"


def _ranges(text):
    def replace(pattern, formatter):
        nonlocal text
        def result(match):
            # In press titles, a school number before a separator is not the
            # start day of a date range (e.g. ZSP nr 6 followed by 11.01.2019).
            # Keep the separator for the trailing-date rule below instead.
            if re.search(r"\bZSP(?:\s+nr\.?)?\s*$", text[:match.start()], re.I):
                return match[0]
            prefix = "" if re.search(r"\bod\s*$", text[:match.start()], re.I) else "od "
            return prefix + formatter(match)
        text = re.sub(pattern, result, text, flags=re.I)
    gap = r"\s*" + DASH + r"\s*"
    replace(r"\b(\d{1,2}\.\d{1,2}\.\d{4})" + gap + r"(\d{1,2}\.\d{1,2}\.\d{4})\b",
            lambda m: _date_display(m[1]) + " do " + _date_display(m[2]))
    replace(r"\b(\d{1,2})" + gap + r"(\d{1,2})\.(\d{1,2})\.(\d{4})\b",
            lambda m: m[1] + " do " + _date_display(f"{m[2]}.{m[3]}.{m[4]}"))
    replace(r"\b(\d{1,2}[:.]\d{2})" + gap + r"(\d{1,2}[:.]\d{2})(?!\d)",
            lambda m: m[1] + " do " + m[2])
    month = "(?:" + "|".join(MONTHS[1:]) + ")"
    endpoint = r"\d{1,2}(?:\s+" + month + r")?(?:\s+\d{4})?"
    replace(r"(?<!\w)(" + endpoint + r")" + gap + r"(" + endpoint + r")(?!\d)",
            lambda m: m[1] + " do " + m[2])
    replace(r"\b(\d{4})" + gap + r"(\d{4})\b", lambda m: m[1] + " do " + m[2])
    replace(r"(?<!\w)([IVX]+)" + gap + r"([IVX]+)(?!\w)", lambda m: m[1] + " do " + m[2])
    return text


def _clean_text(text, context="text"):
    if not re.search(DASH + r"|\u00ad", text):
        return text
    protected = []
    def protect(match):
        protected.append(match.group(0))
        return "\ue000" + str(len(protected) - 1) + "\ue001"
    text = _TECHNICAL.sub(protect, text)
    for old, new in _LABELS.items():
        text = text.replace(old, new)
    def preserve_name(match):
        # Require a person's context and exclude job titles. This distinguishes
        # a two-part surname from a person followed by their position. Both
        # surname parts come from the supplied source; no letters are changed.
        if (_ROLE.match(match[3]) or
                not _PERSON_CONTEXT.search(text[max(0, match.start() - 150):match.start()])):
            return match[0]
        formal = match[2] + "-" + match[3]
        value = match[1] + formal
        protected.append(value)
        return "\ue000" + str(len(protected) - 1) + "\ue001"
    text = _SPACED_NAME.sub(preserve_name, text)
    text = _NAMES.sub(protect, text)
    for old, new in _PHRASES.items():
        pattern = re.escape(old).replace(re.escape(" – "), r"\s+[–—-]\s+").replace(re.escape(" — "), r"\s+[–—-]\s+")
        text = re.sub(pattern, lambda m: new if old in _COURSE_LABELS else _case(m[0], new), text, flags=re.I)
    for old, new in _COMPOUNDS.items():
        pattern = r"(?<!\w)" + re.escape(old).replace(r"\-", r"\s*" + DASH + r"\s*") + r"(?!\w)"
        text = re.sub(pattern, lambda m: (new[:1].upper() + new[1:] if m[0][:1].isdigit() and not text[:m.start()].strip()
                                        else _case(m[0], new)), text, flags=re.I)
    text = re.sub(r"\b(adres(?:u|em|ie|y|ów|ami|ach)?)\s+e" + DASH + r"mail(?:a)?\b",
                  lambda m: m[1] + " poczty elektronicznej", text, flags=re.I)
    words = {
        "dziennika": "dziennika elektronicznego", "dziennikiem": "dziennikiem elektronicznym",
        "dzienniku": "dzienniku elektronicznym", "dziennik": "dziennik elektroniczny",
        "legitymacji": "legitymacji elektronicznej", "legitymacja": "legitymacja elektroniczna",
        "doręczeń": "doręczeń elektronicznych", "doręczenia": "doręczenia elektroniczne",
        "mailem": "pocztą elektroniczną", "maila": "wiadomości elektronicznej",
        "mail": "poczta elektroniczna",
    }
    for word, phrase in words.items():
        text = re.sub(r"\be" + DASH + re.escape(word) + r"\b",
                      lambda m: _case(m[0], phrase), text, flags=re.I)
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", lambda m: _date_display(m[0]), text)
    text = _ranges(text)
    text = text.replace("\u00ad", "")
    # Remaining dashes are sentence punctuation or short label separators,
    # after ranges, compounds, services, identifiers and proper names are handled.
    # A trailing date qualifies the event heading, rather than acting as a
    # subtitle introduced by a colon. Do not invent a year for undated items.
    tail_date = r"(?:\d{4}(?:/\d{4})?|\d{1,2}\.\d{1,2}\.\s*\d{4}|\d{1,2}\s+(?:" + "|".join(MONTHS[1:]) + r")(?:\s+\d{4})?)"
    text = re.sub(r"\s+[–—-]\s+(" + tail_date + r")\s*$", r" (\1)", text)
    person_line = re.match(r"\s*(?:Pan|Pani|Panowie|Ksiądz|Dr|Mgr)\b", text)
    prose = (context == "li" or bool(person_line) or
             context in {"p", "td", "blockquote", "figcaption"} and len(text.strip()) > 110)
    delimiter = ", " if prose else ": "
    text = re.sub(r"^[ \t\xa0]*[–—―-](?:[ \t\xa0]+|$)", "", text)
    text = re.sub(r"(?:[ \t\xa0]+|^)[–—―-][ \t\xa0]*$", "", text)
    text = re.sub(r"[ \t\xa0]*[–—―][ \t\xa0]*", delimiter, text)
    text = re.sub(r"(?<=\S)[ \t\xa0]+-[ \t\xa0]+(?=\S)", delimiter, text)
    for index, value in enumerate(protected):
        text = text.replace("\ue000" + str(index) + "\ue001", value)
    return text


_ATTR = re.compile(r'''(?P<name>[^\s=/>]+)(?P<eq>\s*=\s*)(?P<value>"[^"]*"|'[^']*'|[^\s>]+)''')
_READABLE = {"alt", "title", "aria-label", "placeholder"}
_BLOCK = set("address article aside blockquote br button dd details div dl dt fieldset figcaption figure footer form h1 h2 h3 h4 h5 h6 header hr li main nav ol option p section summary table tbody td th thead title tr ul".split())
_VOID = set("area base br col embed hr img input link meta param source track wbr".split())
_SKIP = {"script", "style", "pre", "code", "kbd", "samp", "textarea"}


class _Editor(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.lines = [0] + [m.end() for m in re.finditer("\n", source)]
        self.stack = []
        self.group = []
        self.edits = []

    def source_position(self):
        line, column = self.getpos()
        return self.lines[line - 1] + column

    def skipped(self):
        return any(skip for _, skip in self.stack)

    def flush(self):
        if not self.group:
            return
        text = "".join(value for value, _, _ in self.group)
        context = next((tag for tag, _ in reversed(self.stack) if tag in _BLOCK), "text")
        cleaned = _clean_text(text, context)
        if cleaned != text:
            mapping = [(start, end) for value, start, end in self.group for _ in value]
            for operation, begin, end, new_begin, new_end in SequenceMatcher(None, text, cleaned, autojunk=False).get_opcodes():
                if operation == "equal":
                    continue
                replacement = escape(cleaned[new_begin:new_end], quote=False)
                if begin == end:
                    position = mapping[begin][0] if begin < len(mapping) else mapping[-1][1]
                    self.edits.append((position, position, replacement))
                    continue
                spans = []
                for start, finish in mapping[begin:end]:
                    if spans and start <= spans[-1][1]:
                        spans[-1] = (spans[-1][0], max(finish, spans[-1][1]))
                    else:
                        spans.append((start, finish))
                for index, (start, finish) in enumerate(spans):
                    self.edits.append((start, finish, replacement if index == 0 else ""))
        self.group = []

    def handle_starttag(self, tag, attrs):
        values = {name.lower(): value for name, value in attrs}
        explicit = (values.get("translate") == "no" or values.get("data-polish-copy") == "preserve"
                    or "data-technical" in values or "data-technical-address" in values)
        protected = tag in _SKIP or explicit or self.skipped()
        if tag in _BLOCK or protected:
            self.flush()
        if not protected:
            raw = self.get_starttag_text()
            origin = self.source_position()
            for match in _ATTR.finditer(raw):
                name = match["name"].lower()
                readable = name in _READABLE or (tag == "meta" and name == "content" and
                    (values.get("name", "").lower() in {"description", "twitter:description", "twitter:title"}
                     or values.get("property", "").lower() in {"og:description", "og:title"}))
                if not readable:
                    continue
                raw_value = match["value"]
                quote = raw_value[:1] if raw_value[:1] in {'"', "'"} else ""
                inner = raw_value[1:-1] if quote else raw_value
                original = unescape(inner)
                cleaned = _clean_text(original, "attribute")
                if cleaned != original:
                    # Preserve existing quote style; add quotes only when an
                    # originally unquoted value expands into readable words.
                    rendered = quote + escape(cleaned, quote=True) + quote if quote else '"' + escape(cleaned, quote=True) + '"'
                    self.edits.append((origin + match.start("value"), origin + match.end("value"), rendered))
        if tag not in _VOID:
            self.stack.append((tag, protected))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in _VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in _BLOCK or tag in _SKIP or self.skipped():
            self.flush()
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                break

    def handle_data(self, data):
        if not self.skipped():
            start = self.source_position()
            if self.group and data and data[0].isalnum() and self.group[-1][0][-1:].isalnum():
                gap = self.source[self.group[-1][2]:start]
                if re.search(r'</(?:span|strong|em|small|b|i)>\s*<(?:span|strong|em|small|b|i)\b', gap, re.I):
                    # A zero-width analysis boundary separates adjacent labels
                    # without inserting any byte or changing inline markup.
                    self.group.append(("\u200b", start, start))
            self.group.extend((char, start + index, start + index + 1) for index, char in enumerate(data))

    def _entity(self):
        if self.skipped():
            return
        start = self.source_position()
        match = re.match(r"&(?:#[xX][0-9a-fA-F]+|#\d+|[A-Za-z][A-Za-z0-9]*);?", self.source[start:])
        if match:
            self.group.append((unescape(match[0]), start, start + len(match[0])))

    def handle_entityref(self, name):
        self._entity()

    def handle_charref(self, name):
        self._entity()

    def handle_comment(self, data):
        # A comment may separate inline text, but it is never an editable span.
        pass


def clean_html(markup, key):
    """Return editorially corrected HTML, retaining all unrelated original bytes.

    No filesystem/network work. Idempotent for documents and fragments, including
    dates whose endpoints live in separate inline elements. ``key`` may be any
    existing school key or ``galeria-prac``; it does not change content rules.
    """
    if not isinstance(markup, str):
        raise TypeError("clean_html expects an HTML string")
    if not re.search(DASH + r"|&|\u00ad", markup):
        return markup
    editor = _Editor(markup)
    editor.feed(markup)
    editor.close()
    editor.flush()
    if not editor.edits:
        return markup
    edits = sorted(editor.edits, key=lambda item: (item[0], item[1]))
    end = -1
    for start, finish, _ in edits:
        if start < end:
            raise ValueError("Editorial replacements overlap; preserve the input for review")
        end = finish
    for start, finish, replacement in reversed(edits):
        markup = markup[:start] + replacement + markup[finish:]
    return markup
