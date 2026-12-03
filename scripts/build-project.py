"""Build the public review catalog from metadata; never publish to WordPress."""

from __future__ import annotations

import html
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / "content" / "inventory.json"
STATUSES = {
    "todo": "Do przygotowania",
    "in_progress": "W przygotowaniu",
    "in_review": "Do akceptacji",
    "changes_requested": "Do poprawy",
    "approved": "Zatwierdzone",
    "integrated": "Włączone do całości",
    "published": "Opublikowane",
}
KINDS = {"page": "Podstrona", "post": "Wpis"}
REPO = "https://github.com/dobrestronynl-hub/ZSP6"


def safe_url(value: object, purpose: str) -> str:
    """Only public, known destinations are allowed in generated navigation."""
    if not isinstance(value, str) or not value or any(c.isspace() for c in value):
        raise ValueError(f"Nieprawidłowy adres {purpose}: {value!r}")
    url = urlsplit(value)
    if url.scheme != "https" or url.username or url.password or url.port not in (None, 443):
        raise ValueError(f"Adres {purpose} musi używać HTTPS bez danych dostępowych")
    permitted = {
        "source": url.hostname == "zsp6tom.pl",
        "review": url.hostname == "dobrestronynl-hub.github.io" and url.path.startswith("/ZSP6/"),
        "issue": url.hostname == "github.com" and bool(re.fullmatch(r"/dobrestronynl-hub/ZSP6/issues/[1-9][0-9]*", url.path)),
    }
    if not permitted.get(purpose, False):
        raise ValueError(f"Niedozwolony adres {purpose}: {value}")
    return value


def validate(data: dict) -> None:
    if data.get("schema_version") != 1:
        raise ValueError("Nieobsługiwana wersja rejestru")
    date.fromisoformat(data["observed_date"])
    if data.get("expected_counts") != {"pages": 30, "posts": 13}:
        raise ValueError("Zakres tego wydania to 30 podstron i 13 wpisów")
    items = data.get("items")
    if not isinstance(items, list) or len(items) != 43:
        raise ValueError("Rejestr musi zawierać 43 osobne pozycje")
    keys, identities = set(), set()
    for item in items:
        kind, wp_id = item.get("type"), item.get("wp_id")
        if kind not in KINDS or type(wp_id) is not int or wp_id <= 0:
            raise ValueError("Nieprawidłowy typ treści lub ID WordPressa")
        key = item.get("key")
        if key != f"{kind}-{wp_id}" or key in keys or (kind, wp_id) in identities:
            raise ValueError(f"Nieprawidłowa lub powtórzona tożsamość: {key}")
        keys.add(key)
        identities.add((kind, wp_id))
        if not isinstance(item.get("title"), str) or not item["title"].strip():
            raise ValueError(f"Brak tytułu: {key}")
        if not isinstance(item.get("slug"), str) or not item["slug"].strip():
            raise ValueError(f"Brak slugu: {key}")
        if not isinstance(item.get("modified"), str) or not item["modified"].strip():
            raise ValueError(f"Brak daty źródłowej: {key}")
        safe_url(item.get("source_url"), "source")
        status = item.get("workflow_status")
        if status not in STATUSES:
            raise ValueError(f"Nieznany status: {key}")
        review = item.get("review_url")
        if review:
            safe_url(review, "review")
        if item.get("issue_url"):
            safe_url(item["issue_url"], "issue")
            number = item.get("issue_number")
            if number is not None and str(number) != urlsplit(item["issue_url"]).path.rsplit("/", 1)[-1]:
                raise ValueError(f"Numer zadania nie odpowiada URL: {key}")
        if status == "in_review" and not review:
            raise ValueError(f"Do akceptacji potrzebny jest podgląd: {key}")
        if status in {"in_review", "approved", "integrated", "published"}:
            reviewed = item.get("reviewed_commit") or ""
            if "review_version" in item:
                if not re.fullmatch(r"[0-9a-f]{64}", item["review_version"] or ""):
                    raise ValueError(f"Nieprawidłowa wersja widoku: {key}")
                if not re.fullmatch(r"[0-9a-f]{40}", item.get("design_source_commit") or ""):
                    raise ValueError(f"Nieprawidłowy commit źródłowy projektu: {key}")
            if not re.fullmatch(r"[0-9a-f]{40}", reviewed):
                raise ValueError(f"Brak pełnego SHA wersji podglądu: {key}")
            expected_path = f"/ZSP6/projekt/podglady/{key}/{reviewed}/index.html"
            if not review or urlsplit(review).path != expected_path:
                raise ValueError(f"Podgląd nie odpowiada pozycji i wersji: {key}")
        if status in {"approved", "integrated", "published"}:
            if not review:
                raise ValueError(f"Zatwierdzona pozycja musi wskazywać podgląd: {key}")
            if not re.fullmatch(r"[0-9a-f]{40}", item.get("approved_commit") or ""):
                raise ValueError(f"Brak pełnego SHA zatwierdzonej wersji: {key}")
            if item["approved_commit"] != item["reviewed_commit"]:
                raise ValueError(f"Akceptacja dotyczy innej wersji niż podgląd: {key}")
            evidence = item.get("approval_reference")
            if not isinstance(evidence, str) or not evidence.strip():
                raise ValueError(f"Brak zapisu akceptacji użytkownika: {key}")
    if Counter(item["type"] for item in items) != {"page": 30, "post": 13}:
        raise ValueError("Liczba podstron lub wpisów nie odpowiada zakresowi")


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def card(item: dict) -> str:
    key, status = item["key"], item["workflow_status"]
    issue = (f'<a href="{esc(safe_url(item["issue_url"], "issue"))}">Zadanie #{esc(item["issue_number"] if item.get("issue_number") else "GitHub")}</a>'
             if item.get("issue_url") else '<span class="muted">Zadanie zostanie połączone</span>')
    preview = (f'<a class="preview" href="{esc(safe_url(item["review_url"], "review"))}">Otwórz projekt</a>'
               if item.get("review_url") else '<span class="not-ready">Projekt jeszcze nieprzygotowany</span>')
    sha = (f'<p class="approval">Zaakceptowana wersja: <code>{esc(item["approved_commit"][:12])}</code></p>'
           if status in {"approved", "integrated", "published"} else '')
    revision = (f'<p class="approval">Wersja widoku <code>{esc(item["review_version"][:12])}</code></p>'
                if item.get("review_version") else '')
    return f'''<article class="item" id="{esc(key)}" data-kind="{esc(item['type'])}" data-status="{esc(status)}">
  <div class="item-meta"><span>{esc(KINDS[item['type']])} · WP {item['wp_id']}</span><span class="status status-{esc(status)}">{esc(STATUSES[status])}</span></div>
  <h3>{esc(item['title'])}</h3>
  <div class="item-links"><a href="{esc(safe_url(item['source_url'], 'source'))}">Obecna treść w WordPressie</a>{issue}</div>
  <div class="item-preview">{preview}</div>{revision}{sha}
</article>'''


def render(data: dict) -> str:
    validate(data)
    items = sorted(data["items"], key=lambda item: (item["type"] != "page", item["title"].casefold(), item["wp_id"]))
    approved = sum(item["workflow_status"] in {"approved", "integrated", "published"} for item in items)
    reviewing = sum(item["workflow_status"] == "in_review" for item in items)
    status_options = ''.join(f'<option value="{esc(key)}">{esc(label)}</option>' for key, label in STATUSES.items())
    cards = '\n'.join(card(item) for item in items)
    return f'''<!doctype html>
<html lang="pl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex,nofollow">
  <meta name="description" content="Katalog 30 podstron i 13 wpisów ZSP nr 6: projekty, zadania i osobne akceptacje przed wdrożeniem.">
  <title>ZSP6 — projekty do akceptacji</title>
  <link rel="stylesheet" href="assets/project.css">
  <script src="assets/project.js" defer></script>
</head>
<body>
  <a class="skip-link" href="#lista">Przejdź do listy treści</a>
  <header class="header wrap">
    <a class="brand" href="../"><img src="../assets/logo.webp" width="240" height="58" alt="Zespół Szkół Ponadpodstawowych nr 6"></a>
    <nav aria-label="Projekt"><a href="{REPO}">Repozytorium</a><a href="{REPO}/blob/main/docs/WORKFLOW.md">Jak zatwierdzamy</a><a href="https://zsp6tom.pl/">Strona szkoły</a></nav>
  </header>
  <main>
    <section class="intro wrap" aria-labelledby="page-title">
      <p class="eyebrow">ZSP6 · pracownia nowej strony</p>
      <h1 id="page-title">Każda treść osobno<br><em>Jedna spójna strona</em></h1>
      <div class="intro-bottom"><p>Każdą z 30 podstron i 13 wpisów można otworzyć osobno, porównać z obecną treścią i zgłosić uwagi w jej zadaniu. Zatwierdzone elementy połączymy w finalną wersję WordPressa.</p><p class="inventory-date">Rejestr treści<br><strong>{esc(data['observed_date'])}</strong></p></div>
    </section>
    <section class="progress-band" aria-label="Postęp projektu"><div class="wrap progress-grid">
      <div><strong>43</strong><span>osobne zadania</span></div><div><strong>30 + 13</strong><span>podstron i wpisów</span></div><div><strong>{reviewing}</strong><span>czeka na akceptację</span></div><div><strong>{approved} / 43</strong><span>zatwierdzonych treści</span></div>
    </div></section>
    <section class="catalog wrap" id="lista" aria-labelledby="catalog-title">
      <div class="section-heading"><h2 id="catalog-title">Lista treści</h2><p>Najpierw projekt, potem Twoja akceptacja</p></div>
      <p class="scope-note">Otwierając projekt, oceniasz dokładnie ten sam widok, który widzi uczeń. Każda strona ma osobne zadanie na uwagi i akceptację. <a href="../szkola/">Otwórz całą witrynę od strony głównej</a>.</p>
      <form class="filters" role="search" hidden>
        <div class="search-field"><label for="content-search">Znajdź tytuł lub ID WordPressa</label><input id="content-search" type="search" placeholder="Np. kontakt, fotografia, 318" autocomplete="off"></div>
        <div><label for="content-kind">Rodzaj treści</label><select id="content-kind"><option value="all">Wszystkie treści</option value="page">Podstrony</option><option value="post">Wpisy</option></select></div>
        <div><label for="content-status">Etap pracy</label><select id="content-status"><option value="all">Wszystkie etapy</option>{status_options}</select></div>
      </form>
      <p class="result-count" id="result-count" role="status" aria-live="polite">Widoczne: 43 z 43</p>
      <div class="items">{cards}</div>
      <p class="empty-state" hidden>Brak treści spełniających te warunki. Zmień wyszukiwanie lub filtry.</p>
    </section>
    <section class="process"><div class="wrap process-inner"><div><p class="eyebrow">Od pomysłu do publikacji</p><h2>Akceptacja dotyczy<br>konkretnej wersji</h2></div><ol><li><strong>Projekt i podgląd</strong><span>Jedna treść, osobne zadanie i propozycja zmian.</span></li><li><strong>Uwagi i akceptacja</strong><span>Zapisujemy decyzję oraz wersję projektu. Kolejne zmiany wymagają ponownego sprawdzenia.</span></li><li><strong>Połączenie i test całości</strong><span>Sprawdzamy wspólne menu, wygląd i działanie w WordPressie.</span></li><li><strong>Finalna zgoda i wdrożenie</strong><span>Publikujemy pełną stronę po zatwierdzeniu całego wydania.</span></li></ol></div></section>
  </main>
  <footer class="wrap footer"><span>Atmosfera Rozwój Pasja</span><p>Publiczny katalog roboczy. GitHub Pages pokazuje podglądy; nie publikuje zmian na WordPressie.</p></footer>
</body>
</html>
'''


def render_register(data: dict) -> str:
    validate(data)
    rows = []
    for item in sorted(data["items"], key=lambda row: (row["type"] != "page", row["wp_id"])):
        title = item["title"].replace("|", "\\|").replace("\n", " ")
        issue = f'[#{item["issue_number"]}]({item["issue_url"]})' if item.get("issue_url") and item.get("issue_number") else '—'
        preview = f'[Podgląd]({item["review_url"]})' if item.get("review_url") else 'Jeszcze nieprzygotowany'
        rows.append(f'| `{item["key"]}` | {title} | [{KINDS[item["type"]]}]({item["source_url"]}) | {STATUSES[item["workflow_status"]]} | {issue} | {preview} |')
    return '# Rejestr 43 treści\n\n' + (
        'Źródło danych: `inventory.json`. Ten dokument i katalog `projekt/index.html` są generowane poleceniem '
        '`python scripts/build-project.py`. Zmieniaj rejestr, a następnie ponów generowanie.\n\n'
        '30 podstron i 13 wpisów, każdy z osobnym zadaniem i akceptacją. Brak podglądu oznacza brak gotowego projektu. '
        'Sama publikacja tego rejestru nie oznacza zatwierdzenia treści ani wdrożenia na WordPressie.\n\n'
        '| Klucz / WP ID | Tytuł | Obecna treść | Etap | Zadanie | Projekt |\n'
        '| --- | --- | --- | --- | --- | --- |\n'
    ) + '\n'.join(rows) + '\n'


def build() -> None:
    data = json.loads(INVENTORY.read_text(encoding="utf-8-sig"))
    page, register = render(data), render_register(data)
    (ROOT / "projekt").mkdir(exist_ok=True)
    (ROOT / "projekt" / "index.html").write_text(page, encoding="utf-8", newline="\n")
    (ROOT / "content" / "README.md").write_text(register, encoding="utf-8", newline="\n")
    print("Prepared project catalog and content register: 30 pages + 13 posts; no deployment.")


if __name__ == "__main__":
    build()
