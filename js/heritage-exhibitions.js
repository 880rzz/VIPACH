/* Refresh the locally rendered exhibition status. No network or visitor storage. */
(() => {
  const formatters = new Map();
  function dateAt(now, zone) {
    if (!formatters.has(zone)) {
      formatters.set(zone, new Intl.DateTimeFormat('en-CA', {
        timeZone: zone, year: 'numeric', month: '2-digit', day: '2-digit'
      }));
    }
    const parts = Object.fromEntries(formatters.get(zone).formatToParts(now)
      .filter(part => part.type !== 'literal').map(part => [part.type, part.value]));
    return parts.year + '-' + parts.month + '-' + parts.day;
  }
  function refresh() {
    const now = new Date();
    document.querySelectorAll('.heritage-venues').forEach(panel => {
      let visible = 0;
      for (const row of panel.querySelectorAll('.heritage-venue')) {
        let today;
        try { today = dateAt(now, row.dataset.timezone || 'Europe/Vienna'); }
        catch (_) { today = now.toISOString().slice(0, 10); }
        row.hidden = today > (row.dataset.reviewThrough || row.dataset.closes || '9999');
        if (row.hidden) continue;
        visible++;
        if (row.dataset.closes) {
          const state = today < row.dataset.opens ? 'upcoming' : 'current';
          row.dataset.status = state;
          const label = row.querySelector('.heritage-venue-status');
          label.textContent = label.dataset[state];
        }
      }
      const list = panel.querySelector('.heritage-venue-list');
      if (list) list.hidden = !visible;
      panel.querySelector('.heritage-venue-empty').hidden = !!visible;
    });
  }
  refresh();
  window.addEventListener('pageshow', refresh);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) refresh(); });
})();
