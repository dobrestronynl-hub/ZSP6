"""Offline review-manifest checks, including invalid approval transitions."""

import copy
from hashlib import sha256
from html.parser import HTMLParser
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("project_builder", ROOT / "scripts" / "build-project.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


def must_reject(data, reason):
    try:
        builder.validate(data)
    except (ValueError, KeyError, TypeError):
        return
    raise AssertionError(reason)


def must_reject_gallery(data, reason):
    try:
        builder.validate_gallery(data)
    except (ValueError, KeyError, TypeError):
        return
    raise AssertionError(reason)


class EditorialText(HTMLParser):
    """Check readable labels, leaving source URLs, code and metadata untouched."""
    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.opaque = []
        self.problems = []
        self.feed(markup)
        self.close()

    def inspect(self, value):
        if re.search(r"[-‐‑‒–—―]", value):
            self.problems.append(" ".join(value.split()))

    def handle_starttag(self, tag, raw):
        if tag in {"script", "style", "code", "pre"}:
            self.opaque.append(tag)
        if not self.opaque:
            attrs = dict(raw)
            for name in ("title", "alt", "aria-label", "placeholder"):
                if name in attrs:
                    self.inspect(attrs[name])

    def handle_endtag(self, tag):
        if self.opaque and self.opaque[-1] == tag:
            self.opaque.pop()

    def handle_data(self, value):
        if not self.opaque:
            self.inspect(value)


def check_editorial(data, gallery, rendered, support=None):
    assert not EditorialText(rendered).problems, "Przeredaguj widoczne etykiety panelu zamiast usuwać znaki z danych"
    jump = builder.render_jump(data, gallery, support)
    assert (ROOT / "projekt/przejdz/index.html").read_text(encoding="utf-8") == jump, "Wygeneruj aktualną listę przejścia do projektów"
    assert not EditorialText(jump).problems, "Lista przejścia zawiera widoczny myślnik lub łącznik"
    assert 'src="../assets/project.js"' in jump and "otworz.js" not in jump
    expected_links = [item["review_url"] for item in data["items"] if item.get("review_url")]
    if gallery is not None:
        expected_links.append(gallery["review_url"])
    if support is not None:
        expected_links.append(support["review_url"])
    for link in expected_links:
        assert builder.esc(link) in jump, "Zmieniono adres podglądu w liście przejścia"
    assert jump.count('data-project-key="') == len(expected_links)
    assert builder.display_date("2026-12-03") == "3 grudnia 2026"
    for original, display in builder.DISPLAY_TITLES.items():
        assert builder.display_title(original) == display
        assert not re.search(r"[-‐‑‒–—―]", display)
    assert builder.display_title("Nazwa urzędowa") == "Nazwa urzędowa"
    assert EditorialText('<p>Szkoła — aktualności</p>').problems
    assert not EditorialText('<a href="/page-3042/">Strona ucznia</a><code>page-3042</code>').problems
    script = (ROOT / "projekt/assets/project.js").read_text(encoding="utf-8")
    assert "node.dataset.searchTitle" in script, "Wyszukiwanie musi zachować surowe skróty tytułów"
    assert 'router.querySelectorAll("a[data-project-key]")' in script, "Przejście musi wybierać z wygenerowanych adresów"


class GalleryDocument(HTMLParser):
    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.meta = {}
        self.links = []
        self.feed(markup)
        self.close()

    def handle_starttag(self, tag, raw):
        attrs = dict(raw)
        if tag == "meta" and attrs.get("name") in {"zsp6-item", "zsp6-review-version"}:
            name = attrs["name"]
            assert name not in self.meta, "Powtórzone metadane podglądu galerii"
            self.meta[name] = attrs.get("content")
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])


def check_gallery_files(gallery):
    """Check published snapshots in an assembled site, not in source-only PRs.

    Individual design branches do not contain the assembled school home or
    published snapshots. A complete main checkout does, and must prove that
    all three gallery addresses identify exactly the same reviewed document.
    """
    if not (ROOT / "szkola/index.html").is_file():
        return
    version = gallery["review_version"]
    alias = f"/ZSP6/projekt/wersje/{builder.GALLERY_KEY}/{version}/index.html"
    snapshot = ROOT / builder.urlsplit(gallery["review_url"]).path.removeprefix("/ZSP6/")
    friendly = ROOT / "szkola/galerie/index.html"
    frozen = ROOT / alias.removeprefix("/ZSP6/")
    for path in (snapshot, friendly, frozen):
        assert path.is_file(), f"Brak ocenianego widoku galerii: {path.relative_to(ROOT)}"
    data = snapshot.read_bytes()
    assert data == friendly.read_bytes() == frozen.read_bytes(), "Adresy galerii wskazują różne wersje"
    doc = GalleryDocument(data.decode("utf-8"))
    assert doc.meta == {"zsp6-item": builder.GALLERY_KEY, "zsp6-review-version": version}, "Metadane galerii nie odpowiadają rejestrowi"
    assert sha256(data.replace(version.encode(), b"__ZSP6_REVIEW_VERSION__")).hexdigest() == version, "Nieprawidłowy skrót treści galerii"
    assert gallery["issue_url"] in doc.links, "Galeria nie prowadzi do swojego zadania"
    assert any(builder.urlsplit(link).path == alias for link in doc.links), "Galeria nie prowadzi do ocenianej wersji"


def check_optional_gallery(data, gallery, rendered):
    marker = 'data-extra-project="galeria-prac"'
    assert rendered.count(marker) == int(gallery is not None), "Nieprawidłowa liczba dodatkowych projektów"
    if gallery is not None:
        builder.validate_gallery(gallery)
        extra = builder.additional_card(builder.GALLERY_KEY, gallery)
        assert extra in rendered and '<article class="item"' not in extra
        assert rendered.index(extra) > rendered.index('class="empty-state"'), "Galeria weszła do filtrowanej listy WP"
        assert gallery["review_url"] in extra and gallery["issue_url"] in extra
        assert builder.STATUSES[gallery["workflow_status"]] in extra
        check_gallery_files(gallery)

    # Optional means byte-for-byte compatibility with the original rendering,
    # including the content register and all 43 independently approved statuses.
    base = builder.render(data)
    fixture = {
        "title": "Galeria prac uczniów", "reviewed_commit": "a" * 40,
        "review_version": "b" * 64,
        "review_url": "https://dobrestronynl-hub.github.io/ZSP6/projekt/podglady/galeria-prac/" + "a" * 40 + "/index.html",
        "issue_url": builder.GALLERY_ISSUE, "workflow_status": "in_review",
        "approved_commit": None, "approval_reference": None,
    }
    original = copy.deepcopy(data)
    added = builder.render(data, fixture)
    assert data == original, "Dodatkowy projekt zmienił rejestr WP"
    assert added.replace(builder.GALLERY_CSS, "", 1).replace(builder.gallery_card(fixture), "", 1) == base, "Dodatkowy projekt zmienił bazowy katalog"
    assert added.count('<article class="item"') == 43 and added.count(marker) == 1
    assert "Zaakceptowana wersja" not in builder.gallery_card(fixture)

    class AbsentMetadata:
        def exists(self):
            return False
        def read_text(self, **kwargs):
            raise AssertionError("Odczytano nieistniejący rejestr galerii")
    assert builder.load_gallery(AbsentMetadata()) is None
    assert builder.render(data, None) == base

    invalid_cases = {
        "brak SHA": {"reviewed_commit": None},
        "skrócona wersja": {"review_version": "b" * 12},
        "inny commit podglądu": {"reviewed_commit": "c" * 40},
        "podszycie pod hosta": {"review_url": fixture["review_url"].replace("github.io/", "github.io.evil.test/")},
        "parametry podglądu": {"review_url": fixture["review_url"] + "?version=test"},
        "fragment podglądu": {"review_url": fixture["review_url"] + "#test"},
        "inny projekt": {"review_url": fixture["review_url"].replace("galeria-prac/", "page-260/")},
        "inne zadanie": {"issue_url": builder.REPO + "/issues/1"},
        "obce repozytorium": {"issue_url": "https://github.com/example/ZSP6/issues/89"},
        "nieznany status": {"workflow_status": "accepted"},
        "przeniesiona akceptacja": {"approved_commit": "a" * 40, "approval_reference": "Poprzednia decyzja"},
        "łącznik w tytule": {"title": "Galeria prac-uczniów"},
    }
    for label, updates in invalid_cases.items():
        invalid = dict(fixture, **updates)
        must_reject_gallery(invalid, "Przepuszczono przypadek: " + label)
    invalid = dict(fixture, wp_id=260)
    must_reject_gallery(invalid, "Dopisano galerii fikcyjne ID WP")
    invalid = dict(fixture)
    del invalid["approval_reference"]
    must_reject_gallery(invalid, "Przepuszczono niepełny rejestr galerii")
    escaped = dict(fixture, title='<script>alert("test")</script>')
    assert '<script>alert("test")</script>' not in builder.gallery_card(escaped)
    assert '&lt;script&gt;' in builder.gallery_card(escaped)
    for status in builder.ACCEPTED_STATUSES:
        approved = dict(fixture, workflow_status=status, approved_commit=fixture["reviewed_commit"],
                        approval_reference="Kontrolny zapis decyzji tylko w pamięci walidatora")
        builder.validate_gallery(approved)
        assert builder.STATUSES[status] in builder.gallery_card(approved)
        assert "Zaakceptowana wersja" in builder.gallery_card(approved)
        must_reject_gallery(dict(approved, approval_reference=None), "Brak dowodu akceptacji galerii")
        must_reject_gallery(dict(approved, approved_commit="c" * 40), "Akceptacja galerii dla innego SHA")


def main():
    data = json.loads(builder.INVENTORY.read_text(encoding="utf-8-sig"))
    builder.validate(data)
    required = ["projekt/assets/project.css", "projekt/assets/project.js"]
    for name in required:
        assert (ROOT / name).is_file(), f"Brak zasobu: {name}"
    assert (ROOT / "assets/logo.webp").is_file() or (ROOT / "zapowiedz/assets/logo.webp").is_file(), "Brak logo źródłowego"
    gallery = builder.load_gallery()
    support = builder.load_gallery(ROOT/"content"/(builder.SUPPORT_KEY+".json"), builder.SUPPORT_KEY)
    rendered = builder.render(data, gallery, support)
    if support:
        assert builder.additional_card(builder.SUPPORT_KEY, support) in rendered
    assert (ROOT / "projekt/index.html").read_text(encoding="utf-8") == rendered, "Uruchom scripts/build-project.py: katalog nie odpowiada rejestrowi"
    assert (ROOT / "content/README.md").read_text(encoding="utf-8") == builder.render_register(data), "Wygeneruj aktualny rejestr Markdown"
    assert 'content="noindex,nofollow"' in rendered
    assert rendered.count('<article class="item"') == 43
    check_editorial(data, gallery, rendered, support)
    check_optional_gallery(data, gallery, rendered)
    for status in ("approved", "integrated", "published"):
        invalid = copy.deepcopy(data)
        invalid["items"][0].update(workflow_status=status, approved_commit=None, approval_reference=None)
        must_reject(invalid, f"Przepuszczono brak akceptacji dla {status}")
    invalid = copy.deepcopy(data)
    invalid["items"][0].update(workflow_status="in_review", review_url=None)
    must_reject(invalid, "Przepuszczono review bez podglądu")
    approved = copy.deepcopy(data)
    key = approved["items"][0]["key"]
    sha = "a" * 40
    approved["items"][0].update(workflow_status="approved", reviewed_commit=sha, approved_commit=sha,
        review_url=f"https://dobrestronynl-hub.github.io/ZSP6/projekt/podglady/{key}/{sha}/index.html",
        approval_reference="Kontrolny zapis akceptacji — tylko fixture walidatora")
    builder.validate(approved)
    approved["items"][0]["reviewed_commit"] = "b" * 40
    approved["items"][0]["review_url"] = f"https://dobrestronynl-hub.github.io/ZSP6/projekt/podglady/{key}/{'b' * 40}/index.html"
    must_reject(approved, "Przepuszczono ponowne użycie akceptacji dla zmienionej wersji")
    invalid = copy.deepcopy(data)
    invalid["items"][0]["source_url"] = "javascript:alert(1)"
    must_reject(invalid, "Przepuszczono niebezpieczny URL")
    invalid = copy.deepcopy(data)
    invalid["items"][0]["review_url"] = "https://dobrestronynl-hub.github.io.evil.test/ZSP6/demo/"
    must_reject(invalid, "Przepuszczono podszycie pod hosta")
    escaped = copy.deepcopy(data)
    escaped["items"][0]["title"] = '<script>alert("test")</script>'
    assert '<script>alert("test")</script>' not in builder.render(escaped)
    assert '&lt;script&gt;' in builder.render(escaped)
    duplicated = copy.deepcopy(data)
    duplicated["items"][1] = copy.deepcopy(duplicated["items"][0])
    must_reject(duplicated, "Przepuszczono zdublowane WP ID")
    extra = "; optional gallery metadata, snapshots and approval gates" if gallery else "; compatibility without gallery metadata"
    print(f"Project checks passed: 43 identities, counts, generated files, approval gates, URL validation and HTML escaping{extra}.")


if __name__ == "__main__":
    main()
