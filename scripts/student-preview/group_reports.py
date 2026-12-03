"""Narrow anonymisation of three public reports, without source identities.

The caller supplies the complete reviewed main fragment. Dates, project finances,
teaching activities and school-level sport reports are kept. This module has no
file or network I/O; neither its rules nor its errors contain original group data.
"""

from html import escape, unescape
from html.parser import HTMLParser
import re


_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
         "meta", "param", "source", "track", "wbr"}
_SEX_COUNTS = re.compile(r"\(\s*\d+\s*K\s*,\s*\d+\s*M\s*\)", re.I)
_PEOPLE_COUNTS = re.compile(
    r"\b\d+\s+(?:uczniów|nauczycieli|fryzjerów|uczestników|osób|osoba)\b", re.I)
_CLASS_REFERENCE = re.compile(
    r"\bklas(?:a|y|ę|ie|ach|ami|om)?\s*:?\s+(?:[IVX]+|\d+)(?:\b|[A-Za-z])", re.I)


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

    def text(self, node):
        return " ".join(unescape(re.sub(
            r"<[^>]*>", " ", self.markup[node.start:node.end])).split())

    def inside(self, node):
        closing = self.markup.rfind("</", node.opening_end, node.end)
        if closing < node.opening_end:
            raise ValueError("Group reports: malformed source container")
        return self.markup[node.opening_end:closing], closing

    def replace(self, node, content):
        _, closing = self.inside(node)
        descendants = [n for n in self.nodes if node.start < n.start < node.end]
        anchors = "".join('<span id="' + escape(n.attrs["id"], quote=True) + '"></span>'
                          for n in descendants if "id" in n.attrs)
        return (node.start, node.end, self.markup[node.start:node.opening_end]
                + anchors + content + self.markup[closing:node.end])


def _one(nodes, key, purpose):
    if len(nodes) != 1:
        raise ValueError(f"{key}: review changed {purpose} structure")
    return nodes[0]


def _project(tree):
    key = "page-498"
    patches = []
    # The introductory statistic repeats a participant count outside paragraphs.
    for node in tree.nodes:
        if "stat" in node.attrs.get("class", "").split() and "uczniów objętych wsparciem" in tree.text(node):
            patches.append(tree.replace(node, "<strong>Rozwój</strong><span>umiejętności zawodowych uczniów</span>"))
    summary = _one([n for n in tree.nodes if n.tag == "p"
                    and "Celem głównym projektu" in tree.text(n)], key, "project summary")
    raw, _ = tree.inside(summary)
    marker = "Grupę docelową projektu stanowiło"
    if marker in raw:
        before, _ = raw.split(marker, 1)
        before = _SEX_COUNTS.sub("", before)
        before, count = re.subn(r"zatrudnienia\s+\d+\s+uczniów", "zatrudnienia uczniów", before)
        if count != 1:
            raise ValueError(f"{key}: review changed project objective")
        before = re.sub(r"uczniów\s{2,}", "uczniów ", before)
        replacement = (before + "W projekcie uczestniczyli uczniowie Liceum Plastycznego "
            "i Technikum nr 5, kształcący się w zawodach plastyka, fototechnika, "
            "technika cyfrowych procesów graficznych i technika usług fryzjerskich, "
            "oraz nauczyciele przedmiotów zawodowych i pedagog szkolny.")
        patches.append(tree.replace(summary, replacement))
    elif "W projekcie uczestniczyli uczniowie Liceum Plastycznego" not in raw:
        raise ValueError(f"{key}: review changed participant summary")

    for node in tree.nodes:
        if node.tag != "li":
            continue
        text = tree.text(node)
        if not (_PEOPLE_COUNTS.search(text) or _SEX_COUNTS.search(text)):
            continue
        content = _SEX_COUNTS.sub("", text)
        content = re.sub(r"\s*\(co stanowi\s+\d+\s*%\s+uczniów objętych wsparciem\)", "", content)
        if re.match(r"^\d+\s+osoba\s+ukończyła\s+studia podyplomowe", content):
            content = re.sub(r"^\d+\s+osoba\s+ukończyła", "Ukończono", content)
            content = content.replace("i uzyskała kwalifikacje", "i uzyskano kwalifikacje")
        else:
            subjects = {
                "osób": "Uczestnicy", "uczniów": "Uczniowie",
                "nauczycieli": "Nauczyciele", "uczestników": "Uczestnicy",
                "fryzjerów": "Uczestnicy kierunku fryzjerskiego",
            }
            for noun, replacement in subjects.items():
                content = re.sub(r"^\d+\s+" + noun + r"\b", replacement, content)
            for old, new in (("wzięło udział", "wzięli udział"), ("ukończyło", "ukończyli"),
                             ("odbyło", "odbyli"), ("uzyskało", "uzyskali"),
                             ("nabyło", "nabyli"), ("i instruktorów", "i instruktorzy")):
                content = content.replace(old, new)
            content = re.sub(r"dla\s+\d+\s+uczniów", "dla uczniów", content)
            content = content.replace("zawodu, uzyskali", "zawodu uzyskali")
        content = re.sub(r"\s{2,}", " ", content)
        if _PEOPLE_COUNTS.search(content) or _SEX_COUNTS.search(content):
            raise ValueError(f"{key}: review new participant-count wording")
        patches.append(tree.replace(node, escape(content)))
    return patches


def _sport(tree):
    key = "post-492"
    patches = []
    sections = [n for n in tree.nodes if n.tag == "section" and n.attrs.get("id") == "turniej"]
    section = _one(sections, key, "tournament")
    panels = [n for n in tree.nodes if "sport-results" in n.attrs.get("class", "").split()
              and section.start < n.start < section.end]
    if len(panels) > 1:
        raise ValueError(f"{key}: review changed class-result panels")
    if panels:
        # A class ranking cannot be anonymised by replacing each identifier with
        # a pseudonym. Omit the ranking itself, retaining the event narrative.
        panel = panels[0]
        anchors = "".join('<span id="' + escape(n.attrs["id"], quote=True) + '"></span>'
                          for n in tree.nodes if panel.start <= n.start < panel.end and "id" in n.attrs)
        patches.append((panel.start, panel.end, anchors))
        paragraph = _one([n for n in tree.nodes if n.tag == "p"
                          and section.start < n.start < section.end
                          and "Poniżej trzy najwyższe miejsca" in tree.text(n)], key, "ranking introduction")
        content, _ = tree.inside(paragraph)
        content, count = re.subn(r"\s*Poniżej trzy najwyższe miejsca w każdej kategorii\.", "", content)
        if count != 1:
            raise ValueError(f"{key}: review changed ranking introduction")
        patches.append(tree.replace(paragraph, content))
    return patches


def _ecology(tree):
    patches = []
    for node in tree.nodes:
        if node.tag != "p" or not _CLASS_REFERENCE.search(tree.text(node)):
            continue
        content, _ = tree.inside(node)
        content, count = re.subn(r"Uczniowie\s+klasy\s+[^<.!?;]+?\s+uczestniczyli", "Uczniowie uczestniczyli", content)
        if count != 1:
            raise ValueError("post-689: review changed class participation wording")
        patches.append(tree.replace(node, content))
    return patches


def redact_group_reports(key, markup):
    """Return the complete report with only the identified group data removed."""
    if key not in {"page-498", "post-492", "post-689"}:
        return markup
    tree = _Tree(markup)
    patches = {"page-498": _project, "post-492": _sport, "post-689": _ecology}[key](tree)
    patches.sort(reverse=True)
    for (start, _, _), (_, previous_end, _) in zip(patches, patches[1:]):
        if previous_end > start:
            raise ValueError(f"{key}: overlapping group redactions")
    for start, end, replacement in patches:
        markup = markup[:start] + replacement + markup[end:]
    final = _Tree(markup)
    visible = unescape(re.sub(r"<[^>]*>", " ", markup))
    if _CLASS_REFERENCE.search(visible):
        raise ValueError(f"{key}: unhandled class participation detail")
    if key == "page-498" and (_PEOPLE_COUNTS.search(visible) or _SEX_COUNTS.search(visible)):
        raise ValueError(f"{key}: unhandled participant profile detail")
    if key == "post-492" and any("sport-results" in n.attrs.get("class", "").split() for n in final.nodes):
        raise ValueError(f"{key}: class ranking remains")
    if not {n.attrs["id"] for n in tree.nodes if "id" in n.attrs}.issubset(
            {n.attrs["id"] for n in final.nodes if "id" in n.attrs}):
        raise ValueError(f"{key}: a public anchor was lost")
    return markup
