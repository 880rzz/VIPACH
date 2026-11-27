// The fixed contact shortcut moves only while its normal dock would cover the film.
(() => {
  const player = document.querySelector('.vip-film-player[data-embed]');
  if (!player) return;
  const film = player.closest('.vip-opening-film');
  const play = player.querySelector('.vip-film-play');
  const notice = player.querySelector('.vip-film-notice');
  const poster = player.querySelector('.vip-film-poster');
  const template = player.querySelector('template');
  const progress = player.querySelector('.vip-film-status');
  const controls = film.querySelector('.vip-film-controls');
  const close = controls.querySelector('.vip-film-close');
  let frameEl = null;

  play.hidden = false;
  notice.hidden = false;
  play.addEventListener('click', () => {
    if (frameEl) return;
    const frame = template.content.querySelector('iframe').cloneNode();
    frameEl = frame;
    frame.addEventListener('load', () => {
      if (frame === frameEl) progress.textContent = '';
    }, { once: true });
    progress.textContent = progress.dataset.message;
    frame.src = player.dataset.embed;
    player.append(frame);
    controls.hidden = false;
    frame.focus({ preventScroll: true });
    play.hidden = true;
    notice.hidden = true;
    poster.hidden = true;
  });
  close.addEventListener('click', () => {
    if (!frameEl) return;
    frameEl.remove();
    frameEl = null;
    controls.hidden = true;
    progress.textContent = '';
    poster.hidden = false;
    notice.hidden = false;
    play.hidden = false;
    play.focus({ preventScroll: true });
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
