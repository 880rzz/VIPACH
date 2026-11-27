// The fixed contact shortcut moves only while its normal dock would cover the film.
(() => {
  const player = document.querySelector('.vip-film-player[data-embed]');
  if (!player) return;
  const film = player.closest('.vip-opening-film');
  const enable = player.querySelector('.vip-film-enable');
  const consent = player.querySelector('.vip-film-consent');
  const template = player.querySelector('template');
  const disable = film.querySelector('.vip-film-disable');
  const choice = 'vipach-youtube-player-v1';
  let frameEl = null;

  function remember(allowed) {
    try {
      if (allowed) sessionStorage.setItem(choice, 'allow');
      else sessionStorage.removeItem(choice);
    } catch { /* The player still works when browser storage is unavailable. */ }
  }
  function allowed() {
    try { return sessionStorage.getItem(choice) === 'allow'; }
    catch { return false; }
  }
  function setPlayer(show, moveFocus = false) {
    if (show === Boolean(frameEl)) return;
    if (show) {
      frameEl = template.content.querySelector('iframe').cloneNode();
      frameEl.src = player.dataset.embed;
      player.append(frameEl);
      disable.hidden = false;
      if (moveFocus) frameEl.focus({ preventScroll: true });
    } else {
      frameEl.remove();
      frameEl = null;
      disable.hidden = true;
    }
    consent.hidden = show;
    if (!show && moveFocus) enable.focus({ preventScroll: true });
  }
  enable.hidden = false;
  enable.addEventListener('click', () => {
    remember(true);
    setPlayer(true, true);
  });
  disable.addEventListener('click', () => {
    remember(false);
    setPlayer(false, true);
  });
  setPlayer(allowed());
  // Honor withdrawal on a restored page as well as an ordinary navigation.
  window.addEventListener('pageshow', (event) => {
    if (event.persisted) setPlayer(allowed());
  });

  const shortcut = document.querySelector('.vipach-wa');
  if (!shortcut) return;

  const gap = 8;
  const header = document.querySelector('.site-header');
  let frame = 0;
  function dock() {
    const filmBox = film.getBoundingClientRect();
    const box = shortcut.getBoundingClientRect();
    const bottom = Number.parseFloat(getComputedStyle(shortcut).bottom) || 0;
    const dockBottom = window.innerHeight - bottom;
    const dockTop = dockBottom - box.height;
    const collides = box.left < filmBox.right && box.right > filmBox.left &&
      dockTop < filmBox.bottom + gap && dockBottom > filmBox.top - gap;
    let target = dockTop;
    if (collides && filmBox.height > 0) {
      // Prefer the space just above the film; on unusually short views, keep
      // the lower playback controls free without placing the link off-screen.
      const clearHeader = (header?.getBoundingClientRect().bottom || 0) + gap;
      const minTop = Math.min(clearHeader, Math.max(gap, dockTop));
      target = Math.max(minTop, filmBox.top - gap - box.height);
    }
    const shift = Math.min(0, target - dockTop);
    if (shift) shortcut.style.transform = `translateY(${shift}px)`;
    else shortcut.style.removeProperty('transform');
  }
  function schedule() {
    if (frame) return;
    frame = window.requestAnimationFrame(() => {
      frame = 0;
      dock();
    });
  }
  window.addEventListener('scroll', schedule, { passive: true });
  window.addEventListener('resize', schedule, { passive: true });
  window.addEventListener('pageshow', schedule);
  if ('ResizeObserver' in window) {
    const resizer = new ResizeObserver(schedule);
    resizer.observe(film);
    resizer.observe(document.body);
  }
  dock();
})();
