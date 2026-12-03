"""Role-only copies of explicitly publication-blocked records.

Run redact_staff_roles(key, main_markup) before signing the final HTML and before
polish_copy. This deliberately does not inspect or change any other record.
No list of people, original personal values or source data is stored here.
The historical school patron and the public subject of the reports are retained.
"""

from html import escape, unescape
import re


_CAP = r"[A-ZĄĆĘŁŃÓŚŹŻ][a-ząćęłńóśźż]+(?:[-–—][A-ZĄĆĘŁŃÓŚŹŻ][a-ząćęłńóśźż]+)?"
_PERSON_CONTEXT = re.compile(
    r"\b(?i:pan(?:i|ią|ie|owie)?|ksiądz|ks\.|dr|mgr|aktora)\s+"
    r"(?:(?i:mgr|dr|inż\.?|dyrektor|wicedyrektor)\s+)*"
    + _CAP + r"\s+" + _CAP,
)
_PARAGRAPH = re.compile(r"(?P<open><p\b[^>]*>)(?P<body>.*?)</p>", re.S)
_GUEST_ROLE = re.compile(
    r"(?:,|[–—])\s*(?P<role>(?:naczelnik|przewodnicząca|artyści|asystent|"
    r"prezes|starosta|zastępca|członek|doktorantka|proboszcz|reprezentujący)\b.*)$", re.I,
)


def _plain(markup):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "", markup))).strip()


def _organizers(text):
    result = "Uroczystość przygotował zespół nauczycielski. "
    if "szafirową pracownię" in text:
        result += "Scenografia nawiązywała do szafirowej pracowni Wyspiańskiego. "
    elif "Dekoracja sali" in text:
        result += "Przygotowano również dekorację sali. "
    if "muzyczną i multimedialną" in text:
        result += "Nauczyciele zadbali o oprawę muzyczną i multimedialną."
    return result.strip()


def _oath_report(text):
    # Keep the original account of the school tradition before the personalized
    # congratulations. Some source paragraphs also contain the lecture and credits.
    prefix, remainder = text.split("Po wypowiedzeniu", 1)
    parts = [prefix.strip()]
    if "odczytała pani wicedyrektor" in remainder:
        parts.append("Rotę ślubowania odczytała wicedyrektor szkoły.")
    wishes = remainder.split("W drugiej części", 1)[0]
    if re.search(r"\b(?:pan\b|ks\.|ksiądz\b|pani (?!dyrektor))", wishes):
        ending = " oraz starsi uczniowie" if "uczniowie klas starszych" in wishes else ""
        parts.append("Życzenia uczniom przekazali przedstawiciele dyrekcji i zaproszeni goście" + ending + ".")
    else:
        parts.append("Życzenia uczniom przekazała dyrekcja szkoły.")
    lecture = re.search(r"wygłosi[łła]+ prelekcję(.*?)(?=Obchody Dnia Patrona|$)", remainder)
    if lecture:
        suffix = lecture[1].strip()
        if "witrażom" in suffix:
            parts.append("Przedstawiciel muzeum wygłosił prelekcję " + suffix)
        else:
            parts.append("Zaproszona prelegentka wygłosiła prelekcję " + suffix)
    if "przygotowały panie" in remainder:
        parts.append(_organizers(remainder))
    return " ".join(parts)


def _patron_paragraph(match):
    text = _plain(match["body"])
    replacement = None
    if "nazwiska zaproszonych gości" in text:
        replacement = text.replace("nazwiska zaproszonych gości", "funkcje zaproszonych gości")
    elif re.match(r"^(?:Pan\b|Pani\b|Panowie\b|Ksiądz\b)", text):
        role = _GUEST_ROLE.search(text)
        if not role:
            raise ValueError("An unrecognized guest entry needs a role-only editorial version")
        replacement = role["role"].strip()
        replacement = re.sub(r"^reprezentujący\b", "przedstawiciel", replacement, flags=re.I)
        replacement = replacement[:1].upper() + replacement[1:]
    elif "Uroczystość uświetnił wykład" in text and "który wygłosiła dr" in text:
        replacement, count = re.subn(r"który wygłosiła dr .*? z (?=Zakładu)",
                                     "który wygłosiła przedstawicielka ", text, count=1)
        if count != 1:
            raise ValueError("The patron lecture needs a verified role-only description")
    elif text.startswith("Tradycją") and "Po wypowiedzeniu" in text:
        replacement = _oath_report(text)
    elif "w wykonaniu krakowskiego aktora" in text:
        replacement, count = re.subn(r"w wykonaniu krakowskiego aktora .*?(?=\. Spektakl)",
                                     "w wykonaniu zaproszonego aktora z Krakowa", text, count=1)
        if count != 1:
            raise ValueError("The theatre report needs a verified role-only description")
    elif text.startswith("Po spektaklu uczniowie odbyli krótkie warsztaty teatralne"):
        replacement = "Po spektaklu uczniowie odbyli krótkie warsztaty teatralne prowadzone przez zaproszonego aktora."
    elif text.startswith("Obchody") and "przygotowały panie" in text:
        replacement = _organizers(text)
    elif text.startswith("W drugiej części uroczystości uczniowie odegrali") and "Następnie pan" in text:
        first = text.split("Następnie pan", 1)[0].strip()
        replacement = (first + " Przedstawiciel muzeum wygłosił prelekcję na temat życia i twórczości Stanisława Wyspiańskiego. "
                       "Na zakończenie jeden z zaproszonych gości skierował do młodzieży słowa podkreślające wyjątkowość patrona szkoły.")
    elif text.startswith("W drugiej części uroczystości pani") and "wygłosiła prelekcję" in text:
        replacement = "W drugiej części uroczystości zaproszona prelegentka wygłosiła prelekcję" + text.split("wygłosiła prelekcję", 1)[1]
    elif "wywiadu z wnuczką naszego patrona, panią" in text:
        replacement = text.split("wywiadu z wnuczką naszego patrona, panią", 1)[0] + "wywiadu z wnuczką naszego patrona."
    if replacement is None:
        return match[0]
    if re.search(r"<a\b", match["body"], re.I):
        raise ValueError("A personal report containing links needs an explicit preservation decision")
    return match["open"] + escape(replacement, quote=False) + "</p>"


def redact_staff_roles(key, markup):
    """Anonymize only the explicitly reviewed personal credits in five records.

    All other keys return their original bytes. A marker makes this explicit
    editorial transform idempotent; unknown source structures fail closed.
    """
    if key not in {"page-291", "page-308", "post-2524", "page-1749", "page-2803"}:
        return markup
    if not isinstance(markup, str):
        raise TypeError("The staff redactor expects main HTML")
    if 'data-staff-redacted="true"' in markup:
        return markup
    mains = list(re.finditer(r"<main\b[^>]*>", markup))
    if len(mains) != 1 or "</main>" not in markup:
        raise ValueError("The staff redactor expects one complete main element")
    original_links = re.findall(r"\bhref\s*=\s*(?:\"[^\"]*\"|'[^']*')", markup)
    if key == "page-291":
        fields = list(re.finditer(r'<p\b(?=[^>]*\bclass="[^"]*\bperson-name\b)[^>]*>.*?</p>', markup, re.S))
        if len(fields) != 3:
            raise ValueError("The leadership source needs its three explicit person fields")
        # The existing three role headings remain. Removing the name paragraphs
        # avoids a duplicate role label and publishes no personal-value list.
        result = markup
        for field in reversed(fields):
            result = result[:field.start()] + result[field.end():]
        for field in fields:
            original_value = _plain(field[0])
            if original_value and original_value in _plain(result):
                raise ValueError("A leadership value remains elsewhere in the main content")
        role_headings = re.findall(r"<h2\b[^>]*>(.*?)</h2>", result, re.S)
        if sum(bool(re.match(r"(?:Dyrektor|Wicedyrektor|Kierownik)\b", _plain(h))) for h in role_headings) != 3:
            raise ValueError("All three leadership roles must remain visible")
    elif key == "page-308":
        result = _PARAGRAPH.sub(_patron_paragraph, markup)
        if result == markup:
            raise ValueError("The patron source was not recognized for role-only editing")
        if _PERSON_CONTEXT.search(_plain(result)):
            raise ValueError("A named-person context remains in the patron main content")
        if "Stanisław Wyspiański" not in _plain(result):
            raise ValueError("The historical patron must remain identified")
    elif key == "post-2524":
        # This credit identifies a living workshop guest. Retain the three
        # professional roles and the full account of the studio demonstration.
        # Match the role context, never a stored person's name.
        credit = re.compile(
            r"(?P<roles>Uczniowie poznali kulisy pracy fotografa, operatora i art directora)"
            r"\s+(?P<person>" + _CAP + r"(?:\s+" + _CAP + r")+)(?=\.)"
        )
        credits = list(credit.finditer(markup))
        if len(credits) != 1:
            raise ValueError("The professional report needs its single guest credit")
        result = credit.sub(lambda match: match["roles"], markup)
        if credits[0]["person"] in _plain(result):
            raise ValueError("A professional guest value remains elsewhere in the main content")
    else:
        if key == "page-1749":
            credit = re.compile(
                r"(?P<role>\bKapitan)\s+(?P<person>" + _CAP + r")"
                r"(?=\s+wraz\s+ze\s+swoją\s+załogą)"
            )
        else:
            credit = re.compile(
                r"(?P<role>\bwnuczką autora),\s+(?P<person>" + _CAP
                + r"(?:\s+" + _CAP + r")+)(?=\s*[:–—])"
            )
        credits = list(credit.finditer(markup))
        if len(credits) != 1:
            raise ValueError("The archived report needs its single role-based personal credit")
        result = credit.sub(lambda match: match["role"], markup)
        if credits[0]["person"] in _plain(result):
            raise ValueError("An archived participant value remains elsewhere in the main content")
    if re.findall(r"\bhref\s*=\s*(?:\"[^\"]*\"|'[^']*')", result) != original_links:
        raise ValueError("Role-only editing must preserve every existing link")
    return result.replace(mains[0][0], mains[0][0][:-1] + ' data-staff-redacted="true">', 1)
