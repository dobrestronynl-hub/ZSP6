"""Final, narrowly scoped redaction for the specifically rejected 226/3042 copies.

226: replace the individual contact list by a school role and Contact link; omit
the security paragraph and the route to the unredacted original. Accessibility,
barriers, complaints, deadlines and all other substantive sections remain.

3042: after redact_student, simplify sections s0/s1 to technical photo parameters
and a general school-office procedure. Preserve documents, the school calendar,
neutral practice dates and all remaining sections. No medical/personal-data
instructions, face-detail checklist, filename convention or transfer account.

No original identity/contact/security values are stored in this source or errors.
"""

from html import escape, unescape
import re
from urllib.parse import parse_qs, urlsplit

from student_content import _Tree, _apply, _inner, _link, _BANK, _EMAIL, _PHONE

KEYS = {"page-226", "page-3042"}
SECURITY = re.compile(r"monitor\w*|kamer\w*|alarm\w*|portier\w*|ochroniar\w*|kontrol\w* dostępu", re.I)
PERSONAL = re.compile(r"\bPESEL\b|imię i nazwisko|imienia i nazwiska|dat[ayę] urodzenia|nazw[ayę] pliku|w tytule maila", re.I)
MEDICAL = re.compile(r"medycyn\w*|badań|badania|badaniami|zdrowotn\w*|kart\w* zdrowia|wynik\w* badań|orzeczeni\w*", re.I)
COHORT = re.compile(r"\b(?:[1-5]|[IVX]{1,3})\s*(?:LSP|FN|Fo|GN|FT|G|F)(?:\s*[ab])?\b"
                    r"|\bklas(?:a|y|ie|ę|ą|ach)\s*:?\s*(?:\d|[IVX]+\b)")


def _remove_source_links(tree, key):
    patches = []
    for node in tree.nodes:
        if node.tag != "a":
            continue
        address = urlsplit(unescape(node.attrs.get("href", "")))
        if (address.hostname in {"zsp6tom.pl", "www.zsp6tom.pl"}
                and address.path.rstrip("/") in {"", "/index.php"}
                and parse_qs(address.query).get("page_id") == [key.split("-")[1]]):
            patches.append((node.start, node.end, ""))
    return patches


def validate_public_copy(key, markup):
    """Raise a value-free error if a reviewed copy contains rejected data patterns."""
    if key not in KEYS:
        return
    tree = _Tree(markup)
    plain = unescape(re.sub(r"<[^>]*>", " ", markup))
    if _EMAIL.search(unescape(markup)) or _PHONE.search(plain) or _BANK.search(unescape(markup)):
        raise ValueError(f"{key}: direct contact or payment data remains; value omitted")
    if re.search(r"(?:mailto|tel)\s*:", unescape(markup), re.I) or _remove_source_links(tree, key):
        raise ValueError(f"{key}: rejected direct contact/source route remains; value omitted")
    if key == "page-226":
        if SECURITY.search(tree.text(tree.section("s8"))):
            raise ValueError("page-226: security detail remains; value omitted")
        if not any(n.attrs.get("data-declaration-contact") == "role" for n in tree.within(tree.section("s6"))):
            raise ValueError("page-226: reviewed role-based contact is missing")
    else:
        instructions = tree.text(tree.section("s0")) + " " + tree.text(tree.section("s1"))
        if PERSONAL.search(instructions) or MEDICAL.search(instructions):
            raise ValueError("page-3042: detailed personal or medical instruction remains; value omitted")
        if COHORT.search(tree.text(tree.section("s2")) + " " + tree.text(tree.section("s4"))):
            raise ValueError("page-3042: cohort/date allocation remains; value omitted")
        for marker in ("student-office", "candidate-office"):
            if not any(n.attrs.get("data-public-instructions") == marker for n in tree.nodes):
                raise ValueError("page-3042: reviewed general instruction is missing")


def redact_declaration(key, markup, url_for):
    """Return the redacted main for 226/3042; other keys are byte-identical.

    Apply after redact_student for 3042 and before the global link rewrite.
    url_for('page-318') supplies the working route through the Contact demo.
    """
    if key not in KEYS:
        return markup
    tree = _Tree(markup)
    before_ids = {n.attrs["id"] for n in tree.nodes if "id" in n.attrs}
    contact = url_for("page-318")
    parsed = urlsplit(contact)
    if parsed.scheme or parsed.netloc or parsed.query or "\\" in contact:
        raise ValueError("A local Contact route is required")
    patches = []
    private_identity = None
    if key == "page-226":
        section = tree.section("s6")
        lists = tree.within(section, "ul")
        if len(lists) != 1:
            raise ValueError("page-226: review changed contact-list structure")
        contact_list = lists[0]
        entries = tree.within(contact_list, "li")
        processed = any(n.attrs.get("data-declaration-contact") == "role" for n in entries)
        if not processed:
            if len(entries) != 3 or not tree.text(entries[0]).lower().startswith("osoba kontaktowa"):
                raise ValueError("page-226: review changed individual contact fields")
            identities = tree.within(entries[0], "strong")
            if len(identities) != 1:
                raise ValueError("page-226: review changed contact identity structure")
            private_identity = tree.text(identities[0])
            patches.append(_inner(tree, contact_list,
                '<li data-declaration-contact="role">Osoba odpowiedzialna za dostępność w szkole: '
                + _link(contact, "Kontakt w sprawie dostępności") + '</li>'))
        architecture = tree.section("s8")
        security = [n for n in tree.within(architecture, "p") if SECURITY.search(tree.text(n))]
        if not processed and len(security) != 1:
            raise ValueError("page-226: review changed security paragraph structure")
        for node in security:
            if tree.within(node, "a") or tree.within(node, "img"):
                raise ValueError("page-226: security paragraph contains a resource requiring review")
            patches.append((node.start, node.end, ""))
    else:
        duplicate, candidate = tree.section("s0"), tree.section("s1")
        if not all(token in tree.text(duplicate) for token in ("496", "354", "9,00")) or not all(
                token in tree.text(candidate) for token in ("250", "350", "3,5", "4,5")):
            raise ValueError("page-3042: complete photo instructions are required before final redaction")
        # All linked school documents are outside these two sections. Refuse a
        # changed source with new document/media content rather than dropping it.
        for section in (duplicate, candidate):
            if any(n.tag == "img" or (n.tag == "a" and re.search(r"\.(?:pdf|docx?)(?:[?#]|$)", n.attrs.get("href", ""), re.I))
                   for n in tree.within(section)):
                raise ValueError("page-3042: photo instruction contains a document/media requiring review")
        patches.append(_inner(tree, duplicate,
            '<h2>Duplikat legitymacji szkolnej</h2>'
            '<aside class="notice" data-public-instructions="student-office"><p>'
            'Informacja o legitymacjach papierowych obowiązujących do lipca 2026 roku jest archiwalna. '
            'W opublikowanej instrukcji podano opłatę 9,00 zł. Aktualną kwotę i sposób załatwienia sprawy '
            'potwierdź w sekretariacie.</p></aside>'
            '<ol><li>Ustal w sekretariacie sposób złożenia wniosku o duplikat legitymacji.</li>'
            '<li>Przygotuj fotografię według poniższych parametrów i uzgodnij sposób jej dostarczenia.</li>'
            '<li>Potwierdzenie płatności dołącz do wniosku zgodnie z informacją sekretariatu.</li></ol>'
            '<h3>Parametry fotografii do duplikatu</h3>'
            '<ul><li>Zdjęcie kolorowe na jednolitym jasnym tle, o wymiarach 35 × 45 mm.</li>'
            '<li>Plik .jpg lub .jpeg, maksymalnie 1 MB.</li>'
            '<li>496 pikseli wysokości × 354 piksele szerokości lub proporcjonalnie więcej; '
            'rozdzielczość wskazana w instrukcji: do 100 dpi.</li></ul>'
            '<p>' + _link(contact, "Kontakt z sekretariatem") + '</p>'))
        patches.append(_inner(tree, candidate,
            '<h2>Informacje dla kandydatów</h2>'
            '<aside class="notice" data-public-instructions="candidate-office"><p>'
            'Parametry fotografii dla kandydatów są inne niż w instrukcji duplikatu legitymacji.</p></aside>'
            '<h3>Fotografia do e-legitymacji</h3>'
            '<p>Fotografia cyfrowa: co najmniej 250 × 350 pikseli, wymiary 3,5 × 4,5 cm, jasne tło.</p>'
            '<p>Sposób złożenia dokumentów i dostarczenia fotografii ustal w sekretariacie. '
            'Tam uzyskasz również informację o dalszych formalnościach.</p>'
            '<p>' + _link(contact, "Kontakt z sekretariatem") + '</p>'))
    patches.extend(_remove_source_links(tree, key))
    result = _apply(markup, patches)
    if private_identity and private_identity in unescape(re.sub(r"<[^>]*>", " ", result)):
        raise ValueError("page-226: individual contact identity remains; value omitted")
    if not before_ids.issubset({n.attrs["id"] for n in _Tree(result).nodes if "id" in n.attrs}):
        raise ValueError(f"{key}: final redaction would remove a source anchor")
    validate_public_copy(key, result)
    return result
