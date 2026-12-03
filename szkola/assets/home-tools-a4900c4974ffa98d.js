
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
