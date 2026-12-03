"""Verify the assembled routes, internal links, and review identity without contacting WordPress."""
import argparse
from collections import Counter
from html.parser import HTMLParser
import json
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
    def handle_starttag(self, name, raw):
        a = dict(raw)
        if "id" in a:
            if a["id"] in self.ids:
                raise ValueError(f"Duplicate ID: {a['id']}")
            self.ids.add(a["id"])
        self.headings[name] += 1
        if name == "meta":
            self.meta[a.get("name")] = a.get("content")
        if name == "header" and not self.header_finished:
            self.in_global_header = True
        if name == "a" and "href" in a:
            self.links.append(a)
            if self.in_global_header:
                self.header_links.append(a["href"])
        if name in ("script","img") and "src" in a:
            self.assets.append(a["src"])
        if name == "link" and a.get("rel")=="stylesheet":
            self.assets.append(a["href"])
    def handle_endtag(self, name):
        if name == "header" and self.in_global_header:
            self.in_global_header = False
            self.header_finished = True

def check(root, site):
    root,site=root.resolve(),site.resolve()
    rows=json.loads((root/"content/inventory.json").read_text(encoding="utf-8-sig"))["items"]
    items={r["key"]:r for r in rows}
    pages={}
    by_key={}
    for path in site.rglob("index.html"):
        doc=Document()
        doc.feed(path.read_text(encoding="utf-8"))
        key=doc.meta["zsp6-item"]
        assert key not in by_key and key in items,key
        item=items[key]
        assert doc.meta["zsp6-reviewed-commit"]==item["reviewed_commit"],key
        urls={a["href"] for a in doc.links}
        assert item["issue_url"] in urls and item["review_url"] in urls,key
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
                assert a["href"] not in doc.header_links,(path,a)
                continue
            target=(path.parent/unquote(url.path)).resolve() if url.path else path
            if target.is_dir():
                target=target/"index.html"
            assert target in pages,(path,a["href"],target)
            if url.fragment:
                assert unquote(url.fragment) in pages[target].ids,(path,a["href"],url.fragment)
            reachable.add(target)
        assert set(pages) <= reachable, f"Pages missing from the navigation or footer on {path}"
        for asset in doc.assets:
            file=(path.parent/asset).resolve()
            assert file.is_relative_to(site) and file.is_file(),(path,asset)
    print(f"Verified {len(pages)} routes, assets, fragment targets, full navigation and separate review versions")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[2])
    args=p.parse_args()
    check(args.root,args.root/"szkola")

