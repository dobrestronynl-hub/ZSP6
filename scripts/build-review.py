"""Build a downloadable review artifact; never publish or connect to WordPress.

Current shared-site pages open their immutable public individual preview from
the artifact's index. Included source files are not an offline application.
"""

from html.parser import HTMLParser
from pathlib import Path
import html
import json
import re
import shutil


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist" / "review"
EXTENSIONS = {".html", ".css", ".js", ".mjs", ".svg", ".png", ".jpg", ".jpeg", ".webp", ".avif", ".ico", ".woff", ".woff2", ".ics"}
PUBLIC_VERSIONS = "https://dobrestronynl-hub.github.io/ZSP6/projekt/wersje/"


class ReviewMetadata(HTMLParser):
    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.values = {}
        self.feed(markup)
        self.close()

    def handle_starttag(self, tag, attributes):
        if tag != "meta":
            return
        attrs = dict(attributes)
        name = attrs.get("name")
        if name not in {"zsp6-item", "zsp6-review-version"}:
            return
        if name in self.values:
            raise ValueError("Duplicate review metadata in a source document")
        self.values[name] = attrs.get("content", "")


def review_destination(item, source, relative):
    """Use this document's identity, never a possibly older inventory review URL."""
    metadata = ReviewMetadata(source.read_text(encoding="utf-8-sig")).values
    if "zsp6-review-version" not in metadata:
        return relative.as_posix()
    key, version = metadata.get("zsp6-item"), metadata["zsp6-review-version"]
    if key != item["key"] or (key != "galeria-prac" and not re.fullmatch(r"(?:page|post)-[1-9]\d*", key or "")):
        raise ValueError("Source document and inventory identities differ")
    if not re.fullmatch(r"[a-f0-9]{64}", version):
        raise ValueError(f"{key}: invalid immutable review version")
    return f"{PUBLIC_VERSIONS}{key}/{version}/index.html"


def build():
    # This fixed directory is disposable output, not the checkout or source tree.
    if not OUT.resolve().is_relative_to(ROOT.resolve()) or OUT.resolve().parent != (ROOT / "dist").resolve():
        raise ValueError("Invalid output directory")
    if OUT.is_symlink():
        raise ValueError("Symlink output is not allowed")
    inventory = json.loads((ROOT / "content" / "inventory.json").read_text(encoding="utf-8-sig"))
    links = []
    for item in inventory["items"]:
        if not re.fullmatch(r"(?:page|post)-[1-9]\d*", item["key"]):
            raise ValueError("Invalid source item key")
        relative = Path("redesign") / "items" / item["key"] / "index.html"
        source = ROOT / relative
        if source.is_file() and not source.is_symlink():
            if not source.resolve().is_relative_to(ROOT.resolve()):
                raise ValueError("Source document is outside the checkout")
            destination = review_destination(item, source, relative)
            links.append(f'<li><a href="{html.escape(destination, quote=True)}">{html.escape(item["title"])}</a></li>')
    gallery = Path("redesign/items/galeria-prac/index.html")
    if (ROOT / gallery).is_file() and not (ROOT / gallery).is_symlink():
        destination = review_destination({"key": "galeria-prac"}, ROOT / gallery, gallery)
        links.append(f'<li><a href="{html.escape(destination, quote=True)}">Galeria prac uczniów</a></li>')
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    copied = 0
    for folder in ("projekt", "redesign", "zapowiedz", "szkola/assets"):
        source = ROOT / folder
        if not source.exists() or source.is_symlink():
            continue
        if not source.resolve().is_relative_to(ROOT.resolve()):
            raise ValueError("Source assets are outside the checkout")
        for path in source.rglob("*"):
            if path.relative_to(ROOT).parts[:2] in {("projekt", "wersje"), ("projekt", "podglady")}:
                continue
            if path.is_file() and not path.is_symlink() and path.suffix.lower() in EXTENSIONS:
                if any(part.startswith(".") for part in path.relative_to(source).parts):
                    continue
                if not path.resolve().is_relative_to(source.resolve()):
                    raise ValueError("Asset escaped its source directory")
                target = OUT / path.relative_to(ROOT)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
                copied += 1
    logo = ROOT / "assets" / "logo.webp"
    if logo.is_file() and not logo.is_symlink():
        (OUT / "assets").mkdir(exist_ok=True)
        shutil.copyfile(logo, OUT / "assets" / "logo.webp")
    (OUT / "index.html").write_text(
        '<!doctype html><html lang="pl"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta name="robots" content="noindex,nofollow"><title>Podgląd roboczy ZSP6</title>'
        '<body><h1>Podgląd roboczy ZSP6</h1><p>Artefakt do przeglądu, bez publikacji na WordPressie.</p>'
        '<p>Spis projektów połączonej witryny otwiera niezmienne, indywidualne podglądy publiczne. '
        'Do ich wyświetlenia potrzebne jest połączenie z internetem. Pliki źródłowe HTML, CSS i JavaScript '
        'pozostają w archiwum; nie stanowią wersji działającej offline. Starsze projekty otwierają swój lokalny plik.</p>'
        '<p><a href="https://dobrestronynl-hub.github.io/ZSP6/projekt/">Panel 43 treści</a></p>'
        '<p><a href="zapowiedz/index.html">Źródłowy podgląd obecnej zapowiedzi</a></p>'
        '<h2>Projekty dostępne w tej wersji</h2>'
        + ('<ul>' + ''.join(links) + '</ul>' if links else '<p>Projekty poszczególnych treści są jeszcze do przygotowania.</p>')
        + '</body></html>', encoding="utf-8")
    print(f"Review artifact: {OUT}; {copied} static files; no deployment")


if __name__ == "__main__":
    build()
