"""Build a static review artifact. Does not publish or connect to WordPress."""
from pathlib import Path
import html
import json
import shutil

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist" / "review"
EXTENSIONS = {".html", ".css", ".js", ".mjs", ".svg", ".png", ".jpg", ".jpeg", ".webp", ".avif", ".ico", ".woff", ".woff2"}


def build():
    # This is our fixed, generated directory; never accept an arbitrary deletion path.
    if not OUT.resolve().is_relative_to(ROOT.resolve()) or OUT.resolve().parent != (ROOT / "dist").resolve():
        raise ValueError("Invalid output directory")
    if OUT.is_symlink():
        raise ValueError("Symlink output is not allowed")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    copied = 0
    for folder in ("projekt", "redesign", "zapowiedz"):
        source = ROOT / folder
        if not source.exists():
            continue
        for path in source.rglob("*"):
            if path.is_file() and not path.is_symlink() and path.suffix.lower() in EXTENSIONS:
                if any(part.startswith(".") for part in path.relative_to(source).parts):
                    continue
                target = OUT / path.relative_to(ROOT)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
                copied += 1
    logo = ROOT / "assets" / "logo.webp"
    if logo.exists():
        (OUT / "assets").mkdir(exist_ok=True)
        shutil.copyfile(logo, OUT / "assets" / "logo.webp")
    inventory = json.loads((ROOT / "content" / "inventory.json").read_text(encoding="utf-8"))
    links = []
    for item in inventory["items"]:
        path = Path("redesign") / "items" / item["key"] / "index.html"
        if (OUT / path).exists():
            links.append(f'<li><a href="{path.as_posix()}">{html.escape(item["title"])}</a></li>')
    (OUT / "index.html").write_text(
        '<!doctype html><html lang="pl"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<meta name="robots" content="noindex,nofollow"><title>Podgląd roboczy ZSP6</title>'
        '<body><h1>Podgląd roboczy ZSP6</h1><p>Artefakt do przeglądu, bez publikacji na WordPressie.</p>'
        '<p><a href="projekt/index.html">Panel 43 treści</a></p>'
        '<p><a href="zapowiedz/index.html">Źródłowy podgląd obecnej zapowiedzi</a></p>'
        '<h2>Projekty dostępne w tej wersji</h2>'
        + ('<ul>' + ''.join(links) + '</ul>' if links else '<p>Projekty poszczególnych treści są jeszcze do przygotowania.</p>')
        + '</body></html>', encoding="utf-8")
    print(f"Review artifact: {OUT}; {copied} static files; no deployment")


if __name__ == "__main__":
    build()
