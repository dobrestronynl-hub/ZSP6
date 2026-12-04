"""Verify the assembled routes, internal links, and review identity without contacting WordPress."""
import argparse
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.headings = Counter()
        self.meta = {}
        self.links = []
        self.assets = []
        self.in_global_header = False
        self.header_finished = False
        self.header_links = []
        self.in_footer = False
        self.footer_links = []
        self.non_text_element = None
        self.reader_text = []
    def handle_starttag(self, name, raw):
        a = dict(raw)
        if name in {"script", "style"}:
            self.non_text_element = name
        self.reader_text.extend(a[k] for k in ("alt", "aria-label", "title", "placeholder") if a.get(k))
        if name == "meta" and (a.get("name") == "description" or a.get("property") == "og:description"):
            self.reader_text.append(a.get("content", ""))
        if "id" in a:
            if a["id"] in self.ids:
                raise ValueError(f"Duplicate ID: {a['id']}")
            self.ids.add(a["id"])
        self.headings[name] += 1
        if name == "meta":
            self.meta[a.get("name")] = a.get("content")
        if name == "header" and not self.header_finished:
            self.in_global_header = True
        if name == "footer" and "school-footer" in a.get("class", "").split():
            self.in_footer = True
        if name == "a" and "href" in a:
            self.links.append(a)
            if self.in_global_header:
                self.header_links.append(a["href"])
            if self.in_footer:
                self.footer_links.append(a["href"])
        if name in ("script","img") and "src" in a:
            self.assets.append(a["src"])
        if name == "link" and a.get("rel")=="stylesheet":
            self.assets.append(a["href"])
    def handle_data(self, data):
        if not self.non_text_element:
            self.reader_text.append(data)

    def handle_endtag(self, name):
        if name == self.non_text_element:
            self.non_text_element = None
        if name == "footer":
            self.in_footer = False
        if name == "header" and self.in_global_header:
            self.in_global_header = False
            self.header_finished = True

def check(root, site):
    root,site=root.resolve(),site.resolve()
    rows=json.loads((root/"content/inventory.json").read_text(encoding="utf-8-sig"))["items"]
    items={r["key"]:r for r in rows}
    gallery_key = "galeria-prac"
    gallery_record = root/"content/galeria-prac.json"
    if gallery_record.is_file():
        items[gallery_key] = json.loads(gallery_record.read_text(encoding="utf-8"))
    support_key = "pedagog-i-psycholog-szkolny"
    support_file = root/"content"/(support_key+".json")
    if support_file.is_file():
        items[support_key] = json.loads(support_file.read_text(encoding="utf-8"))
    pages={}
    by_key={}
    for path in site.rglob("index.html"):
        markup=path.read_bytes()
        doc=Document()
        doc.feed(markup.decode("utf-8"))
        key=doc.meta["zsp6-item"]
        assert not any(re.search(r"[–—]|\s-\s", s) for s in doc.reader_text), f"Check editorial punctuation: {key}"
        assert markup.count(b'class="school-funding"') == 1, key
        funding = re.search(rb'<section class="school-funding".*?</section>', markup, re.S)[0]
        assert funding.count(b'<img ') == funding.count(b'<a ') == 4, key
        assert key not in by_key and key in items,key
        item=items[key]
        version=item["review_version"]
        assert doc.meta["zsp6-review-version"]==version,key
        assert sha256(markup.replace(version.encode(),b"__ZSP6_REVIEW_VERSION__")).hexdigest()==version,key
        alias=f"/ZSP6/projekt/wersje/{key}/{version}/index.html"
        snapshot=root/urlsplit(item["review_url"]).path.removeprefix("/ZSP6/")
        assert snapshot.read_bytes()==markup==(root/alias.removeprefix("/ZSP6/")).read_bytes(),key
        urls={a["href"] for a in doc.links}
        bulletin = "https://zsp6tomaszow.bip.wikom.pl/"
        has_bulletin = key in {gallery_key, support_key} or item.get("official_navigation") is True
        assert doc.header_links.count(bulletin)==int(has_bulletin) and doc.footer_links.count(bulletin)==int(has_bulletin),key
        assert any("/gov-emblem-" in src for src in doc.assets) == (has_bulletin and key=="page-13211"),key
        assert item["issue_url"] in urls and alias in urls,key
        assert doc.headings["main"]==1 and doc.headings["h1"]==1 and "school-main" in doc.ids,key
        pages[path]=doc
        by_key[key]=path
    assert set(by_key)==set(items) and by_key["page-13211"]==site/"index.html"
    for path,doc in pages.items():
        reachable=set()
        for a in doc.links:
            url=urlsplit(a["href"])
            if url.scheme or url.netloc:
                if url.hostname in ("zsp6tom.pl","www.zsp6tom.pl") and url.path.rstrip("/") in ("","/index.php"):
                    assert "data-school-source" in a,(path,a)
                assert "/projekt/przejdz/" not in a["href"],(path,a)
                if a["href"] in doc.header_links:
                    assert a["href"] == "https://zsp6tomaszow.bip.wikom.pl/",(path,a)
                continue
            if url.path.startswith("/ZSP6/projekt/wersje/"):
                assert (root/url.path.removeprefix("/ZSP6/")).is_file(),(path,a)
                continue
            target=(root/unquote(url.path.removeprefix("/ZSP6/"))).resolve() if url.path.startswith("/ZSP6/") else ((path.parent/unquote(url.path)).resolve() if url.path else path)
            if target.parent == site/"assets" and target.suffix == ".ics":
                assert "download" in a and target.is_file(), (path, a)
                data = target.read_bytes()
                assert target.stem.rsplit("-", 1)[1] == sha256(data).hexdigest()[:16], (path, a)
                assert data.startswith(b"BEGIN:VCALENDAR\r\n") and data.endswith(b"END:VCALENDAR\r\n"), (path, a)
                continue
            if target.is_dir():
                target=target/"index.html"
            assert target in pages,(path,a["href"],target)
            if url.fragment:
                assert unquote(url.fragment) in pages[target].ids,(path,a["href"],url.fragment)
            reachable.add(target)
        gallery_path = by_key.get(gallery_key)
        school_records = set(pages) - {gallery_path}
        assert school_records <= reachable, f"Pages missing from the navigation or footer on {path}"
        if gallery_path and path == by_key["post-23120"]:
            assert gallery_path in reachable and gallery_path == site/"galerie/index.html"
            assert any("data-student-gallery-link" in a and a["href"] == "/ZSP6/szkola/galerie/" for a in doc.links)
        for asset in doc.assets:
            file=(root/asset.removeprefix("/ZSP6/")).resolve()
            assert file.is_relative_to(site) and file.is_file(),(path,asset)
            stem,checksum=file.stem.rsplit('-',1)
            assert checksum==sha256(file.read_bytes()).hexdigest()[:16],(path,asset)
    print(f"Verified {len(pages)} routes, assets, fragment targets, full navigation and separate review versions")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[2])
    args=p.parse_args()
    check(args.root,args.root/"szkola")

