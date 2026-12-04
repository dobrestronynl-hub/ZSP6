(() => {
  'use strict';
  document.querySelectorAll('[data-school-film]').forEach(card => {
    const id = card.dataset.schoolFilm;
    const load = card.querySelector('[data-film-load]');
    const close = card.querySelector('[data-film-close]');
    const poster = card.querySelector('[data-film-poster]');
    const player = card.querySelector('[data-film-player]');
    const status = card.querySelector('[data-film-status]');
    const title = card.querySelector('h3')?.textContent.trim();
    if (!/^[A-Za-z0-9_-]{11}$/.test(id || '') || !load || !close || !poster || !player || !status || !title) return;
    load.hidden = false;
    load.addEventListener('click', () => {
      if (player.querySelector('iframe')) return;
      const frame = document.createElement('iframe');
      frame.title = 'Film: ' + title;
      frame.referrerPolicy = 'strict-origin-when-cross-origin';
      frame.allow = 'encrypted-media; picture-in-picture; fullscreen';
      frame.allowFullscreen = true;
      frame.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) + '?autoplay=0&playsinline=1&rel=0';
      player.replaceChildren(frame);
      player.hidden = false;
      poster.hidden = true;
      load.hidden = true;
      close.hidden = false;
      status.textContent = 'Odtwarzacz YouTube został wczytany. Uruchom film przyciskiem odtwarzania.';
      frame.focus();
    });
    close.addEventListener('click', () => {
      player.replaceChildren();
      player.hidden = true;
      poster.hidden = false;
      load.hidden = false;
      close.hidden = true;
      status.textContent = 'Odtwarzacz został zamknięty.';
      load.focus();
    });
  });
})();
