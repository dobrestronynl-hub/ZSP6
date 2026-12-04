"""Package the current school pages for a later, separately approved WP integration.

``root`` is the public tree containing content/, szkola/ and projekt/. Only the
old manifest and its filenames are reused; old editor content is never copied.
The default writes a NEW archive. ``--check`` builds and verifies it in memory.
"""

import argparse
from collections import Counter
from hashlib import sha256
from html import escape, unescape
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re
import tempfile
from urllib.parse import parse_qs, unquote, urljoin, urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


HOST = "https://dobrestronynl-hub.github.io"
PREFIX = "/ZSP6/szkola/"
HOME = "page-13211"
VERSION_TOKEN = "__ZSP6_REVIEW_VERSION__"
BASELINE = "projekt/materialy/zsp6-materialy-wordpress.zip"
MAIN = re.compile(r"<main\b[^>]*>.*?</main\s*>", re.I | re.S)
DIALOG = re.compile(r"<dialog\b[^>]*>.*?</dialog\s*>", re.I | re.S)
TAG = re.compile(r"<[A-Za-z][^>]*>")
ATTR = re.compile(r"\b(href|src|poster)\s*=\s*([\"'])(.*?)\2", re.I | re.S)
CSS_URL = re.compile(r"url\(\s*([\"']?)([^)\"']+)\1\s*\)", re.I)


class Document(HTMLParser):
    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.meta, self.assets, self.h1 = {}, [], 0
        self.feed(markup)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "meta" and attrs.get("name", "").startswith("zsp6-"):
            name = attrs["name"]
            if name in self.meta:
                raise ValueError(f"Duplicate version metadata: {name}")
            self.meta[name] = attrs.get("content")
        if tag == "link" and "stylesheet" in attrs.get("rel", "").split():
            self.assets.append(attrs["href"])
        if tag == "script" and attrs.get("src"):
            self.assets.append(attrs["src"])
        if tag == "h1":
            self.h1 += 1


def _source_url(item):
    if item["key"] == HOME:
        return "https://zsp6tom.pl/"
    parameter = "page_id" if item["type"] == "page" else "p"
    return f'https://zsp6tom.pl/?{parameter}={item["wp_id"]}'


def _load(root):
    registry_bytes = (root / "content/inventory.json").read_bytes()
    registry = json.loads(registry_bytes.decode("utf-8-sig"))
    entries = registry["items"]
    items = {item["key"]: item for item in entries}
    if len(entries) != 43 or len(items) != 43:
        raise ValueError("The registry must contain 43 unique records")
    if Counter(i["type"] for i in entries) != {"page": 30, "post": 13}:
        raise ValueError("Expected 30 pages and 13 posts")
    with ZipFile(root / BASELINE) as archive:
        old = json.loads(archive.read("manifest.json"))
        old_paths = set(archive.namelist())
    previous = {entry["klucz"]: entry for entry in old}
    if len(old) != 43 or set(previous) != set(items):
        raise ValueError("Baseline paths and current registry must cover the same records")
    routes = {}
    for key, item in items.items():
        if type(item.get("wp_id")) is not int or item["wp_id"] < 1 or key != f'{item["type"]}-{item["wp_id"]}':
            raise ValueError(f"{key}: inconsistent WordPress identity")
        for field in ("title", "slug", "modified", "issue_url", "source_url"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                raise ValueError(f"{key}: missing {field}")
        commit, version = item.get("reviewed_commit"), item.get("review_version")
        if not re.fullmatch(r"[a-f0-9]{40}", commit or ""):
            raise ValueError(f"{key}: a real reviewed commit is required")
        if not re.fullmatch(r"[a-f0-9]{64}", version or ""):
            raise ValueError(f"{key}: missing current school review_version")
        review = f"{HOST}/ZSP6/projekt/podglady/{key}/{commit}/index.html"
        if item.get("review_url") != review:
            raise ValueError(f"{key}: review URL does not identify its commit")
        if item.get("workflow_status") not in {"in_review", "changes_requested", "approved", "integrated", "published"}:
            raise ValueError(f"{key}: no completed version available for review")
        if item.get("approved_commit") and item["approved_commit"] != commit:
            raise ValueError(f"{key}: approval belongs to a different commit")
        if item.get("approved_commit") and not item.get("approval_reference"):
            raise ValueError(f"{key}: approval reference is required")
        if item.get("workflow_status") in {"approved", "integrated", "published"}:
            if item.get("approved_commit") != commit or not item.get("approval_reference"):
                raise ValueError(f"{key}: approval evidence is required")
        route = previous[key]["proponowana_sciezka"]
        if not re.fullmatch(r"/(?:[a-z0-9-]+/)*", route) or route in routes.values():
            raise ValueError(f"{key}: unsafe or duplicate route")
        if previous[key]["id"] != item["wp_id"] or previous[key]["typ"] != item["type"]:
            raise ValueError(f"{key}: baseline identity mismatch")
        routes[key] = route
    if routes.get(HOME) != "/":
        raise ValueError("The homepage must retain its root route")
    return items, previous, routes, old_paths, registry_bytes


def _page_url(route):
    return HOST + PREFIX + route.lstrip("/")


def _wp_link(value, base, items, routes):
    """Resolve only known school routes; external documents and anchors survive."""
    value = unescape(value)
    if not value or value.startswith("#"):
        return value
    parsed = urlsplit(urljoin(base, value))
    if parsed.scheme not in {"http", "https"} or parsed.netloc != urlsplit(HOST).netloc:
        return value
    target = None
    if parsed.path.startswith(PREFIX):
        path = parsed.path.removesuffix("index.html")
        for extra in ("galerie/", "pedagog-i-psycholog-szkolny/"):
            if path == PREFIX + extra and not parsed.query and not parsed.fragment:
                return "/" + extra
        lookup = {PREFIX + route.lstrip("/"): key for key, route in routes.items()}
        target = lookup.get(path if path.endswith("/") else path + "/")
        if not target:
            raise ValueError(f"Unmapped internal school link: {value}")
        if parsed.query:
            raise ValueError(f"Unexpected query on an internal school route: {value}")
    elif parsed.path.rstrip("/") == "/ZSP6/projekt/przejdz":
        target = parse_qs(parsed.query).get("id", [None])[0]
    else:
        match = re.fullmatch(r"/ZSP6/projekt/(?:podglady|wersje)/((?:page|post)-\d+)/[a-f0-9]{40,64}/(?:index.html)?", parsed.path)
        if match:
            target = match[1]
    if target is None:
        return value
    if target not in items:
        raise ValueError(f"Unknown WordPress destination: {value}")
    return _source_url(items[target]) + ("#" + parsed.fragment if parsed.fragment else "")


class Assets:
    """Copy only assets actually referenced by this final page, in load order."""

    def __init__(self, root, base, key, items, routes):
        self.root, self.base, self.key = root, base, key
        self.items, self.routes = items, routes
        self.files, self.origins, self.order = {}, {}, []

    def add(self, address, load=False, base=None):
        url = urlsplit(urljoin(base or self.base, unescape(address)))
        if url.netloc != urlsplit(HOST).netloc or not url.path.startswith(PREFIX + "assets/"):
            raise ValueError(f"{self.key}: asset outside the final school tree: {address}")
        tail = unquote(url.path[len("/ZSP6/"):])
        path = (self.root / tail).resolve()
        if not path.is_relative_to((self.root / "szkola/assets").resolve()) or not path.is_file():
            raise ValueError(f"{self.key}: missing or unsafe asset {address}")
        name = re.sub(r"-[a-f0-9]{16,64}(?=\.[a-z0-9]+$)", "", path.name)
        if name in {"navigation.css", "navigation.js"}:
            return None
        if load and name not in self.order:
            self.order.append(name)
        if name in self.origins:
            if self.origins[name]["path"] != tail:
                raise ValueError(f"{self.key}: conflicting asset filename {name}")
            return name
        blob = path.read_bytes()
        self.origins[name] = {"path": tail, "sha256": sha256(blob).hexdigest()}
        if path.suffix == ".css":
            text = blob.decode("utf-8-sig")
            def css_url(match):
                source = match[2].strip()
                if source.startswith(("data:", "#", "https://", "http://", "//")):
                    return match[0]
                dependency = self.add(source, base=url.geturl())
                if dependency is None:
                    raise ValueError("Content CSS must not import review navigation")
                return 'url("' + dependency + '")'
            text = CSS_URL.sub(css_url, text)
            if re.search(r"@import\s+[\"']", text, re.I):
                raise ValueError(f"{self.key}: inspect unhandled CSS @import")
            blob = text.encode("utf-8")
        if self.key == "page-318" and name in {"contact-help.js", "contact.js"}:
            text = blob.decode("utf-8-sig")
            translate = lambda address: _wp_link(address, self.base, self.items, self.routes)
            if name == "contact-help.js":
                pattern = r'\burl:\s*("(?:[^"\\]|\\.)*")'
                text, count = re.subn(pattern, lambda m: "url: " + json.dumps(translate(json.loads(m[1])), ensure_ascii=False), text)
                if count != 6:
                    raise ValueError("Contact demo changed: review its six destination mappings")
            else:
                pattern = r"const projectLinks = new Set\((\[[^;]+\])\);"
                match = re.search(pattern, text)
                if not match:
                    raise ValueError("Contact link allowlist changed; review its WP adaptation")
                allowed = [translate(value) for value in json.loads(match[1])]
                text = text[:match.start(1)] + json.dumps(allowed, ensure_ascii=False) + text[match.end(1):]
                text = text.replace("target.pathname !== location.pathname || !target.hash", "target.origin !== location.origin || target.pathname !== location.pathname || target.search !== location.search || !target.hash")
            blob = text.encode("utf-8")
        self.files[name] = blob
        return name


def _fragment(markup, key, base, assets, items, routes):
    mains = list(MAIN.finditer(markup))
    if len(mains) != 1 or len(re.findall(r"<main\b", markup, re.I)) != 1:
        raise ValueError(f"{key}: expected one complete main element")
    main = mains[0]
    outside = markup[:main.start()] + markup[main.end():]
    content = re.sub(r"^<main\b", "<div", main[0], count=1, flags=re.I)
    content = re.sub(r"</main\s*>$", "</div>", content, flags=re.I)
    content += "\n" + "\n".join(DIALOG.findall(outside))
    if Document(content).h1 != 1:
        raise ValueError(f"{key}: editor content must have exactly one H1")
    if re.search(r'<(?:script|style)\b|\bsrcset\s*=', content, re.I):
        raise ValueError(f"{key}: inspect inline executable content or srcset before packaging")
    if re.search(r"\bclass=[\"'][^\"']*\b(?:school-header|school-footer|school-navigation|school-review|preview-bar|z6-preview)\b", content):
        raise ValueError(f"{key}: review or global navigation leaked into editor content")
    def tag(match):
        def attribute(attr):
            kind, quote, value = attr.groups()
            absolute = urlsplit(urljoin(base, unescape(value)))
            if absolute.netloc == urlsplit(HOST).netloc and absolute.path.startswith(PREFIX + "assets/"):
                filename = assets.add(value)
                if filename is None:
                    raise ValueError("Review assets must not occur in the editor fragment")
                value = "assets/" + filename
            elif kind.lower() == "href":
                value = _wp_link(value, base, items, routes)
            return kind + "=" + quote + escape(unescape(value), quote=True) + quote
        return ATTR.sub(attribute, match[0])
    content = TAG.sub(tag, content)
    if re.search(r"href=[\"'][^\"']*/ZSP6/(?:szkola|projekt)/", content):
        raise ValueError(f"{key}: an unresolved preview URL remains in editor content")
    return "<!-- wp:html -->\n" + content.strip() + "\n<!-- /wp:html -->\n"


README = """# Aktualne materiały do integracji ZSP nr 6

Pakiet zawiera 30 stron i 13 wpisów z końcowej wspólnej witryny. Treści pochodzą
wyłącznie z HTML zgodnego bajtowo z aktualnym podglądem każdej wersji. Nie kopiowano
treści ani zasobów ze starego ZIP-a. Manifest zachowuje jego identyfikatory,
proponowane ścieżki i układ katalogów. Statusy oraz dowody akceptacji pochodzą
z rejestru; przygotowanie ZIP-a nie jest akceptacją ani wdrożeniem.

1. Porównaj stan WordPressa z datą źródła i zachowaj późniejsze aktualizacje.
   Integruj po zatwierdzeniu dokładnego SHA, na kopii testowej z aktualnym backupem.
2. Zachowaj typ i ID rekordu. Wstaw editor.html w edytorze kodu jako blok HTML.
   Fragment ma własny H1; wyłącz drugi tytuł generowany przez szablon. Nie zawiera
   wspólnego menu, stopki, panelu recenzji ani skryptu nawigacji z podglądów.
   W motywie ustaw znak i odsyłacz do BIP ZSP nr 6 w nagłówku i stopce. Na stronie
   głównej odtwórz też godło, pasek z wyszukiwaniem oraz dostęp do mapy i narzędzi
   czytania. Oceniane wzorce zawierają pliki chrome_school.py i home_tools.py
   w scripts/student-preview/ oraz oficjalne grafiki z opisem w symbole.md.
3. Dołącz zasoby z assets/ w kolejności `zasoby` w manifest.json. Ładuj je tylko
   dla właściwego rekordu. CSS zachowuje wygląd wersji do oceny, lecz zawiera też
   ogólne reguły body/:root: dopasuj wspólny motyw i sprawdź jego kolizje na kopii.
   Jeżeli fragment wskazuje assets/, zastąp ten adres rzeczywistym URL zasobu
   motywu lub biblioteki mediów. Nie wklejaj JavaScriptu do edytora WordPressa.
4. Linki do nowych tras szkoły przepisano na istniejące adresy WP (?page_id=…
   i ?p=…), z zachowaniem kotwic. Proponowane przyjazne ścieżki nie zmieniają
   istniejących permalinków. Dotychczasowe dokumenty zachowują publiczne URL.
5. Link do własnego starego rekordu oznaczony data-school-source nadal wymaga
   decyzji archiwalnej: przed podmianą zapewnij trwały dostęp do pełnej historii
   i zastąp link adresem archiwum. Nie usuwaj istniejących treści lub załączników
   na podstawie samego pakietu; sprawdź uwagi w README danej pozycji.
6. Kontakt: załaduj contact.css, potem contact-help.js i contact.js jako skrypty
   defer (drugi zależy od pierwszego). Baza pozostaje demonstracją. Jej odnośniki
   i allowlista zostały przepisane na właściwe WP ID, a kotwice kontaktowe są
   lokalne. Zachowaj dialog i jego identyfikatory z editor.html. Podgląd nie zawiera
   bezpośrednich danych telefonu/e-maila: także bez JS odsyła do oficjalnej strony
   Kontakt szkoły. W modalu wybór rodzaju kontaktu pokazuje jawnie nazwany link,
   bez uruchamiania połączenia lub poczty. Testuj klawiaturę, wyszukiwanie,
   pokazywanie tych odsyłaczy, kopiowanie ADE i warianty bez JS/ze skryptami.
   Przed podmianą docelowej strony Kontakt w WordPressie rozstrzygnij ten odsyłacz
   do własnego starego rekordu; nie pozostawiaj pętli prowadzącej do tej samej
   demonstracji. Docelową obsługę kontaktu ustal i zatwierdź osobno ze szkołą.
7. Przed produkcją zatwierdź treści, aktualność terminów, materiały fotograficzne
   oraz całe połączone wydanie. Ten pakiet nie zawiera automatycznego instalatora,
   bazy danych, danych dostępowych ani mechanizmu publikacji.

`wersja` to rzeczywisty SHA przypisany w rejestrze; `review_version` identyfikuje
końcowy dokument. Pola sha256 pozwalają dodatkowo porównać bajty podglądu,
fragmentu edytora i dołączonych zasobów. Manifest nie twierdzi, że plik edytora
jest identyczny z pełnym HTML: usuwa otoczenie strony i dostosowuje linki do WP.
"""


def _build_bytes(root):
    root = Path(root).resolve()
    items, previous, routes, old_paths, registry_bytes = _load(root)
    files = {"README.md": README.encode("utf-8")}
    manifest = []
    for key, item in items.items():
        relative = "szkola/" + routes[key].lstrip("/") + "index.html"
        html_bytes = (root / relative).read_bytes()
        markup = html_bytes.decode("utf-8-sig")
        document = Document(markup)
        version = item["review_version"]
        if document.meta.get("zsp6-item") != key or document.meta.get("zsp6-review-version") != version:
            raise ValueError(f"{key}: school HTML and current registry disagree")
        if markup.count(version) != 2 or sha256(markup.replace(version, VERSION_TOKEN).encode("utf-8")).hexdigest() != version:
            raise ValueError(f"{key}: invalid final document digest")
        snapshot = root / f'projekt/podglady/{key}/{item["reviewed_commit"]}/index.html'
        if not snapshot.is_file() or snapshot.read_bytes() != html_bytes:
            raise ValueError(f"{key}: committed review snapshot differs from the school page")
        assets = Assets(root, _page_url(routes[key]), key, items, routes)
        for address in document.assets:
            assets.add(address, load=True)
        fragment = _fragment(markup, key, assets.base, assets, items, routes)
        encoded = fragment.encode("utf-8")
        files[key + "/editor.html"] = encoded
        for name, blob in assets.files.items():
            files[key + "/assets/" + name] = blob
        archival = 'data-school-source="true"' in fragment or "data-source-link=" in fragment
        note = "Przed podmianą rozstrzygnij dostęp do pełnego archiwum wskazanego przez link do własnego starego rekordu." if archival else "Zachowaj późniejsze aktualizacje WordPressa i działające adresy dotychczasowych dokumentów."
        if key == "post-23120" and 'href="/galerie/"' in fragment:
            note += " Przed publikacją udostępnij osobno zaakceptowaną Galerię prac uczniów pod adresem /galerie/."
        files[key + "/README.md"] = (f'# {item["title"]}\n\n'
            f'WordPress: {item["type"]} / {item["wp_id"]}\n\n'
            f'Źródło: {_source_url(item)}\n\nPodgląd: {item["review_url"]}\n\n'
            f'Wersja: {item["reviewed_commit"]}\n\nZadanie: {item["issue_url"]}\n\n'
            f'Status: {item["workflow_status"]}. Decyzja dotyczy dokładnej wersji.\n\n'
            f'{note}\n\nKolejność zasobów: ' + ", ".join(assets.order) + '.\n'
            'Szczegóły integracji i demonstracji Kontakt: README.md w katalogu głównym.\n').encode("utf-8")
        manifest.append({
            "klucz": key, "id": item["wp_id"], "typ": item["type"], "tytul": item["title"],
            "slug_wp": item["slug"], "proponowana_sciezka": routes[key], "zrodlo": item["source_url"],
            "zmieniono_w_wp": item["modified"], "wersja": item["reviewed_commit"],
            "review_version": version, "podglad": item["review_url"], "zadanie": item["issue_url"],
            "status": item["workflow_status"], "approved_commit": item.get("approved_commit"),
            "approval_reference": item.get("approval_reference"), "zasoby": assets.order,
            "sha256_html": sha256(html_bytes).hexdigest(), "sha256_editor": sha256(encoded).hexdigest(),
            "sha256_zasobow": {name: sha256(blob).hexdigest() for name, blob in assets.files.items()},
            "zrodla_zasobow": assets.origins, "archiwum_do_rozstrzygniecia": archival,
        })
    files["manifest.json"] = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    files["provenance.json"] = (json.dumps({"inventory_sha256": sha256(registry_bytes).hexdigest(),
        "items": len(manifest), "source": "final-school-html", "schema_version": 1}, indent=2) + "\n").encode()
    missing = {name for name in old_paths if not name.endswith("/")} - set(files)
    if missing:
        raise ValueError("Baseline paths not preserved: " + ", ".join(sorted(missing)))
    buffer = io.BytesIO()
    with ZipFile(buffer, "w", ZIP_DEFLATED) as archive:
        for name, blob in sorted(files.items()):
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, blob)
    payload = buffer.getvalue()
    with ZipFile(io.BytesIO(payload)) as archive:
        if archive.testzip() is not None or len([name for name in archive.namelist() if name.endswith("/editor.html")]) != 43:
            raise ValueError("Incomplete or corrupt package")
    return payload, {"items": 43, "files": len(files), "bytes": len(payload), "sha256": sha256(payload).hexdigest()}


def build_package(root, output=None):
    """Validate and atomically write a separate package; return its absolute Path."""
    root = Path(root).resolve()
    target = Path(output).resolve() if output is not None else root / "projekt/materialy/zsp6-materialy-wordpress-current.zip"
    if target == (root / BASELINE).resolve():
        raise ValueError("Do not overwrite the baseline ZIP; build a candidate and replace it separately after review")
    payload, _ = _build_bytes(root)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=target.parent, prefix=target.name + ".", suffix=".tmp", delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(payload)
        temporary.replace(target)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1] / "site")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--check", action="store_true", help="Validate the complete candidate in memory without writing a ZIP")
    args = parser.parse_args()
    if args.check:
        _, report = _build_bytes(args.root)
        print(json.dumps(report, ensure_ascii=False))
    else:
        print(build_package(args.root, args.output))
