(() => {
  const panel = document.getElementById('vip-privacy-panel');
  const trigger = document.querySelector('[data-consent-open]');
  if (!panel) return;
  const form = panel.querySelector('[data-consent-form]');
  const key = 'vipach-optional-content-v1';
  const names = ['youtube', 'calendar'];
  const empty = () => ({ decided: false, youtube: false, calendar: false });
  function restore() {
    try {
      const raw = JSON.parse(sessionStorage.getItem(key));
      if (raw && typeof raw.decided === 'boolean') {
        return { decided: raw.decided, youtube: raw.youtube === true, calendar: raw.calendar === true };
      }
    } catch { /* storage unavailable */ }
    return empty();
  }
  let state = restore();
  function notify() { window.dispatchEvent(new Event('vipach:consent')); }
  function save(next) {
    state = next;
    try { sessionStorage.setItem(key, JSON.stringify(state)); } catch { /* page-local fallback */ }
    syncForm();
    notify();
  }
  function syncForm() {
    for (const name of names) form.querySelector('[name='+name+']').checked = state[name];
  }
  function dialog(show, focus = false) {
    panel.hidden = !show;
    trigger?.setAttribute('aria-expanded', String(show));
    if (show) syncForm();
    if (focus && show) panel.querySelector('h2')?.focus({ preventScroll: true });
    else if (focus && trigger) trigger.focus({ preventScroll: true });
  }
  function choose(value) {
    save({ decided: true, youtube: value, calendar: value });
    dialog(false, true);
  }
  window.vipachConsent = Object.freeze({
    allowed: name => names.includes(name) && state[name],
    set(name, value) {
      if (names.includes(name)) save({ ...state, [name]: value === true });
    },
  });
  if (trigger) document.getElementById('vip-privacy-trigger').hidden = false;
  trigger?.addEventListener('click', () => dialog(panel.hidden, true));
  panel.querySelectorAll('[data-consent-all]').forEach(button => {
    button.addEventListener('click', () => choose(button.dataset.consentAll === 'allow'));
  });
  form.querySelector('[data-consent-save]').addEventListener('click', () => {
    save({ decided: true, youtube: form.querySelector('[name=youtube]').checked, calendar: form.querySelector('[name=calendar]').checked });
    dialog(false, true);
  });
  panel.addEventListener('keydown', event => {
    if (event.key === 'Escape') dialog(false, true);
  });
  window.addEventListener('pageshow', event => {
    if (event.persisted) {
      state = restore();
      dialog(!state.decided);
      notify();
    }
  });
  dialog(!state.decided);
})();
