(() => {
  const shell = document.querySelector('[data-vip-calendar]');
  if (!shell) return;
  const toggle = shell.querySelector('button[data-calendar-toggle]');
  const template = shell.querySelector('template');
  const panel = document.getElementById(toggle.getAttribute('aria-controls'));
  const settings = window.vipachConsent;
  if (!panel || !template || !settings) return;
  toggle.hidden = false;
  function sync() {
    if (!settings.allowed('calendar')) {
      panel.replaceChildren();
      toggle.setAttribute('aria-expanded', 'false');
      toggle.textContent = shell.dataset.show;
      return;
    }
    if (panel.firstElementChild) return;
    const url = new URL(shell.dataset.vipCalendar);
    if (url.protocol !== 'https:' || url.hostname !== 'calendar.google.com' || url.pathname !== '/calendar/embed') return;
    url.searchParams.set('mode', 'AGENDA');
    const frame = template.content.firstElementChild.cloneNode(true);
    frame.src = url.href;
    panel.replaceChildren(frame);
    toggle.setAttribute('aria-expanded', 'true');
    toggle.textContent = shell.dataset.hide;
  }
  toggle.addEventListener('click', () => settings.set('calendar', !settings.allowed('calendar')));
  window.addEventListener('vipach:consent', sync);
  sync();
})();
