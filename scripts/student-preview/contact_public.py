"""Keep the Contact demonstration without publishing direct contact identifiers.

Apply redact_contact_markup to the main and dialogs before link rewriting, and
redact_contact_asset to each source asset before its content hash is calculated.
Only Contact and Recruitment are changed. Original identifiers are never stored
in these rules, emitted in errors, or replaced by invented telephone numbers.
"""

from html import escape, unescape
from html.parser import HTMLParser
import re


OFFICIAL_CONTACT = "https://zsp6tom.pl/?page_id=318"
_EMAIL = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")
_PHONE = re.compile(r"(?<![\w\d])(?:\+?48[\s()-]*)?(?:\d[\s()–-]*){8}\d(?![\w\d])")
_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
         "meta", "param", "source", "track", "wbr"}


class _Node:
    def __init__(self, tag, attrs, start, opening_end, parent):
        self.tag, self.attrs = tag, dict(attrs)
        self.start, self.opening_end, self.end = start, opening_end, opening_end
        self.parent = parent


class _Tree(HTMLParser):
    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.markup, self.nodes, self.stack = markup, [], []
        self.offsets = [0] + [match.end() for match in re.finditer("\n", markup)]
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

    def replace_inside(self, node, content):
        closing = self.markup.rfind("</", node.opening_end, node.end)
        if closing < node.opening_end:
            raise ValueError("Contact preview: malformed source element")
        return (node.start, node.end, self.markup[node.start:node.opening_end]
                + content + self.markup[closing:node.end])


def _assert_clean(key, markup):
    text = unescape(markup)
    if re.search(r"\b(?:tel|mailto)\s*:", text, re.I) or _EMAIL.search(text) or _PHONE.search(text):
        raise ValueError(f"{key}: direct contact identifiers remain in the public preview")


def _anchor(node, destination, content, *, fallback=None, revealed=None):
    attributes = ['href="' + escape(destination, quote=True) + '"']
    for name in ("class", "id"):
        if node.attrs.get(name):
            attributes.append(name + '="' + escape(node.attrs[name], quote=True) + '"')
    if fallback:
        attributes.append('data-contact-fallback="' + fallback + '"')
    if revealed:
        attributes.extend(['data-help-value="' + revealed + '"', "hidden"])
    attributes.append('data-public-contact="source"')
    return "<a " + " ".join(attributes) + ">" + content + "</a>"


def redact_contact_markup(key, markup, url_for):
    """Redact a complete main, its dialogs, or their concatenation; idempotent."""
    if key not in {"page-318", "page-2537"}:
        return markup
    tree = _Tree(markup)
    patches = []
    recruitment_link_added = False
    for node in tree.nodes:
        attrs = node.attrs
        if key == "page-2537":
            if node.tag == "a" and attrs.get("href", "").lower().startswith(("tel:", "mailto:")):
                if not recruitment_link_added:
                    destination = url_for("page-318")
                    if not destination.startswith(("/", "./", "../")) or destination.startswith("//") or "\\" in destination:
                        raise ValueError("Recruitment requires an internal school Contact URL")
                    replacement = '<a class="contact-public-link" href="' + escape(destination, quote=True) + '">Kontakt z sekretariatem</a>'
                    recruitment_link_added = True
                else:
                    replacement = ""
                if attrs.get("id"):
                    replacement = '<span id="' + escape(attrs["id"], quote=True) + '"></span>' + replacement
                patches.append((node.start, node.end, replacement))
            continue

        fallback, revealed = attrs.get("data-contact-fallback"), attrs.get("data-help-value")
        if node.tag == "a" and fallback in {"phone", "email"}:
            label = "Sprawdź numer" if fallback == "phone" else "Sprawdź e-mail"
            replacement = _anchor(node, OFFICIAL_CONTACT, escape(label), fallback=fallback)
            patches.append((node.start, node.end, replacement))
        elif node.tag == "a" and revealed in {"phone", "email"}:
            label = "Aktualny numer telefonu" if revealed == "phone" else "Aktualny adres e-mail"
            replacement = _anchor(node, OFFICIAL_CONTACT,
                '<strong>Oficjalny Kontakt szkoły</strong><span>' + label + '</span>', revealed=revealed)
            patches.append((node.start, node.end, replacement))
        elif node.tag == "button" and attrs.get("data-contact-open") in {"phone", "email"}:
            kind = attrs["data-contact-open"]
            label = "Telefon" if kind == "phone" else "E-mail"
            content = (f'<span class="masked-value masked-{kind}" aria-hidden="true">{label}</span>'
                       '<span class="trigger-caption">Pomoc i dane na stronie szkoły</span>')
            patches.append(tree.replace_inside(node, content))
        elif node.tag == "button" and attrs.get("data-help-reveal") in {"phone", "email"}:
            label = "Kontakt telefoniczny" if attrs["data-help-reveal"] == "phone" else "Kontakt e-mailowy"
            patches.append(tree.replace_inside(node, label))
        elif node.tag == "p" and attrs.get("id") == "help-description":
            patches.append(tree.replace_inside(node,
                "Sprawdź temat lub od razu pokaż odsyłacz do oficjalnych danych sekretariatu."))
        elif node.tag == "p" and "data-help-reveal-note" in attrs:
            patches.append(tree.replace_inside(node,
                "Po wybraniu rodzaju kontaktu pokażemy odsyłacz do aktualnych danych na stronie szkoły."))
        elif node.tag == "p" and "hero-copy" in attrs.get("class", "").split():
            patches.append(tree.replace_inside(node,
                "Masz pytanie dotyczące szkoły?<br>Aktualne dane sekretariatu znajdziesz na oficjalnej stronie szkoły."))

    patches.sort(reverse=True)
    for (start, _, _), (_, previous_end, _) in zip(patches, patches[1:]):
        if previous_end > start:
            raise ValueError(f"{key}: overlapping contact replacements")
    for start, end, replacement in patches:
        markup = markup[:start] + replacement + markup[end:]
    _assert_clean(key, markup)
    old_ids = {node.attrs["id"] for node in tree.nodes if "id" in node.attrs}
    new_ids = {node.attrs["id"] for node in _Tree(markup).nodes if "id" in node.attrs}
    if not old_ids.issubset(new_ids):
        raise ValueError(f"{key}: a public anchor was lost")
    return markup


def redact_contact_asset(key, name, data):
    """Adapt existing assets before hashing; never edit a previously frozen asset."""
    if key not in {"page-318", "page-2537"} or not name.endswith((".css", ".js")):
        return data
    text = data.decode("utf-8-sig")
    if key == "page-318" and re.fullmatch(r"contact(?:-[a-f0-9]+)?\.js", name):
        messages = iter([
            "Po wybraniu rodzaju kontaktu pokażemy odsyłacz do aktualnych danych na stronie szkoły.",
            "Odsyłacz prowadzi do oficjalnej strony Kontakt szkoły z aktualnymi danymi sekretariatu.",
        ])
        def note(_):
            try:
                return 'revealNote.textContent = "' + next(messages) + '";'
            except StopIteration:
                raise ValueError("Contact preview: inspect changed reveal notifications") from None
        text, changes = re.subn(r"revealNote\.textContent\s*=\s*.*?;", note, text, flags=re.S)
        if changes != 2:
            raise ValueError("Contact preview: inspect changed reveal notifications")
    if key == "page-318" and name.endswith(".css") and "/* Public contact links */" not in text:
        text += "\n/* Public contact links */\na[data-public-contact][data-contact-fallback]{font-size:clamp(1.2rem,2.2vw,1.8rem);line-height:1.4;overflow-wrap:anywhere}\n"
    if key == "page-2537" and name.endswith(".css") and "/* Public secretariat link */" not in text:
        text += "\n/* Public secretariat link */\n.contact-details .contact-public-link{display:inline-flex;align-items:center;min-height:44px;font-size:clamp(1.1rem,2vw,1.4rem);line-height:1.5;text-decoration:underline;text-underline-offset:.2em;overflow-wrap:anywhere}\n"
    if key == "page-318" and name.endswith(".js"):
        text = (text.replace("Adres e-Doręczeń został skopiowany", "Skopiowano adres do doręczeń elektronicznych")
                .replace("adres do e-Doręczeń szkoły", "adres szkoły do doręczeń elektronicznych")
                .replace("w sekcji e-Doręczenia", "w sekcji o doręczeniach elektronicznych"))
    _assert_clean(key, text)
    return text.encode("utf-8")
