"""Minimise personal/contact/payment data in the derived public preview.

This changes the public copy, not the reviewed snapshots or WordPress. Selectors
and neutral replacement content deliberately contain no original personal data.
Unknown payment details stop the build instead of being silently republished.
"""

from html import escape, unescape
from html.parser import HTMLParser
import re
from urllib.parse import urlsplit


_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
         "meta", "param", "source", "track", "wbr"}
_BANK = re.compile(r"(?<!\d)(?:PL\s*)?\d{2}(?:[\s\u00a0-]*\d{4}){6}(?!\d)")
_ROLE = re.compile(r"\b(pedagog|psycholog)\b", re.I)
_DOCUMENT = re.compile(r"\.(?:pdf|docx?|odt|xlsx?|pptx?|jpe?g|png)$", re.I)


class _Node:
    def __init__(self, tag, attrs, start, opening_end, parent=None):
        self.tag, self.attrs = tag, dict(attrs)
        self.start, self.opening_end = start, opening_end
        self.end = opening_end
        self.parent = parent


class _Tree(HTMLParser):
    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.markup, self.nodes, self.stack = markup, [], []
        self.offsets = [0]
        self.offsets.extend(m.end() for m in re.finditer("\n", markup))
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
        return unescape(re.sub(r"<[^>]*>", " ", self.markup[node.start:node.end]))

    def descendants(self, node):
        return [child for child in self.nodes
                if child.start > node.start and child.end <= node.end]


def _link(url, label):
    return '<a href="' + escape(url, quote=True) + '">' + escape(label) + '</a>'


def _document_links(tree, node):
    """Keep document destinations, without copying possibly personal labels."""
    documents = []
    seen = set()
    for child in tree.descendants(node):
        href = child.attrs.get("href", "")
        parsed = urlsplit(href)
        if (child.tag == "a" and parsed.scheme in ("http", "https")
                and _DOCUMENT.search(parsed.path) and href not in seen):
            seen.add(href)
            documents.append((href, parsed.path.rsplit(".", 1)[-1].upper()))
    if not documents:
        return ""
    entries = ["<li>" + _link(url, f"Materiał szkoły {index} ({kind})") + "</li>"
               for index, (url, kind) in enumerate(documents, 1)]
    return '<ul class="list source-links">' + "".join(entries) + "</ul>"


def _with_ids(tree, node, content):
    """Retain anchor contracts even where the original detail is removed."""
    existing = {n.attrs["id"] for n in _Tree(content).nodes if "id" in n.attrs}
    anchors = []
    for child in tree.descendants(node):
        ident = child.attrs.get("id")
        if ident and ident not in existing:
            existing.add(ident)
            anchors.append('<span id="' + escape(ident, quote=True) + '"></span>')
    return "".join(anchors) + content


def _replace_inner(tree, node, content):
    closing = tree.markup.rfind("</", node.opening_end, node.end)
    if closing < node.opening_end:
        raise ValueError("Public preview: invalid replacement container")
    return (node.start, node.end,
            tree.markup[node.start:node.opening_end]
            + _with_ids(tree, node, content)
            + tree.markup[closing:node.end])


def _support_page(tree, node, key, contact):
    role = "Pedagog szkolny" if key == "page-297" else "Psycholog szkolny"
    description = (
        "Sprawy szkolne, relacje z innymi i trudności w nauce — od rozmowy "
        "można zacząć szukanie wsparcia."
        if key == "page-297" else
        "Emocje, stres i samopoczucie — możesz porozmawiać o tym, "
        "co jest dla Ciebie trudne."
    )
    content = (
        '<header class="wrap page-intro"><p class="eyebrow">Wsparcie w szkole</p>'
        '<h1>' + role + '</h1><p class="lead">' + description + '</p></header>'
        '<div class="wrap"><section class="section" id="godziny">'
        '<h2>Kontakt i konsultacje</h2><p>Informacje o możliwości rozmowy ze '
        'szkolnym specjalistą i aktualnych konsultacjach uzyskasz przez szkołę.</p><p>'
        + _link(contact, "Przejdź do Kontaktu ze szkołą") + '</p></section>'
        '<section class="section" id="placowki"><h2>Informacje o wsparciu</h2>'
        '<p>Aktualne informacje o pomocy i sposobach kontaktu publikują instytucje. '
        'Na ich stronach możesz sprawdzić, gdzie i w jaki sposób uzyskać wsparcie.'
        '</p><ul class="list"><li>'
        + _link("https://brpd.gov.pl/", "Rzecznik Praw Dziecka") + '</li><li>'
        + _link("https://niebieskalinia.info/", "Niebieska Linia — informacje o pomocy")
        + '</li><li>' + _link("http://www.pcpr-tm.naszepcpr.pl/",
                             "Powiatowe Centrum Pomocy Rodzinie")
        + '</li></ul></section><section class="section">'
        '<h2>Materiały szkoły</h2>' + _document_links(tree, node)
        + '</section></div>'
    )
    return _replace_inner(tree, node, content)


def for_public_preview(key, markup, url_for):
    """Return minimised HTML; url_for accepts an inventory key such as page-318.

    Run on the main-content fragment before navigation rewriting. The caller must
    package the returned content, never the originals, in the public school copy.
    Official-secretariat Contact is the separately authorised demonstration.
    """
    tree = _Tree(markup)
    contact = url_for("page-318")
    patches = []
    if key in {"page-297", "page-316"}:
        mains = [node for node in tree.nodes if node.tag == "main"]
        if len(mains) != 1:
            raise ValueError(f"{key}: expected one support-content main")
        patches.append(_support_page(tree, mains[0], key, contact))
    else:
        sections = {
            "page-2906": {
                "s9": ("Rada Rodziców", "Informacje o sprawach Rady Rodziców "
                       "i aktualnych zasadach wpłat uzyskasz bezpośrednio w szkole.")},
            "page-3042": {
                "s0": ("Duplikaty dokumentów szkolnych", "W sprawie duplikatu "
                       "dokumentu skontaktuj się ze szkołą. Szkoła przekaże aktualne "
                       "informacje o procedurze i ewentualnej opłacie."),
                "s1": ("Informacje o badaniach", "Aktualne informacje o badaniach "
                       "i wymaganych dokumentach uzyskasz przez szkołę.")},
        }.get(key, {})
        for ident, (heading, description) in sections.items():
            found = [n for n in tree.nodes if n.tag == "section"
                     and n.attrs.get("id") == ident]
            if len(found) != 1:
                raise ValueError(f"{key}: review changed public-preview section {ident}")
            node = found[0]
            content = ("<h2>" + escape(heading) + "</h2><p>" + escape(description)
                       + "</p><p>" + _link(contact, "Kontakt ze szkołą") + "</p>"
                       + _document_links(tree, node))
            patches.append(_replace_inner(tree, node, content))
        # The staff list repeats the same support-person identities. Keep roles,
        # without retaining names, direct contacts or hidden copies of their text.
        if key == "page-295":
            for node in tree.nodes:
                if node.tag == "li" and _ROLE.search(tree.text(node)):
                    role = "Psycholog szkolny" if re.search(
                        r"\bpsycholog\b", tree.text(node), re.I) else "Pedagog szkolny"
                    patches.append(_replace_inner(
                        tree, node, escape(role) + " — " + _link(contact, "kontakt przez szkołę")))
        # A historical council entry repeats a support-person identity. Restrict
        # that reviewed structural block too; never store the identity as a rule.
        if key == "page-306":
            articles = [node for node in tree.nodes if node.tag == "article"]
            if len(articles) != 22 or "samorząd" not in tree.text(articles[14]).lower():
                raise ValueError(f"{key}: review changed council archive structure")
            node = articles[14]
            headings = [child for child in tree.descendants(node) if child.tag == "h3"]
            if len(headings) != 1:
                raise ValueError(f"{key}: review council archive heading")
            heading = headings[0]
            content = (markup[heading.start:heading.end]
                       + "<p>Informacje o działalności samorządu uczniowskiego "
                       "uzyskasz przez szkołę.</p><p>"
                       + _link(contact, "Kontakt ze szkołą") + "</p>"
                       + _document_links(tree, node))
            patches.append(_replace_inner(tree, node, content))
    for start, end, replacement in sorted(patches, reverse=True):
        markup = markup[:start] + replacement + markup[end:]
    # Fail closed for an unreviewed payment block in any of the 43 pages. The error
    # deliberately omits the matched value. Do not mask digits and publish a label.
    visible = unescape(re.sub(r"<[^>]*>", " ", markup))
    if _BANK.search(visible):
        raise ValueError(f"{key}: payment details require public-preview minimisation")
    before_ids = {n.attrs["id"] for n in tree.nodes if "id" in n.attrs}
    after_ids = {n.attrs["id"] for n in _Tree(markup).nodes if "id" in n.attrs}
    if not before_ids.issubset(after_ids):
        raise ValueError(f"{key}: public-preview replacement lost an anchor")
    return markup
