"""Offline review-manifest checks, including invalid approval transitions."""

import copy
import importlib.util
import json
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


def main():
    data = json.loads(builder.INVENTORY.read_text(encoding="utf-8-sig"))
    builder.validate(data)
    required = ["projekt/assets/project.css", "projekt/assets/project.js"]
    for name in required:
        assert (ROOT / name).is_file(), f"Brak zasobu: {name}"
    assert (ROOT / "assets/logo.webp").is_file() or (ROOT / "zapowiedz/assets/logo.webp").is_file(), "Brak logo źródłowego"
    rendered = builder.render(data)
    assert (ROOT / "projekt/index.html").read_text(encoding="utf-8") == rendered, "Uruchom scripts/build-project.py: katalog nie odpowiada rejestrowi"
    assert (ROOT / "content/README.md").read_text(encoding="utf-8") == builder.render_register(data), "Wygeneruj aktualny rejestr Markdown"
    assert 'content="noindex,nofollow"' in rendered
    assert rendered.count('<article class="item"') == 43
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
    print("Project checks passed: 43 identities, counts, generated files, approval gates, URL validation and HTML escaping.")


if __name__ == "__main__":
    main()
