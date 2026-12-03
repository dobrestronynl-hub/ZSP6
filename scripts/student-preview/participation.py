"""Remove cohort attribution from the specifically rejected public event copies.

No original pupil names or cohort identifiers are stored as substitution rules.
Dates, subject matter and document destinations remain. Unknown cohort wording
stops the build with a value-free error instead of being silently published.
"""

from html import escape, unescape
import re

from student_content import _Tree, _apply, _inner

_COHORT = re.compile(r"\bklas(?:a|y|ie|ę|ą|ach|ami|om)?\b|\bkl\.", re.I)


def _career_text(text):
    # School programme titles and service descriptions are not participant lists.
    text = re.sub(r"\s*[–-]\s*klasa\b.*$", "", text, flags=re.I)
    text = re.sub(
        r"(w których udział wzięli uczniowie)\s+kl\.[^,]+,\s*jest to",
        r"\1 szkoły. Jest to", text, flags=re.I)
    text = re.sub(
        r"\b(uczniowie|uczniów|uczennice)\s+(?:z\s+)?klas(?:a|y|ie|ę|ą|ach|ami|om)?\s*:?.*?"
        r"(?=\s+(?:wzięli|wzięły|wraz|pierwszy|z doradcą))",
        lambda m: m[1], text, flags=re.I)
    text = re.sub(r"brały udział klasy[^.]*\.", "uczestniczyli uczniowie szkoły.", text, flags=re.I)
    text = re.sub(r"\bklasy\b.*?\buczestniczyły\b", "uczniowie uczestniczyli", text, flags=re.I)
    text = re.sub(r"dla klas\b[^.]*\.", "dla uczniów szkoły.", text, flags=re.I)
    text = re.sub(r"Opiekę nad uczniami sprawowali wychowawcy klas[^.]*\.",
                  "Opiekę nad uczniami sprawowali nauczyciele.", text, flags=re.I)
    # Omit staff/cohort attribution that is not part of the educational content.
    text = re.sub(r"Opiekę sprawowały\b.*$", "Opiekę zapewniali nauczyciele.", text, flags=re.I)
    text = re.sub(r"\s+wraz z wychowawcą p\..*?(?=\s+odwiedziły)", "", text, flags=re.I)
    text = re.sub(r"Uczniowie kształcący się w zawodzie technik fotografii i multimediów",
                  "Uczniowie", text)
    text = text.replace("Uczniowie Liceum Sztuk Plastycznych w ASP w Łodzi",
                        "Dzień otwarty w ASP w Łodzi")
    text = re.sub(r"(?:Zdjęcia|Fot\.)\s*:.*$", "", text, flags=re.I)
    return text.strip()


def redact_participation(key, markup):
    """Return a cohort-neutral copy for page-304 and post-695 only."""
    if key not in {"page-304", "post-695"}:
        return markup
    tree = _Tree(markup)
    before_ids = {n.attrs["id"] for n in tree.nodes if "id" in n.attrs}
    patches = []
    for node in tree.nodes:
        if node.tag not in {"p", "h1", "h2", "h3", "h4", "summary"}:
            continue
        text = tree.text(node)
        if key == "page-304":
            changed = _career_text(text)
        else:
            changed = re.sub(r"Uczennice\s+klasy\b.*?\bprzygotowały kiermasz\.",
                             "W szkole przygotowano kiermasz.", text, flags=re.I)
            if text == "Pełne archiwum":
                changed = "Archiwum działań"
            elif text.startswith("To wybór działań Szkolnego Koła Wolontariatu."):
                changed = ("To wybór działań Szkolnego Koła Wolontariatu: kiermaszów, "
                           "zbiórek, kwest i współpracy z placówkami.")
        if changed != text:
            if any(n.tag in {"a", "img", "table"} for n in tree.within(node)):
                raise ValueError(f"{key}: participation redaction requires link/media review")
            patches.append(_inner(tree, node, escape(changed)))
    for node in tree.nodes:
        if node.tag != "a":
            continue
        href = unescape(node.attrs.get("href", ""))
        field = "page_id" if key.startswith("page-") else "p"
        if re.fullmatch(r"https?://(?:www\.)?zsp6tom\.pl/\?" + field + "=" + key.split("-")[1], href):
            patches.append((node.start, node.end, ""))
    result = _apply(markup, patches)
    after = _Tree(result)
    for node in after.nodes:
        if node.tag in {"p", "h1", "h2", "h3", "h4", "summary"} and _COHORT.search(after.text(node)):
            raise ValueError(f"{key}: unreviewed cohort attribution remains; value omitted")
    if not before_ids.issubset({n.attrs["id"] for n in after.nodes if "id" in n.attrs}):
        raise ValueError(f"{key}: participation redaction would remove a source anchor")
    return result
