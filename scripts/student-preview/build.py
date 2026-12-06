"""Build the student-facing GitHub Pages site from the individually reviewed snapshots."""
import argparse
from hashlib import sha256
from html import escape, unescape
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, urlsplit
from zipfile import ZipFile

from chrome_school import FUNDING, footer, funding_links, header
from career_paths import CSS as CAREER_CSS, add_career_paths
from school_films import FILM_POSTERS, FILMS_CSS, FILMS_JS, PAGE_FILMS, add_school_films
from school_shortcuts import CSS as SHORTCUTS_CSS, JS as SHORTCUTS_JS, SOCIAL_MARK_DIR, SOCIAL_MARKS, render_shortcuts
from school_help import CSS as HELP_CSS, JS as HELP_JS, add_help
from school_staff import CSS as STAFF_CSS, add_staff
from school_support_hub import CSS as SUPPORT_HUB_CSS, add_support_hub
from support_schedule import KEY as SUPPORT, TITLE as SUPPORT_TITLE, CSS as SCHEDULE_CSS, render as render_schedule
from search_topics import search_items
from polish_copy import clean_html
from survey_agenda import AGENDA_CSS, AGENDA_JS, render_agenda
from survey_home import CSS as SURVEY_HOME_CSS, render_home
from survey_news import NEWS_CSS, render_news
from student_gallery import GALLERY_CSS, render_gallery
from survey_students import STUDENTS_CSS, render_students
from home_tools import BIP_CSS, HOME_CSS, HOME_JS, PREFERENCE_CSS, PREFERENCE_JS, bip_link, emblem, toolbar

HERE = Path(__file__).resolve().parent
SCHOOL_HOSTS = {"zsp6tom.pl", "www.zsp6tom.pl"}
PAGES_HOST = "dobrestronynl-hub.github.io"
HOME = "page-13211"
CONTACT = "page-318"
GALLERY = "galeria-prac"
PUBLIC = "/ZSP6/szkola/"
VERSION_TOKEN = "__ZSP6_REVIEW_VERSION__"
TAG_LINK = re.compile(r'<a\b[^>]*\shref=(?P<quote>["\'])(?P<href>.*?)(?P=quote)[^>]*>', re.I | re.S)
ASSET = re.compile(r'(?P<attr>href|src)="assets/(?P<name>[\w.-]+)"')
MAIN = re.compile(r'<main\b[^>]*>.*?</main>', re.S | re.I)
DIALOG = re.compile(r'<dialog\b[^>]*>.*?</dialog>', re.S | re.I)
RESTRICTED_SOURCE_KEYS = {"page-295", "page-306", "page-498", "post-492", "post-689", "post-2396", "post-23120"}

def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, str):
        data = data.encode("utf-8")
    if not path.exists() or path.read_bytes() != data:
        path.write_bytes(data)

def pinned_asset(assets, name, data):
    stem, ext = name.rsplit(".",1)
    label = f"{stem}-{sha256(data).hexdigest()[:16]}.{ext}"
    destination = assets/label
    if destination.exists() and destination.read_bytes() != data:
        raise ValueError(f"Asset name collision: {label}")
    save(destination,data)
    return label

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

def remove_unredacted_source_links(markup, key):
    """Remove only these reviewed records' links to their unredacted WP copies.

    Keep documents, other destinations and meaningful surrounding content. Empty
    containers belonging solely to a removed source link are omitted, while their
    existing IDs remain as anchors. No original sensitive values are stored here.
    """
    if key not in RESTRICTED_SOURCE_KEYS:
        return markup
    from support_content import _Tree
    tree = _Tree(markup)
    field = "page_id" if key.startswith("page-") else "p"
    identity = key.split("-", 1)[1]
    links = []
    for node in tree.nodes:
        if node.tag != "a":
            continue
        address = urlsplit(unescape(node.attrs.get("href", "")))
        if (address.scheme in {"http", "https"} and address.hostname in SCHOOL_HOSTS
                and address.path.rstrip("/") in {"", "/index.php"}
                and parse_qs(address.query) == {field: [identity]}):
            links.append(node)
    link_starts = {node.start for node in links}
    def empty_after_removal(node):
        if node.start in link_starts:
            return True
        if node.tag not in {"p", "div", "nav", "footer", "section", "span"}:
            return False
        closing = markup.rfind("</", node.opening_end, node.end)
        if closing < node.opening_end:
            return False
        remaining = markup[node.opening_end:closing]
        children = [child for child in tree.descendants(node) if child.parent is node]
        for child in reversed(children):
            if not empty_after_removal(child):
                return False
            start, end = child.start-node.opening_end, child.end-node.opening_end
            remaining = remaining[:start] + remaining[end:]
        return not re.sub(r"<!--[\s\S]*?-->", "", remaining).strip()
    removals = []
    for link in links:
        container = link
        while container.parent and empty_after_removal(container.parent):
            container = container.parent
        removals.append(container)
    outer = {node.start: node for node in removals if not any(
        other.start < node.start and node.end <= other.end for other in removals)}
    for node in sorted(outer.values(), key=lambda n: n.start, reverse=True):
        identifiers = dict.fromkeys(child.attrs["id"] for child in [node] + tree.descendants(node)
                                    if "id" in child.attrs)
        aliases = "".join('<span id="' + escape(ident, quote=True) + '"></span>'
                          for ident in identifiers)
        markup = markup[:node.start] + aliases + markup[node.end:]
    return markup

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

def build(root, output, only=None, prepare_review=False):
    items = {i["key"]:i for i in json.loads((root/"content/inventory.json").read_text(encoding="utf-8-sig"))["items"]}
    routes = get_routes(root, items)
    gallery_file = root/"content/galeria-prac.json"
    if gallery_file.is_file():
        routes[GALLERY] = "galerie"
        items[GALLERY] = json.loads(gallery_file.read_text(encoding="utf-8"))
    support_file = root / "content" / (SUPPORT + ".json")
    if support_file.is_file():
        routes[SUPPORT] = SUPPORT
        items[SUPPORT] = json.loads(support_file.read_text(encoding="utf-8"))
    assets = output/"assets"
    shared = {"logo.webp": pinned_asset(assets,"logo.webp",(root/"assets/logo.webp").read_bytes())}
    for name in ("navigation.css", "navigation.js", "school_accents.css"):
        shared[name] = pinned_asset(assets,name,(HERE/name).read_text(encoding="utf-8").encode("utf-8"))
    for name in ("bip-mark.png", "gov-emblem.png", *(entry[1] for entry in FUNDING)):
        shared[name] = pinned_asset(assets, name, (HERE/name).read_bytes())
    for name, source in (("bulletin.css", BIP_CSS), ("display-settings.css", PREFERENCE_CSS),
                         ("display-settings.js", PREFERENCE_JS), ("home-tools.css", HOME_CSS), ("home-tools.js", HOME_JS)):
        shared[name] = pinned_asset(assets, name, source.encode("utf-8"))
    for name in SOCIAL_MARKS.values():
        shared["social-" + name] = pinned_asset(assets, "social-" + name, (SOCIAL_MARK_DIR / name).read_bytes())
    for name, file in FILM_POSTERS.items():
        shared[name] = pinned_asset(assets, name, file.read_bytes())
    for name, data in (("quick-links.css", SHORTCUTS_CSS), ("quick-links.js", SHORTCUTS_JS),
                       ("career-paths.css", CAREER_CSS), ("school-films.css", FILMS_CSS), ("school-films.js", FILMS_JS)):
        shared[name] = pinned_asset(assets, name, data.encode("utf-8"))
    versions = {}
    if only and not set(only).issubset(items):
        raise ValueError("Unknown review item")
    for key,item in items.items():
        if only and key not in only:
            continue
        folder = routes[key]
        if key not in {GALLERY, SUPPORT} and not prepare_review and item.get("official_navigation") is not True and item.get("review_version"):
            # A staged rollout keeps any item awaiting editorial permission at its
            # last reviewed HTML. Validate the frozen bytes before restoring it.
            previous = root / "projekt" / "podglady" / key / item["reviewed_commit"] / "index.html"
            data = previous.read_bytes()
            version = item["review_version"]
            if sha256(data.replace(version.encode(), VERSION_TOKEN.encode())).hexdigest() != version:
                raise ValueError(f"{key}: invalid previous review snapshot")
            save(output/folder/"index.html", data)
            versions[key] = version
            continue
        def url_for(other):
            return PUBLIC + (routes[other]+"/" if routes[other] else "")
        def asset_url(name):
            return PUBLIC+"assets/"+shared.get(name,name)
        if key == GALLERY:
            html = ('<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
                    '<meta name="robots" content="noindex,nofollow"><title>Galeria prac uczniów | ZSP nr 6</title></head>'
                    + render_gallery(url_for))
        elif key == SUPPORT:
            html = ('<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
                    f'<meta name="robots" content="noindex,nofollow"><title>{SUPPORT_TITLE} | ZSP nr 6</title></head>'
                    + render_schedule(root, items, url_for))
        else:
            sha = item.get("design_source_commit") or item["reviewed_commit"]
            if not re.fullmatch(r"[a-f0-9]{40}",sha or ""):
                raise ValueError(f"Missing immutable review for {key}")
            source = root/"projekt"/"podglady"/key/sha
            html = (source/"index.html").read_text(encoding="utf-8-sig")
        head = re.search(r'<head\b[^>]*>(.*?)</head>',html,re.S | re.I)[1]
        if key == "page-295":
            head = re.sub(r"<title>.*?</title>", "<title>Grono pedagogiczne | ZSP nr 6</title>", head, flags=re.S)
        def asset(match):
            name = match["name"]
            if key == GALLERY:
                raise ValueError("Gallery assets must be registered with pinned_asset")
            path = source/"assets"/name
            data = path.read_text(encoding="utf-8").encode("utf-8") if path.suffix in (".css", ".js") else path.read_bytes()
            if key == CONTACT:
                data = contact_asset(name,data,url_for)
            if key in {CONTACT, "page-2537"}:
                from contact_public import redact_contact_asset
                data = redact_contact_asset(key, name, data)
            label = pinned_asset(assets,name,data)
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
        if key in {"page-297", "page-316", "page-295", "page-306"}:
            from support_content import redact_support
            content = redact_support(key,content,url_for)
        if key in {"page-297", "page-316", "page-295", "page-3458"}:
            from support_public_info import redact_support_public_info
            content = redact_support_public_info(key, content, url_for)
        if key in {"page-3042", "page-2906"}:
            from student_content import redact_student
            content = redact_student(key,content,url_for)
        if key in {"page-226", "page-3042"}:
            from declaration_privacy import redact_declaration
            content = redact_declaration(key,content,url_for)
        if key in {"page-304", "post-695"}:
            from participation import redact_participation
            content = redact_participation(key,content)
        if key in {"page-498", "post-492", "post-689"}:
            from group_reports import redact_group_reports
            content = redact_group_reports(key,content)
        if key in {"post-689", "post-695", "post-2396", "post-23120"}:
            from editorial_reports import redact_events
            content = redact_events(key, content)
        from staff_roles import redact_staff_roles
        from career_privacy import redact_career_people
        content = redact_staff_roles(key, content)
        content = redact_career_people(key, content)
        content = remove_unredacted_source_links(content,key)
        dialogs = "\n".join(DIALOG.findall(html))
        content = content+"\n"+dialogs
        if key in {CONTACT, "page-2537"}:
            from contact_public import redact_contact_markup
            content = redact_contact_markup(key, content, url_for)
        content = rewrite_links(content,key,items,url_for).replace('href="#'+old_id+'"','href="#school-main"')
        content = ASSET.sub(asset,content)
        is_home = key == HOME
        survey_resources = ""
        if is_home or key == "page-3042":
            def publish(name, data):
                return asset_url(pinned_asset(assets, name, data))
            agenda = render_agenda(publish)
            render = render_home if is_home else render_students
            content = render(content, url_for, agenda)
            css = AGENDA_CSS + (SURVEY_HOME_CSS if is_home else STUDENTS_CSS)
            sheet = publish("survey-" + key + ".css", css.encode("utf-8"))
            script = publish("school-agenda.js", AGENDA_JS.encode("utf-8"))
            survey_resources = f'<link rel="stylesheet" href="{sheet}">\n<script defer src="{script}"></script>'
        elif key == "post-23120":
            content = render_news(content, url_for, gallery_url=url_for(GALLERY) if GALLERY in routes else None)
            news_sheet = pinned_asset(assets, "survey-news.css", NEWS_CSS.encode("utf-8"))
            survey_resources = f'<link rel="stylesheet" href="{asset_url(news_sheet)}">'
        elif key == SUPPORT:
            sheet = pinned_asset(assets, "dyzury.css", SCHEDULE_CSS.encode("utf-8"))
            survey_resources = f'<link rel="stylesheet" href="{asset_url(sheet)}">'
        elif key == GALLERY:
            sheet = pinned_asset(assets, "student-gallery.css", GALLERY_CSS.encode("utf-8"))
            survey_resources = f'<link rel="stylesheet" href="{asset_url(sheet)}">'
        careers = add_career_paths(key, content)
        if careers != content:
            content = careers
            survey_resources += f'\n<link rel="stylesheet" href="{asset_url("career-paths.css")}">'
        if key in PAGE_FILMS:
            content = add_school_films(key, content, asset_url)
            survey_resources += (f'\n<link rel="stylesheet" href="{asset_url("school-films.css")}">'
                                 f'\n<script defer src="{asset_url("school-films.js")}"></script>')
        for transform, name, css in ((add_staff, "grono", STAFF_CSS),
                                     (add_support_hub, "wsparcie", SUPPORT_HUB_CSS),
                                     (add_help, "pytania-i-dojazd", HELP_CSS)):
            updated = transform(key, content, url_for)
            if updated != content:
                content = updated
                sheet = pinned_asset(assets, name + ".css", css.encode("utf-8"))
                survey_resources += f'\n<link rel="stylesheet" href="{asset_url(sheet)}">'
        if key == CONTACT:
            map_script = pinned_asset(assets, "mapa.js", HELP_JS.encode("utf-8"))
            survey_resources += f'\n<script defer src="{asset_url(map_script)}"></script>'
        bulletin_url = asset_url("bip-mark.png")
        chrome_head = header(key, url_for, asset_url,
                             tools=toolbar(url_for, search_items({k: v for k, v in items.items() if k not in {GALLERY, SUPPORT}}), mobile_bip=bulletin_url),
                             coat_of_arms=emblem(asset_url("gov-emblem.png")) if is_home else "",
                             bulletin=bip_link(bulletin_url))
        review_link = f"/ZSP6/projekt/wersje/{key}/{VERSION_TOKEN}/index.html"
        chrome_foot = footer(key, url_for, review_link, item["issue_url"], bulletin=bip_link(bulletin_url, placement="footer"),
                             funding=funding_links(url_for, asset_url), logo_url=asset_url("logo.webp"), extra_pages=routes)
        if key in {GALLERY, "post-23120"} and GALLERY in routes:
            chrome_head = chrome_head.replace(" — ", ", ")
            chrome_foot = chrome_foot.replace(" — ", ", ")
        home_resources = (f'<link rel="stylesheet" href="{asset_url("home-tools.css")}">\n'
                          f'<script defer src="{asset_url("home-tools.js")}"></script>')
        if survey_resources:
            home_resources += "\n" + survey_resources
        page = f'''<!doctype html>
<html lang="pl"><head>{head}
<meta name="zsp6-item" content="{key}">
<meta name="zsp6-review-version" content="{VERSION_TOKEN}">
<link rel="stylesheet" href="{asset_url("navigation.css")}">
<link rel="stylesheet" href="{asset_url("bulletin.css")}">
<link rel="stylesheet" href="{asset_url("display-settings.css")}">
<script defer src="{asset_url("navigation.js")}"></script>
<script defer src="{asset_url("display-settings.js")}"></script>
{home_resources}
<link rel="stylesheet" href="{asset_url("school_accents.css")}">
<link rel="stylesheet" href="{asset_url("quick-links.css")}">
<script defer src="{asset_url("quick-links.js")}"></script>
</head><body>
{chrome_head}
{content}
{chrome_foot}
{render_shortcuts(url_for, asset_url)}
</body></html>
'''
        page = clean_html(page, key)
        version = sha256(page.encode("utf-8")).hexdigest()
        registered = item.get("review_version")
        if registered and registered != version and not prepare_review:
            raise ValueError(f"{key}: changed view requires --prepare-review and a new individual revision")
        page = page.replace(VERSION_TOKEN,version)
        versions[key] = version
        save(output/folder/"index.html",page)
        frozen = root/"projekt"/"wersje"/key/version/"index.html"
        if frozen.exists() and frozen.read_bytes() != page.encode("utf-8"):
            raise ValueError(f"Immutable review file changed: {key}")
        save(frozen,page)
        if registered == version:
            reviewed = item["reviewed_commit"]
            address = f"/ZSP6/projekt/podglady/{key}/{reviewed}/index.html"
            if not re.fullmatch(r"[a-f0-9]{40}", reviewed) or urlsplit(item["review_url"]).path != address:
                raise ValueError(f"{key}: review URL disagrees with commit")
            snapshot = root/address.removeprefix("/ZSP6/")
            if snapshot.exists() and snapshot.read_bytes() != page.encode("utf-8"):
                raise ValueError(f"{key}: existing commit snapshot differs")
            save(snapshot,page)
    print(f"Built {len(versions)} student routes at {output}")
    return versions

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE.parents[1], help="Checkout with the review catalog and public exports")
    parser.add_argument("--output", type=Path, help="Defaults to szkola/ under the selected checkout")
    parser.add_argument("--item", action="append", help="Render a specific inventory item; repeat to build several")
    parser.add_argument("--prepare-review", action="store_true", help="Prepare a changed document for a new individual commit")
    args = parser.parse_args()
    build(args.root,args.output or args.root/"szkola",args.item,args.prepare_review)

