"""Narrow redaction for the four reviewed support-related public previews.

Keep the source articles, school schedules, image briefs and document labels.
Only remove the identified identities and detailed support-contact blocks. No
original identity, telephone, email or street address is stored in this module.
The caller supplies the original reviewed main fragment, not a shortened copy.
"""

from html import escape, unescape
from html.parser import HTMLParser
import re
from urllib.parse import parse_qs, urlsplit


_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
         "meta", "param", "source", "track", "wbr"}
_STREET = re.compile(r"\b(?:ul\.|ulica\b|ulicy\b|al\.|aleja\b)", re.I)
_ROLE = re.compile(r"\b(pedagog|psycholog)\s+szkolny\b", re.I)
_EMAIL = re.compile(r"[\w.+-]+@[\w.-]+\.[a-z]{2,}", re.I)
_GROUP = re.compile(
    r"\b(?:klas[ayę]|z klas)\s*:?\s*(?:\d|[IVX]+\b)"
    r"|\b[1-5]\s*(?:LSP|FN|Fo|GN|FT|G|F)(?:\s*[ab])?\b"
)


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

    def _position(self):
        line, column = self.getpos()
        return self.offsets[line - 1] + column

    def handle_starttag(self, tag, attrs):
        start = self._position()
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
                end = self.markup.find(">", self._position()) + 1
                for node in self.stack[index:]:
                    node.end = end
                del self.stack[index:]
                break

    def text(self, node):
        return unescape(re.sub(r"<[^>]*>", " ", self.markup[node.start:node.end]))

    def descendants(self, node):
        return [child for child in self.nodes
                if child.start > node.start and child.end <= node.end]


def _text(tree, node):
    return " ".join(tree.text(node).split())


def _link(destination, label="Kontakt ze szkołą"):
    return '<a href="' + escape(destination, quote=True) + '">' + escape(label) + '</a>'


def _inside(tree, node, content):
    closing = tree.markup.rfind("</", node.opening_end, node.end)
    if closing < node.opening_end:
        raise ValueError("Support preview: malformed content container")
    new_ids = {n.attrs["id"] for n in _Tree(content).nodes if "id" in n.attrs}
    anchors = []
    for child in tree.descendants(node):
        ident = child.attrs.get("id")
        if ident and ident not in new_ids:
            anchors.append('<span id="' + escape(ident, quote=True) + '"></span>')
            new_ids.add(ident)
    return (node.start, node.end,
            tree.markup[node.start:node.opening_end] + "".join(anchors) + content
            + tree.markup[closing:node.end])


def _one(nodes, message):
    if len(nodes) != 1:
        raise ValueError(message)
    return nodes[0]


def _omit(tree, node):
    anchors = []
    for child in [node] + tree.descendants(node):
        ident = child.attrs.get("id")
        if ident:
            anchors.append('<span id="' + escape(ident, quote=True) + '"></span>')
    return node.start, node.end, "".join(anchors)


def _identity_pattern(identity):
    # Derive a transient pattern from the supplied source; never persist its value.
    tokens = identity.split()
    if not 2 <= len(tokens) <= 5 or re.search(r"[\d@<>]", identity):
        raise ValueError("Support preview: review the changed identity structure")
    return re.compile(r"(?:\s|&nbsp;|&#160;|&#xA0;)+".join(re.escape(t) for t in tokens), re.I)


def _support_patches(key, tree, contact):
    patches = []
    hours = _one([n for n in tree.nodes if n.tag == "section"
                  and n.attrs.get("id") == "godziny"],
                 f"{key}: original school schedule is required")
    paragraphs = [n for n in tree.descendants(hours) if n.tag == "p"]
    identity_node = _one([n for n in paragraphs if _ROLE.match(_text(tree, n))],
                         f"{key}: review school role paragraph")
    text = _text(tree, identity_node)
    role_match = _ROLE.match(text)
    role = "Pedagog szkolny" if key == "page-297" else "Psycholog szkolny"
    identity = text[role_match.end():].strip(" :–—-.,")
    # Already processed fragments are safe to run through a second time.
    if identity == "Kontakt ze szkołą":
        return [], None, role
    pattern = _identity_pattern(identity)
    patches.append(_inside(tree, identity_node, escape(role) + " — " + _link(contact)))

    places = _one([n for n in tree.nodes if n.tag == "section"
                   and n.attrs.get("id") == "placowki"],
                  f"{key}: original support-information section is required")
    place_nodes = [n for n in tree.descendants(places) if n.tag == "li"]
    address_nodes = [n for n in place_nodes if _STREET.search(_text(tree, n))]
    if len(address_nodes) != 6:
        raise ValueError(f"{key}: review changed support-address list")
    for node in address_nodes:
        prefix = _STREET.split(_text(tree, node), maxsplit=1)[0].rstrip(" ,;–—-")
        # Institutional names and the care/referral information remain visible;
        # the detailed contact list is omitted from this public copy.
        patches.append(_inside(tree, node, escape(prefix)))
    closing = tree.markup.rfind("</", places.opening_end, places.end)
    patches.append((closing, closing,
                    '<p>Aktualne dane placówek możesz ustalić przez szkołę: '
                    + _link(contact) + ".</p>"))

    if key == "page-297":
        violence = _one([n for n in tree.nodes if n.tag == "details" and any(
            child.tag == "summary" and _text(tree, child) == "Przemoc w rodzinie"
            for child in tree.descendants(n))], f"{key}: original archive is required")
        removed = []
        for node in tree.descendants(violence):
            if node.tag != "p":
                continue
            value = _text(tree, node)
            if (_STREET.match(value) or _EMAIL.search(value)
                    or re.match(r"(?:tel\b|telefon\b|NIP\b|\d{2}-\d{3}\b)", value, re.I)):
                removed.append(node)
        if len(removed) != 6:
            raise ValueError(f"{key}: review changed archive contact block")
        for index, node in enumerate(removed):
            # Keep surrounding institution names, general information, historic
            # office schedules and all educational links. Replace contact fields.
            if index == 0:
                patches.append(_inside(tree, node, _link(
                    contact, "Informacje o kontakcie z instytucjami pomocy")))
            else:
                patches.append(_omit(tree, node))
    else:
        article = _one([n for n in tree.nodes if n.tag == "details" and any(
            child.tag == "summary" and _text(tree, child) == "Dzień Zdrowia Psychicznego"
            for child in tree.descendants(n))], f"{key}: original health article is required")
        contacts = [n for n in tree.descendants(article)
                    if n.tag == "p" and _STREET.search(_text(tree, n))]
        if len(contacts) != 3:
            raise ValueError(f"{key}: review changed private-provider block")
        # The first paragraph identifies a public institution. The other two
        # consist of private-provider identities and addresses, without an article.
        prefix = _STREET.split(_text(tree, contacts[0]), maxsplit=1)[0].rstrip(" ,;–—-")
        patches.append(_inside(tree, contacts[0], escape(prefix) + ". " + _link(contact)))
        for node in contacts[1:]:
            patches.append(_omit(tree, node))
        emotional_article = _one([n for n in tree.nodes if n.tag == "details" and any(
            child.tag == "summary" and _text(tree, child) == "Dzień Zdrowia Psychicznego – 2023"
            for child in tree.descendants(n))], f"{key}: original emotional-health article is required")
        group_paragraph = _one([n for n in tree.descendants(emotional_article)
                               if n.tag == "p" and "Fotografowie z klas:" in _text(tree, n)],
                              f"{key}: review changed student-group context")
        body = tree.markup[group_paragraph.opening_end:tree.markup.rfind(
            "</", group_paragraph.opening_end, group_paragraph.end)]
        body, photos = re.subn(r"Fotografowie z klas:\s*.*?\s+wykonali",
                               "Uczniowie wykonali", body, flags=re.S)
        body, posters = re.subn(r"graficy z klas:\s*.*?\s+oraz plastycy z klasy\s+.*?\s+projektowali",
                                "a inni uczestnicy projektowali", body, flags=re.S)
        body, drawings = re.subn(r"Uczniowie z klasy\s+.*?\s+przelali",
                                 "Uczniowie przelali", body, flags=re.S)
        if (photos, posters, drawings) != (1, 1, 1):
            raise ValueError(f"{key}: review student-group redaction")
        patches.append(_inside(tree, group_paragraph, body))
    # Do not recreate the previously rejected route to the unredacted support
    # version. Original document and institutional links stay in their context.
    for node in tree.nodes:
        if node.tag != "a":
            continue
        parsed = urlsplit(node.attrs.get("href", ""))
        if (parsed.hostname in {"zsp6tom.pl", "www.zsp6tom.pl"}
                and parsed.path in {"", "/"}
                and parse_qs(parsed.query).get("page_id") == [key.split("-")[1]]):
            patches.append(_omit(tree, node))
    return patches, pattern, role


def redact_support(key, markup, url_for):
    """Preserve reviewed non-sensitive content in 297/316/306/295.

    Apply to the original main fragment before link rewriting. The school hours
    are retained verbatim; public WP pages 297 and 316 were checked on 2026-12-03.
    Unexpected source structures stop the build without printing sensitive data.
    """
    if key not in {"page-297", "page-316", "page-306", "page-295"}:
        return markup
    tree = _Tree(markup)
    contact = url_for("page-318")
    patches, identity_pattern, role = [], None, None
    if key in {"page-297", "page-316"}:
        patches, identity_pattern, role = _support_patches(key, tree, contact)
    elif key == "page-295":
        staff = [n for n in tree.nodes if n.tag == "li" and _ROLE.search(_text(tree, n))]
        if len(staff) != 2:
            raise ValueError(f"{key}: review changed support-role list")
        for node in staff:
            value = _text(tree, node)
            match = _ROLE.search(value)
            label = "Psycholog szkolny" if match[1].lower() == "psycholog" else "Pedagog szkolny"
            tail = value[match.end():].strip(" :–—-,")
            if "kontakt przez szkołę" in tail:
                continue
            if tail:
                label += " — " + tail
            patches.append(_inside(tree, node,
                                   escape(label) + " — " + _link(contact, "kontakt przez szkołę")))
    else:
        articles = [n for n in tree.nodes if n.tag == "article"]
        if len(articles) != 22:
            raise ValueError(f"{key}: review changed council archive")
        for article in articles:
            heading = _one([n for n in tree.descendants(article) if n.tag == "h3"],
                           f"{key}: council archive heading is required")
            title = _text(tree, heading)
            if not (title in {"Andrzejki", "Dyniowy wtorek — 31 października"}
                    or title.startswith(("Walentynki —", "Wybory do Młodzieżowej Rady Miasta",
                                         "Dzień Bez Plecaka"))):
                continue
            node = _one([n for n in tree.descendants(article) if n.tag == "p"],
                        f"{key}: original council description is required")
            body = tree.markup[node.opening_end:tree.markup.rfind("</", node.opening_end, node.end)]
            original = body
            if title == "Andrzejki" or title.startswith("Walentynki —"):
                body = re.sub(r"Klasa\s+.*?\s+przygotowała", "Uczniowie przygotowali", body)
            elif title == "Dyniowy wtorek — 31 października":
                if "Prace oceniało jury." not in body:
                    body, jury_count = re.subn(r"W jury pracowały[^.]*\.", "Prace oceniało jury.", body)
                    body, care_count = re.subn(r"Opiekę sprawowała[^.]*\.",
                                               "Wydarzenie odbyło się pod opieką szkoły.", body)
                    if (jury_count, care_count) != (1, 1):
                        raise ValueError(f"{key}: review changed council identity sentences")
                body = re.sub(r"W konkursie wzięło udział\s+\d+\s+klas\.",
                              "W konkursie wzięli udział uczniowie.", body)
                body = re.sub(r"Pierwsze miejsce zajęła[^.]*\.\s*", "", body)
            elif title.startswith("Wybory do Młodzieżowej Rady Miasta"):
                body = re.sub(r"W szkolnych wyborach[^.]*mandat\.",
                              "W szkole przeprowadzono wybory przedstawiciela do Młodzieżowej Rady Miasta.", body)
                body = re.sub(r";\s*zwycięski kandydat otrzymał[^.]*głosów\.", ".", body)
            elif title.startswith("Dzień Bez Plecaka"):
                body = re.sub(r"(?:Wygrała|Zwyciężyła) klasa[^.]*\.", "Konkurs został rozstrzygnięty.", body)
            if body != original:
                patches.append(_inside(tree, node, body))

    for start, end, replacement in sorted(patches, reverse=True):
        markup = markup[:start] + replacement + markup[end:]
    if identity_pattern is not None:
        # The introductory lead repeats the schedule identity. Remove that copy,
        # including any incidental occurrence, without discarding the lead text.
        markup = identity_pattern.sub(role, markup)
    visible = " ".join(unescape(re.sub(r"<[^>]*>", " ", markup)).split())
    if key in {"page-297", "page-316", "page-306"} and _GROUP.search(visible):
        raise ValueError(f"{key}: unreviewed student-group identifiers remain; values omitted")
    if key == "page-306" and re.search(r"otrzymał\s+\d+\s+głos|troje kandydatów", visible, re.I):
        raise ValueError(f"{key}: unreviewed election details remain; values omitted")
    previous_ids = {n.attrs["id"] for n in tree.nodes if "id" in n.attrs}
    new_ids = {n.attrs["id"] for n in _Tree(markup).nodes if "id" in n.attrs}
    if not previous_ids.issubset(new_ids):
        raise ValueError(f"{key}: support redaction lost an anchor")
    return markup
