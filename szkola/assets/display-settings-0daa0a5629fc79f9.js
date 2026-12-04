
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
