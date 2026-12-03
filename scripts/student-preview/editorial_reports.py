"""Event reports for public review, limited to school activities and topics."""
from html import escape
from group_reports import _Tree

# The keys identify stable passages without storing personal names or cohort IDs.
PASSAGES = {
    "post-689": {
        "Uczniowie uczestniczyli w akcji": "W ramach akcji Sprzątanie Świata uporządkowano otoczenie szkoły.",
    },
    "post-695": {
        "Szkoła przekazała dary na świąteczne prezenty": "Świąteczne dary trafiły do lokalnych placówek opiekuńczych.",
        "Wolontariusze szkoły uczestniczyli": "Szkoła włączyła się w zbiórkę podczas 34. Finału Wielkiej Orkiestry Świątecznej Pomocy.",
        "Uczniowie kierunku fryzjerskiego": "W ramach współpracy z placówką zorganizowano strzyżenie i koloryzację włosów.",
    },
    "post-2396": {
        "W klasach pierwszych": "Lekcje o zagrożeniach związanych z hazardem w internecie były częścią kampanii „Nie daj się wciągnąć. MÓW DO MNIE – #TokTuMi”.",
        "Rodzice pierwszoklasistów": "Podczas spotkania dla rodziców rozmawiano o relacjach z dorastającą młodzieżą i możliwościach wsparcia.",
        "Spotkanie łączyło": "Rozmowę o wartościach i profilaktyce uzależnień połączono z warsztatem twórczym wykorzystującym dioramę.",
        "Podczas szkolnego wydarzenia chętni": "W szkole odbyła się akcja edukacyjna poświęcona profilaktyce zdrowotnej.",
        "Pełne archiwum": "Archiwum szkolnych działań",
        "Prezentujemy wybrane relacje ze szkolnej profilaktyki": "W archiwum zebrano tematy szkolnych spotkań, kampanii i warsztatów.",
    },
    "post-23120": {
        "Ślubowanie pierwszoklasistów": "Ślubowanie szkolne",
        "Podczas szkolnej uroczystości pierwszoklasiści": "W programie święta szkoły znalazły się ślubowanie, wykład o życiu i twórczości patrona oraz występy artystyczne.",
        "Uczennice uczestniczyły": "Szkolna relacja z ogólnopolskiego konkursu fryzjerskiego w Ciechanowcu odnotowuje kwalifikację do etapu centralnego.",
        "Uczniowie kierunku fotograficznego": "Spotkanie z fotografem poświęcono pracy w zawodzie oraz oświetleniu studyjnemu.",
        "Drużyny dziewcząt i chłopców": "Turniej obejmował fazę grupową i mecze pucharowe. Relację można znaleźć w dziale sportowym.",
        "Pełne archiwum": "Archiwum wiadomości",
        "Ten podgląd pokazuje wybrane wiadomości": "Tu zebrano wybrane wiadomości szkolne. Do relacji tematycznych prowadzą odnośniki powyżej.",
    },
}

def redact_events(key, markup):
    rules = PASSAGES[key]
    tree = _Tree(markup)
    patches = []
    for prefix, copy in rules.items():
        matches = [node for node in tree.nodes if node.tag in ("p", "h2", "h3") and tree.text(node).startswith(prefix)]
        if len(matches) != 1:
            raise ValueError(f"{key}: changed report needs editorial review")
        patches.append(tree.replace(matches[0], escape(copy)))
    for start, end, text in sorted(patches, reverse=True):
        markup = markup[:start] + text + markup[end:]
    return markup

