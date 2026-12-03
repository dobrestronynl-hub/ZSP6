
(() => {
  const format = new Intl.DateTimeFormat('sv-SE', {timeZone: 'Europe/Warsaw', year: 'numeric', month: '2-digit', day: '2-digit'});
  function refresh() {
    const today = format.format(new Date());
    for (const agenda of document.querySelectorAll('.survey-agenda')) {
      let count = 0;
      for (const row of agenda.querySelectorAll('[data-event-end]')) {
        row.hidden = row.dataset.eventEnd < today || count >= 2;
        if (!row.hidden) count++;
      }
      agenda.querySelector('[data-agenda-empty]').hidden = count !== 0;
    }
  }
  refresh();
  window.addEventListener('pageshow', refresh);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) refresh(); });
})();
