"""Homepage tools and shared, opt-in reading preferences.

Insert toolbar() after the skip link and before the school header. Insert emblem()
before the homepage school logo; place bip_link() beside the brand and in the
footer's quick links. Give the existing footer map id="school-sitemap".

Load BIP_CSS and PREFERENCE_CSS/PREFERENCE_JS on all school pages. HOME_CSS and
HOME_JS are shared by all pages. Defer scripts after navigation.js, preferences first.
The caller supplies verified official image files; this module draws no symbols.
"""

from collections.abc import Mapping
from html import escape
from urllib.parse import urlsplit
import re


def _url(value, *, external=False):
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError("A non-empty URL is required")
    if "\\" in value or any(ord(char) < 32 for char in value):
        raise ValueError("Invalid URL characters")
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc:
        if not external or parsed.scheme not in {"https", "http"} or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("An internal path or explicit HTTP(S) destination is required")
    return escape(value, quote=True)


def emblem(image_url):
    return ('<figure class="home-emblem"><img src="' + _url(image_url, external=True)
            + '" width="48" height="58" alt="Godło Rzeczypospolitej Polskiej"></figure>')


def bip_link(image_url, destination="https://zsp6tomaszow.bip.wikom.pl/", *, placement="header"):
    if placement not in {"header", "footer"}:
        raise ValueError("BIP placement must be header or footer")
    return (f'<a class="home-bip-link" data-placement="{placement}" href="'
            + _url(destination, external=True) + '"><img src="' + _url(image_url, external=True)
            + '" width="96" height="42" alt="Biuletyn Informacji Publicznej szkoły"></a>')


def toolbar(url_for, items, *, mobile_bip=None, sitemap_url="#school-sitemap", administrator_url=None, accessibility_url=None):
    entries = list(items.values()) if isinstance(items, Mapping) else list(items)
    if len(entries) != 43 or len({item["key"] for item in entries}) != 43:
        raise ValueError("The homepage search must contain all 43 distinct records")
    topics = (
        ("student-documents", "Statuty liceum i technikum", "statut dokumenty regulamin"),
        ("s2", "Kalendarz roku szkolnego", "terminy szkolne ferie przerwa świąteczna dni wolne matura egzaminy"),
        ("s4", "Praktyki zawodowe", "praktyka praktyki praktyk staże staż terminy praktyk"),
        ("student-daily", "Plan lekcji, zastępstwa i dziennik elektroniczny", "plan zajęć plan lekcji zastępstwa zastępstwo dziennik edziennik e dziennik e-dziennik status adresów"),
        ("s0", "Zdjęcie do duplikatu legitymacji", "zdjęcie zdjęcia fotografia legitymacja legitymacji duplikat instrukcja wymiary"),
        ("s1", "Zdjęcie dla kandydatów", "zdjęcie zdjęcia fotografia kandydat rekrutacja instrukcja wymiary"),
    )
    results = []
    for anchor, label, words in topics:
        target = _url(url_for("page-3042") + "#" + anchor)
        detail = "<small>Dziennik jest dostępny. Plan lekcji i zastępstwa czekają na potwierdzenie szkoły.</small>" if anchor == "student-daily" else "<small>Dla uczniów</small>"
        results.append('<li hidden data-home-topic data-home-search-text="' + escape(label + " " + words, quote=True)
                       + '"><a href="' + target + '"><span>' + escape(label) + '</span>' + detail + '</a></li>')
    for item in entries:
        if not re.fullmatch(r"(?:page|post)-[1-9]\d*", item["key"]):
            raise ValueError("Invalid search record key")
        title = item.get("title")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Every search record needs a title")
        summary = item.get("summary", "")
        keywords = item.get("keywords", [])
        if not isinstance(summary, str) or not isinstance(keywords, list) or not all(isinstance(word, str) for word in keywords):
            raise ValueError("Search summaries and keywords must be plain text")
        searchable = " ".join([title, str(item.get("slug", "")), summary, *keywords])
        description = '<small>' + escape(summary[:180]) + '</small>' if summary else ""
        results.append('<li data-home-result data-home-search-text="' + escape(searchable, quote=True)
                       + '"><a href="' + _url(url_for(item["key"])) + '"><span>'
                       + escape(title) + '</span>' + description + '</a></li>')
    accessibility = _url(accessibility_url or url_for("page-226"), external=True)
    administrator = _url(administrator_url or url_for("page-25858"), external=True)
    mobile_link = bip_link(mobile_bip).replace('class="home-bip-link" data-placement="header"', 'class="mobile-utility-bip"') if mobile_bip else ""
    return f'''<section class="home-tools" aria-label="Narzędzia i informacje">
  <div class="school-wrap home-tools-row">
    <nav class="home-utility-links" aria-label="Informacje o witrynie">
      <a href="{accessibility}">Deklaracja dostępności</a>
      <a href="{_url(sitemap_url)}" data-home-map>Mapa strony</a>
      <a href="{administrator}">Informacja administratora</a>{mobile_link}
    </nav>
    <div class="home-controls">
      <button type="button" class="home-contrast" data-home-contrast aria-pressed="false" hidden><span class="home-contrast-symbol" aria-hidden="true"></span>Kontrast</button>
      <div class="home-font-controls" role="group" aria-label="Rozmiar tekstu" data-home-font-controls hidden>
        <button type="button" data-home-font="decrease" aria-label="Zmniejsz tekst" disabled>A↓</button>
        <button type="button" data-home-font="reset" aria-label="Przywróć domyślny rozmiar tekstu">A</button>
        <button type="button" data-home-font="increase" aria-label="Powiększ tekst">A↑</button>
        <span class="home-tools-sr" data-home-size-label>100%</span>
      </div>
      <details class="home-search" id="home-search">
        <summary><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="1.7"></circle><path d="m15.4 15.4 5 5" fill="none" stroke="currentColor" stroke-width="1.7"></path></svg><span class="home-search-label">Szukaj</span><span class="home-tools-sr"> wśród 43 działów szkoły</span></summary>
        <div class="home-search-panel">
          <form role="search" data-home-search-form hidden>
            <label for="home-query">Czego szukasz?</label>
            <div class="home-search-field"><input id="home-query" type="search" data-home-query maxlength="120" autocomplete="off" placeholder="Szukaj w witrynie"><button class="home-search-submit" type="submit">Szukaj</button></div>
            <p class="home-search-hint" id="home-search-hint">Wpisz tytuł działu lub szukaną frazę</p>
          </form>
          <div class="home-search-output" data-home-search-output>
            <p data-home-search-fallback>Wybierz dział z listy</p>
            <div class="home-search-meta"><p class="home-result-count" data-home-count role="status" aria-live="polite" aria-atomic="true">Wyniki: 43</p><button type="button" data-home-clear disabled>Wyczyść</button></div>
            <p class="home-search-empty" data-home-empty hidden>Brak wyników. Spróbuj krótszej frazy albo wyczyść wyszukiwanie.</p>
            <ul class="home-search-results" data-home-results>{''.join(results)}</ul>
          </div>
        </div>
      </details>
    </div>
    <p class="home-tools-sr" data-home-preference-status role="status" aria-live="polite" aria-atomic="true"></p>
  </div>
</section>'''


BIP_CSS = r"""
.home-bip-link { display:inline-flex; align-items:center; justify-content:center; flex:0 0 auto; width:112px; min-height:48px; padding:6px 8px; border:1px solid #c5ccbf; background:#fff; box-sizing:border-box; }
.home-bip-link img { display:block; width:96px; max-width:100%; height:auto; max-height:44px; object-fit:contain; }
.home-bip-link:focus-visible { outline:3px solid #e76415; outline-offset:4px; }
.school-brand-row { flex-wrap:wrap; }
.school-footer-quick .home-bip-link { margin-top:.7rem; }
@media(max-width:52rem) { .school-brand-row .home-bip-link { width:92px; min-height:44px; padding:5px 7px; } .school-brand-row .home-bip-link img { width:76px; } }
"""


HOME_CSS = r"""
.home-tools, .home-tools * { box-sizing:border-box; }
.home-tools { position:relative; z-index:40; color:#f7f5ef; background:#202821; border-bottom:1px solid #52634b; font:400 1rem/1.5 Arial,Helvetica,sans-serif; }
.home-tools-row { position:relative; display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:.3rem 1rem; padding-block:.35rem; }
.home-utility-links { display:flex; align-items:center; flex-wrap:wrap; gap:0 1rem; }
.home-utility-links a { display:inline-flex; align-items:center; min-height:44px; color:inherit; font-size:.875rem; line-height:1.35; text-decoration:none; overflow-wrap:anywhere; }
.home-utility-links a:hover { text-decoration:underline; text-underline-offset:.2em; }
.home-controls { display:flex; align-items:center; flex-wrap:wrap; gap:.35rem; }
.home-tools button, .home-search > summary { display:inline-flex; align-items:center; justify-content:center; gap:.45rem; min-width:44px; min-height:44px; padding:.45rem .6rem; border:1px solid #94a087; color:inherit; background:transparent; font:600 .875rem/1.35 Arial,Helvetica,sans-serif; cursor:pointer; }
.home-tools button:hover, .home-search > summary:hover, .home-search[open] > summary { background:#3a4932; }
.home-tools button:disabled { cursor:default; opacity:.5; }
.home-tools a:focus-visible, .home-tools button:focus-visible, .home-tools input:focus-visible, .home-search > summary:focus-visible { outline:3px solid #f7f5ef; outline-offset:3px; }
.home-tools [hidden] { display:none!important; }
.home-contrast-symbol { display:inline-block; width:15px; height:15px; border:1px solid currentColor; border-radius:50%; background:linear-gradient(90deg,currentColor 50%,transparent 50%); flex:0 0 auto; }
.home-font-controls { display:flex; gap:0; }
.home-font-controls button + button { border-left:0; }
.home-search > summary { list-style:none; }
.home-search > summary::-webkit-details-marker { display:none; }
.home-search > summary svg { flex:0 0 auto; }
.home-search-panel { position:absolute; top:calc(100% + .35rem); right:0; width:min(42rem,calc(100vw - 2rem)); max-height:min(65vh,38rem); overflow:auto; overscroll-behavior:contain; padding:1.2rem; color:#202821; background:#f7f5ef; border:1px solid #aeb8a5; border-top:3px solid #e76415; box-shadow:0 12px 24px #20282124; }
.home-search-panel button:hover { background:#e0e5d9; }
.home-search-panel :is(a,button,input):focus-visible { outline-color:#202821; }
.home-search-panel label { display:block; font-weight:700; margin-bottom:.45rem; }
.home-search-field { display:flex; gap:.4rem; }
.home-search-field input { min-width:0; flex:1 1 0; width:100%; min-height:46px; padding:.6rem; border:1px solid #84917a; background:#fff; color:#202821; font:inherit; }
.home-search-field .home-search-submit { color:#f7f5ef; background:#202821; }
.home-search-field .home-search-submit:hover { background:#3a4932; }
.home-search-meta { display:flex; align-items:center; justify-content:space-between; gap:.7rem; }
.home-search-hint, .home-result-count { margin:.6rem 0; font-size:.875rem; }
.home-search-empty { padding:.9rem 0; }
.home-search-results { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:0 1rem; padding:0; margin:.5rem 0 0; list-style:none; }
.home-search-results li { min-width:0; border-top:1px solid #c5ccbf; }
.home-search-results a { display:flex; flex-direction:column; justify-content:center; gap:.2rem; min-height:46px; padding:.65rem .25rem; color:inherit; text-decoration:none; overflow-wrap:anywhere; }
.home-search-results a:hover { text-decoration:underline; text-underline-offset:.2em; }
.home-search-results small { font-size:.875rem; color:#4c594f; }
.home-tools-sr { position:absolute!important; width:1px!important; height:1px!important; overflow:hidden!important; clip:rect(0,0,0,0)!important; white-space:nowrap!important; padding:0!important; margin:-1px!important; border:0!important; }
.home-emblem { display:flex; align-items:center; justify-content:center; flex:0 0 auto; margin:0; width:68px; min-height:78px; padding:8px; background:#fff; border:1px solid #c5ccbf; }
.home-emblem img { display:block; width:48px; height:58px; object-fit:contain; }
.school-brand-row:has(.home-emblem) { justify-content:flex-start; gap:1rem 1.5rem; }
.school-brand-row:has(.home-emblem) .school-motto { margin-inline:auto; }
@media(min-width:52.001rem) {
 html[data-home-search-ready] .home-search { width:20rem; }
 html[data-home-search-ready] .home-search > summary { display:none; }
 html[data-home-search-ready] .home-search-panel { position:static; width:auto; max-height:none; overflow:visible; padding:0; border:0; color:#f7f5ef; background:transparent; box-shadow:none; }
 html[data-home-search-ready] .home-search-panel form > :is(label,.home-search-hint) { position:absolute; width:1px; height:1px; overflow:hidden; clip:rect(0,0,0,0); margin:0; }
 html[data-home-search-ready] .home-search-field { gap:0; }
 html[data-home-search-ready] .home-search-field input { min-height:44px; font-size:.875rem; }
 html[data-home-search-ready] .home-search-field .home-search-submit { border-left:0; }
 html[data-home-search-ready] .home-search-output { position:absolute; top:calc(100% + .35rem); right:0; width:min(42rem,calc(100vw - 2rem)); max-height:min(65vh,38rem); overflow:auto; padding:1.2rem; color:#202821; background:#f7f5ef; border:1px solid #aeb8a5; border-top:3px solid #e76415; box-shadow:0 12px 24px #20282124; }
 html[data-home-search-ready] .home-search-field :is(input,button):focus-visible { outline-color:#f7f5ef; }
}
@media(max-width:52rem) {
 .home-tools-row { gap:.25rem; }
 .home-utility-links { flex:1 0 100%; gap:0 .8rem; }
 .home-controls { width:100%; justify-content:flex-end; }
 .home-tools button { padding-inline:.45rem; }
 .home-search-label { position:absolute; width:1px; height:1px; overflow:hidden; clip:rect(0,0,0,0); }
 .school-brand-row:has(.home-emblem) { display:grid; grid-template-columns:48px minmax(0,1fr) auto; gap:.7rem; }
 .home-emblem { grid-column:1; grid-row:1; width:48px; min-height:62px; padding:5px; }
 .home-emblem img { width:36px; height:48px; }
 .school-brand-row:has(.home-emblem) .school-logo { grid-column:2; grid-row:1; min-width:0; }
 .school-brand-row:has(.home-emblem) .school-menu-toggle { grid-column:3; grid-row:1; padding-inline:.65rem; gap:.5rem; }
 .school-brand-row:has(.home-emblem) .home-bip-link { grid-column:2 / -1; justify-self:start; }
}
@media(max-width:30rem) {
 .home-utility-links { display:grid; grid-template-columns:1.1fr .8fr 1.15fr; align-items:stretch; gap:.5rem; }
 .home-utility-links a { min-height:54px; font-size:.875rem; }
 .home-controls { justify-content:space-between; gap:.2rem; }
 .home-contrast { gap:.25rem!important; }
 .home-search-panel { padding:.85rem; }
 .home-search-results { grid-template-columns:1fr; }
 .home-search-field { flex-wrap:wrap; }
 .home-search-field input { flex-basis:100%; }
 .home-search-field button { margin-left:auto; }
}
@media(max-width:22rem) {
 .home-utility-links { grid-template-columns:repeat(2,minmax(0,1fr)); }
 .home-utility-links a:last-child { grid-column:1 / -1; min-height:44px; }
}
"""


PREFERENCE_CSS = r"""
html[data-home-contrast="high"] { color-scheme:dark; background:#000; }
html[data-home-contrast="high"] body,
html[data-home-contrast="high"] body *:not(img):not(svg):not(path):not(circle) { color:#fff!important; background-color:#000!important; background-image:none!important; border-color:#fff!important; box-shadow:none!important; text-shadow:none!important; }
html[data-home-contrast="high"] :is(a,button,summary),
html[data-home-contrast="high"] a :is(span,small,strong) { color:#ffeb3b!important; }
html[data-home-contrast="high"] :focus-visible { outline:3px solid #ffeb3b!important; outline-offset:4px!important; }
html[data-home-contrast="high"] img,
html[data-home-contrast="high"] .home-bip-link,
html[data-home-contrast="high"] .home-emblem,
html[data-home-contrast="high"] .school-logo { background:#fff!important; }
html[data-home-contrast="high"] button[aria-pressed="true"] { color:#000!important; background:#ffeb3b!important; }
html[data-home-contrast="high"] button[aria-pressed="true"] span { color:#000!important; background-color:transparent!important; border-color:#000!important; }
html[data-home-contrast="high"] button:disabled { opacity:1; border-style:dashed!important; color:#c8c8c8!important; }
html[data-home-size]:not([data-home-size="100"]) :is(h1,h2,h3,p,a,button,summary,label) { overflow-wrap:anywhere; }
html[data-home-size]:not([data-home-size="100"]) .school-navigation-list { flex-wrap:wrap; }
html[data-home-size]:not([data-home-size="100"]) :is(.school-nav-direct > a,.school-menu-group > summary) { white-space:normal; }
"""


PREFERENCE_JS = r"""
(() => {
  'use strict';
  const key = 'zsp6.home-tools.v1';
  const root = document.documentElement;
  const levels = [100, 112, 125];
  const readState = () => {
    try {
      const saved = JSON.parse(localStorage.getItem(key));
      if (saved && typeof saved.contrast === 'boolean' && Number.isInteger(saved.textSize) && saved.textSize >= 0 && saved.textSize < levels.length) return {contrast: saved.contrast, textSize: saved.textSize};
    } catch {}
    return {contrast: false, textSize: 0};
  };
  let state = readState();
  const originals = new Map();
  const contrast = document.querySelector('button[data-home-contrast]');
  const fontGroup = document.querySelector('[data-home-font-controls]');
  const status = document.querySelector('[data-home-preference-status]');
  let frame = 0;
  let observer;
  const setText = (node, text) => { if (node && node.textContent !== text) node.textContent = text; };
  const restore = () => {
    for (const [element, values] of originals) {
      if (!element.isConnected) { originals.delete(element); continue; }
      for (const property of ['font-size', 'line-height']) {
        const [value, priority] = values[property];
        if (value) element.style.setProperty(property, value, priority);
        else element.style.removeProperty(property);
      }
    }
  };
  function apply(manual = false) {
    if (observer) observer.disconnect();
    root.dataset.homeSize = String(levels[state.textSize]);
    if (state.contrast) root.dataset.homeContrast = 'high'; else delete root.dataset.homeContrast;
    restore();
    if (state.textSize > 0) {
      const measurements = [];
      for (const element of document.body.querySelectorAll('*')) {
        if (!(element instanceof HTMLElement) || element.matches('script,style,noscript,template') || element.closest('[aria-hidden="true"]')) continue;
        const text = [...element.childNodes].some(node => node.nodeType === Node.TEXT_NODE && node.textContent.trim());
        if (!text && !element.matches('input,textarea,select,button')) continue;
        if (!originals.has(element)) originals.set(element, Object.fromEntries(['font-size','line-height'].map(property => [property,[element.style.getPropertyValue(property),element.style.getPropertyPriority(property)]])));
        const style = getComputedStyle(element);
        measurements.push([element, parseFloat(style.fontSize), parseFloat(style.lineHeight)]);
      }
      const scale = levels[state.textSize] / 100;
      for (const [element, size, line] of measurements) {
        if (Number.isFinite(size)) element.style.setProperty('font-size', (size * scale) + 'px', 'important');
        if (Number.isFinite(line)) element.style.setProperty('line-height', (line * scale) + 'px', 'important');
      }
    }
    if (contrast) { contrast.hidden = false; contrast.setAttribute('aria-pressed', String(state.contrast)); }
    if (fontGroup) {
      fontGroup.hidden = false;
      fontGroup.querySelector('[data-home-font="decrease"]').disabled = state.textSize === 0;
      fontGroup.querySelector('[data-home-font="increase"]').disabled = state.textSize === levels.length - 1;
      setText(fontGroup.querySelector('[data-home-size-label]'), levels[state.textSize] + '%');
    }
    if (manual) {
      try { localStorage.setItem(key, JSON.stringify(state)); } catch {}
      setText(status, 'Kontrast ' + (state.contrast ? 'wysoki' : 'standardowy') + '. Rozmiar tekstu: ' + levels[state.textSize] + '%.');
    }
    if (observer) observer.observe(document.body, {subtree: true, childList: true, characterData: true});
  }
  const schedule = () => {
    if (!state.textSize || frame) return;
    frame = requestAnimationFrame(() => { frame = 0; apply(); });
  };
  if (contrast) contrast.addEventListener('click', () => { state.contrast = !state.contrast; apply(true); });
  if (fontGroup) fontGroup.addEventListener('click', event => {
    const button = event.target.closest('button[data-home-font]');
    if (!button || button.disabled) return;
    const action = button.dataset.homeFont;
    state.textSize = action === 'reset' ? 0 : Math.max(0, Math.min(levels.length - 1, state.textSize + (action === 'increase' ? 1 : -1)));
    apply(true);
  });
  observer = new MutationObserver(schedule);
  apply();
  window.addEventListener('resize', schedule, {passive: true});
  window.addEventListener('pageshow', event => { if (event.persisted) { state = readState(); apply(); } });
  window.addEventListener('storage', event => { if (event.key === key || event.key === null) { state = readState(); apply(); } });
})();
"""


HOME_CSS += """
.home-tools .home-utility-links .mobile-utility-bip{display:none}@media(max-width:52rem){.school-brand-row .home-bip-link[data-placement="header"]{display:none}.home-tools .home-tools-row{row-gap:0;padding-block:.15rem}.home-tools .home-utility-links{display:grid;grid-template-columns:minmax(0,1.08fr) minmax(0,.68fr) minmax(0,1.26fr) auto;gap:0 .3rem;width:100%;align-items:center}.home-tools .home-utility-links>a{min-height:44px;font-size:.8125rem;line-height:1.16;padding:0;min-width:0}.home-tools .home-utility-links .mobile-utility-bip{grid-column:auto;display:inline-flex;justify-content:center;align-items:center;min-width:44px;min-height:44px}.mobile-utility-bip img{display:block;width:40px;height:auto;box-sizing:border-box;background:#fff;padding:3px;border-radius:3px}.home-tools .home-controls{gap:.15rem}.home-tools .home-controls button{padding-inline:.38rem}}
"""

HOME_JS = r"""
(() => {
  'use strict';
  const tools = document.querySelector('.home-tools');
  if (!tools) return;
  const search = tools.querySelector('#home-search');
  const summary = search?.querySelector('summary');
  const form = tools.querySelector('[data-home-search-form]');
  const input = tools.querySelector('[data-home-query]');
  const clear = tools.querySelector('[data-home-clear]');
  const count = tools.querySelector('[data-home-count]');
  const empty = tools.querySelector('[data-home-empty]');
  const output = tools.querySelector('[data-home-search-output]');
  const entries = [...tools.querySelectorAll('[data-home-result]')];
  if (!search || !summary || !form || !input || !clear || !count || !empty || !output || entries.length !== 43) return;
  const desktop = matchMedia('(min-width:52.001rem)');
  document.documentElement.dataset.homeSearchReady = 'true';
  const layout = () => { search.open = desktop.matches; output.hidden = desktop.matches; };
  const showResults = () => { output.hidden = false; };
  const normalize = value => String(value).normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ł/g, 'l').replace(/Ł/g, 'L').toLocaleLowerCase('pl').trim().replace(/\s+/g, ' ');
  const topics = [...tools.querySelectorAll('[data-home-topic]')];
  const index = [...topics, ...entries].map(element => ({
    element, topic: element.hasAttribute('data-home-topic'), text: normalize(element.dataset.homeSearchText)
  }));
  function filter() {
    const words = normalize(input.value.slice(0, 120)).split(' ').filter(Boolean);
    let visible = 0;
    for (const entry of index) {
      const match = (!entry.topic || words.length > 0) && words.every(word => entry.text.includes(word));
      entry.element.hidden = !match;
      if (match) visible++;
    }
    count.textContent = 'Wyniki: ' + visible;
    empty.hidden = visible !== 0;
    clear.disabled = input.value.length === 0;
  }
  form.hidden = false;
  tools.querySelector('[data-home-search-fallback]').hidden = true;
  input.setAttribute('aria-describedby', 'home-search-hint');
  input.addEventListener('focus', showResults);
  input.addEventListener('input', () => { filter(); showResults(); });
  form.addEventListener('submit', event => { event.preventDefault(); filter(); showResults(); });
  clear.addEventListener('click', () => { input.value = ''; filter(); showResults(); input.focus(); });
  search.addEventListener('toggle', () => { if (search.open && !desktop.matches) input.focus({preventScroll: true}); });
  search.addEventListener('keydown', event => {
    if (event.key === 'Escape' && search.open) {
      event.preventDefault();
      if (desktop.matches) { input.focus(); output.hidden = true; }
      else { search.open = false; summary.focus(); }
    }
  });
  document.addEventListener('pointerdown', event => {
    if (search.open && !search.contains(event.target)) {
      if (desktop.matches) output.hidden = true; else search.open = false;
    }
  });
  desktop.addEventListener('change', layout);
  layout();
  const map = tools.querySelector('[data-home-map]');
  map?.addEventListener('click', event => {
    const target = new URL(map.href, document.baseURI);
    if (target.origin !== location.origin || target.pathname !== location.pathname || target.search !== location.search || !target.hash) return;
    const destination = document.getElementById(decodeURIComponent(target.hash.slice(1)));
    if (!destination) return;
    const details = destination.matches('details') ? destination : destination.closest('details');
    if (details) details.open = true;
    const focus = details?.querySelector('summary') || destination;
    if (!focus.matches('a,button,input,summary,[tabindex]')) focus.tabIndex = -1;
    event.preventDefault();
    destination.scrollIntoView({block: 'start'});
    focus.focus({preventScroll: true});
  });
})();
"""
