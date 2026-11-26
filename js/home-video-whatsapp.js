// The fixed contact shortcut moves only while its normal dock would cover the film.
(() => {
  const video = document.querySelector('.vip-opening-film video[controls]');
  const shortcut = document.querySelector('.vipach-wa');
  if (!video || !shortcut) return;

  const gap = 8;
  const header = document.querySelector('.site-header');
  let frame = 0;
  function dock() {
    const film = video.getBoundingClientRect();
    const box = shortcut.getBoundingClientRect();
    const bottom = Number.parseFloat(getComputedStyle(shortcut).bottom) || 0;
    const dockBottom = window.innerHeight - bottom;
    const dockTop = dockBottom - box.height;
    const collides = box.left < film.right && box.right > film.left &&
      dockTop < film.bottom + gap && dockBottom > film.top - gap;
    let target = dockTop;
    if (collides && film.height > 0) {
      // Prefer the space just above the film; on unusually short views, keep
      // the lower playback controls free without placing the link off-screen.
      const clearHeader = (header?.getBoundingClientRect().bottom || 0) + gap;
      const minTop = Math.min(clearHeader, Math.max(gap, dockTop));
      target = Math.max(minTop, film.top - gap - box.height);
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
    resizer.observe(video);
    resizer.observe(document.body);
  }
  dock();
})();
