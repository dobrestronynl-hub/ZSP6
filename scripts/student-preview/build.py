"""Build the student-facing GitHub Pages site from the individually reviewed snapshots."""
import argparse
from hashlib import sha256
from html import escape, unescape
import json
from pathlib import Path
import posixpath
import re
from urllib.parse import parse_qs, urlsplit
from zipfile import ZipFile

from chrome_school import header, footer
from safe_content import for_public_preview

HERE = Path(__file__).resolve().parent
SCHOOL_HOSTS = {"zsp6tom.pl", "www.zsp6tom.pl"}
PAGES_HOST = "dobrestronynl-hub.github.io"
HOME = "page-13211"
CONTACT = "page-318"
TAG_LINK = re.compile(r'<a\b[^>]*\shref=(?P<quote>["\'])(?P<href>.*?)(?P=quote)[^>]*>', re.I | re.S)
ASSET = re.compile(r'(?P<attr>href|src)="assets/(?P<name>[\w.-]+)"')
MAIN = re.compile(r'<main\b[^>]*>.*?</main>', re.S | re.I)
DIALOG = re.compile(r'<dialog\b[^>]*>.*?</dialog>', re.S | re.I)

def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, str):
        data = data.encode("utf-8")
    if not path.exists() or path.read_bytes() != data:
        path.write_bytes(data)

def relative(folder, target, directory=True):
    path = posixpath.relpath(target or ".", folder or ".")
    return path + "/" if directory else path

def get_routes(root, items):
    bundle = root/"projekt/materialy/zsp6-materialy-wordpress.zip"
    with ZipFile(bundle) as archive:
        manifest = json.loads(archive.read("manifest.json"))
    routes = {}
    seen = set()
    for entry in manifest:
        key, route = entry["klucz"], entry["proponowana_sciezka"]
        if not re.fullmatch(r"/(?:[a-z0-9-]+/)*", route) or route in seen:
            raise ValueError(f"Invalid or duplicate route: {route}")
        seen.add(route)
        routes[key] = route.strip("/")
    if set(items) != set(routes) or routes[HOME] != "":
        raise ValueError("The route map must cover every reviewed item and identify the home page")
    return routes

def local_destination(address, key, items, url_for):
    url = urlsplit(unescape(address))
    qs = parse_qs(url.query)
    target = None
    if url.hostname == PAGES_HOST:
        if url.path.rstrip("/") == "/ZSP6/projekt/przejdz":
            target = qs.get("id", [None])[0]
        else:
            match = re.fullmatch(r"/ZSP6/projekt/podglady/((?:page|post)-\d+)/[a-f0-9]{40}/(?:index.html)?",url.path)
            if match:
                target = match[1]
    elif url.hostname in SCHOOL_HOSTS and url.path.rstrip("/") in ("", "/index.php"):
        if not qs:
            target = HOME
        elif len(qs) == 1:
            for field, kind in (("page_id","page"),("p","post")):
                if field in qs:
                    target = kind+"-"+qs[field][0]
        if target == key:
            # Editorial references to the full old archive must not become self links.
            return address, True
    if target is None:
        return address, False
    if target not in items:
        raise ValueError(f"{key}: no reviewed target for {address}")
    fragment = url.fragment
    return url_for(target) + ("#" + fragment if fragment else ""), False

def rewrite_links(markup, key, items, url_for):
    def rewrite(match):
        source = match["href"]
        dest, original = local_destination(source, key, items, url_for)
        tag = match[0]
        if original:
            return tag[:-1]+' data-school-source="true" title="Dotychczasowa witryna szkoły">'
        if dest == source:
            return tag
        start = match.start("href") - match.start()
        end = match.end("href") - match.start()
        return tag[:start] + escape(dest,quote=True) + tag[end:]
    return TAG_LINK.sub(rewrite, markup)

def contact_asset(name, data, url_for):
    paths = {i: url_for("page-"+str(i)) for i in (2537, 3042, 2906, 226)}
    paths[318] = "#adres"
    if name not in ("contact-help.js","contact.js"):
        return data
    text = data.decode("utf-8")
    if name == "contact-help.js":
        def destination(m):
            ident = int(m[1])
            href = "#delivery-address" if ident == 318 and 'id: "edoreczenia"' in text[:m.start()] else paths[ident]
            return 'url: '+json.dumps(href)
        text, changes = re.subn(r'url: "https://zsp6tom\.pl/\?page_id=(\d+)"', destination, text)
        if changes != 6:
            raise ValueError("Review updated Contact demo destinations")
        for old,new in (("obecną stronę rekrutacji","stronę rekrutacji"),("obecnego działu","działu"),("obecny dział","dział"),("na obecnej stronie Kontakt","na stronie Kontakt")):
            text = text.replace(old,new)
    else:
        start = text.index("  const safeSchoolLink = link => {")
        end = text.index("\n  };", start) + len("\n  };")
        allowed = sorted(set(paths.values())|{"#delivery-address"})
        text = text[:start] + "  const projectLinks = new Set(" + json.dumps(allowed) + """);
  const safeSchoolLink = link => {
    if (!link || typeof link.label !== "string" || !projectLinks.has(link.url)) return null;
    return new URL(link.url, document.baseURI).href;
  };
  answerLink.addEventListener("click", () => {
    const target = new URL(answerLink.href);
    if (target.pathname !== location.pathname || !target.hash) return;
    const section = document.getElementById(target.hash.slice(1));
    if (!section) return;
    dialog.addEventListener("close", () => {
      if (!section.hasAttribute("tabindex")) section.setAttribute("tabindex", "-1");
      section.focus({preventScroll: true});
      section.scrollIntoView();
    }, {once: true});
    dialog.close();
  });""" + text[end:]
    return text.encode()

def build(root, output):
    items = {i["key"]:i for i in json.loads((root/"content/inventory.json").read_text(encoding="utf-8-sig"))["items"]}
    routes = get_routes(root, items)
    assets = output/"assets"
    save(assets/"logo.webp",(root/"assets/logo.webp").read_bytes())
    for name in ("navigation.css", "navigation.js"):
        save(assets/name,(HERE/name).read_text(encoding="utf-8"))
    for key,item in items.items():
        folder = routes[key]
        def url_for(other):
            return relative(folder,routes[other])
        def asset_url(name):
            return relative(folder,"assets/"+name,False)
        sha = item["reviewed_commit"]
        expected_path = f"/ZSP6/projekt/podglady/{key}/{sha}/index.html"
        if not re.fullmatch(r"[a-f0-9]{40}",sha or "") or urlsplit(item["review_url"]).path != expected_path:
            raise ValueError(f"Missing immutable review for {key}")
        source = root/"projekt"/"podglady"/key/sha
        html = (source/"index.html").read_text(encoding="utf-8-sig")
        head = re.search(r'<head\b[^>]*>(.*?)</head>',html,re.S | re.I)[1]
        def asset(match):
            name = match["name"]
            path = source/"assets"/name
            data = path.read_text(encoding="utf-8").encode("utf-8") if path.suffix in (".css", ".js") else path.read_bytes()
            if key == CONTACT:
                data = contact_asset(name,data,url_for)
            stem, ext = name.rsplit(".",1)
            label = f"{stem}-{sha256(data).hexdigest()[:16]}.{ext}"
            save(assets/label,data)
            return match["attr"]+'="'+escape(asset_url(label),quote=True)+'"'
        head = ASSET.sub(asset,head)
        matches = MAIN.findall(html)
        if len(matches) != 1:
            raise ValueError(f"Expected one main in {key}")
        content = matches[0]
        tag = re.match(r'<main\b[^>]*>',content)[0]
        old_id = re.search(r'\bid="([^"]+)"',tag)[1]
        new_tag = tag.replace(f'id="{old_id}"','id="school-main"')
        if "tabindex=" not in new_tag:
            new_tag = new_tag[:-1]+' tabindex="-1">'
        content = new_tag + content[len(tag):]
        if key == HOME and 'id="na-co-dzien"' not in content:
            content = content.replace('<nav class="wrap home-shortcuts"', '<nav id="na-co-dzien" class="wrap home-shortcuts"')
        content = for_public_preview(key,content,url_for)
        dialogs = "\n".join(DIALOG.findall(html))
        content = rewrite_links(content+"\n"+dialogs,key,items,url_for).replace('href="#'+old_id+'"','href="#school-main"')
        content = ASSET.sub(asset,content)
        chrome_head = header(key,url_for,asset_url)
        chrome_foot = footer(key,url_for,item["review_url"],item["issue_url"])
        page = f'''<!doctype html>
<html lang="pl"><head>{head}
<meta name="zsp6-item" content="{key}">
<meta name="zsp6-reviewed-commit" content="{sha}">
<link rel="stylesheet" href="{asset_url("navigation.css")}">
<script defer src="{asset_url("navigation.js")}"></script>
</head><body>
{chrome_head}
{content}
{chrome_foot}
</body></html>
'''
        save(output/folder/"index.html", page)
    print(f"Built {len(items)} student routes at {output}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE.parents[1], help="Checkout with the review catalog and public exports")
    parser.add_argument("--output", type=Path, help="Defaults to szkola/ under the selected checkout")
    args = parser.parse_args()
    build(args.root,args.output or args.root/"szkola")

