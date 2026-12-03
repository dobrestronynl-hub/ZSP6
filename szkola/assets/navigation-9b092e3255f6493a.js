/* Native details retain a usable menu and complete sitemap without JavaScript. */
(() => {
  'use strict';
  const header = document.querySelector('.school-header');
  const nav = header?.querySelector('#school-navigation');
  const toggle = header?.querySelector('.school-menu-toggle');
  if (!header || !nav || !toggle || !window.matchMedia) return;

  const narrow = window.matchMedia('(max-width: 52rem)');
  const groups = [...nav.querySelectorAll('.school-menu-group')];
  const closeGroups = except => groups.forEach(group => {
    if (group !== except) group.open = false;
  });
  function setMenu(open, returnFocus = false) {
    nav.hidden = narrow.matches && !open;
    toggle.setAttribute('aria-expanded', String(!nav.hidden));
    if (!open) closeGroups();
    if (returnFocus && !toggle.hidden) toggle.focus();
  }
  function applyLayout() {
    const active = document.activeElement;
    const hadMenuFocus = nav.contains(active);
    const activeGroup = active?.closest?.('.school-menu-group');
    toggle.hidden = !narrow.matches;
    closeGroups();
    setMenu(!narrow.matches);
    if (narrow.matches && hadMenuFocus) toggle.focus();
    if (!narrow.matches && active === toggle) nav.querySelector('a, summary')?.focus();
    if (!narrow.matches && activeGroup) activeGroup.querySelector('summary')?.focus();
  }
  toggle.addEventListener('click', () => setMenu(nav.hidden));
  groups.forEach(group => group.addEventListener('toggle', () => {
    if (group.open) closeGroups(group);
  }));
  document.addEventListener('click', event => {
    if (!header.contains(event.target)) setMenu(false);
  });
  document.addEventListener('focusin', event => {
    if (!header.contains(event.target)) setMenu(false);
  });
  nav.addEventListener('click', event => {
    if (event.target.closest('a')) setMenu(false);
  });
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    const activeGroup = event.target.closest?.('.school-menu-group[open]');
    if (activeGroup) {
      activeGroup.open = false;
      activeGroup.querySelector('summary')?.focus();
      event.preventDefault();
      return;
    }
    if (header.contains(event.target) && narrow.matches && !nav.hidden) {
      setMenu(false, true);
      event.preventDefault();
      return;
    }
    const sitemap = event.target.closest?.('.school-sitemap[open]');
    if (sitemap) {
      sitemap.open = false;
      sitemap.querySelector('summary')?.focus();
      event.preventDefault();
    }
  });
  if (narrow.addEventListener) narrow.addEventListener('change', applyLayout);
  else narrow.addListener(applyLayout);
  applyLayout();
})();
