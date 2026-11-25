(() => {
  if (location.pathname !== '/' || location.hash || new URLSearchParams(location.search).has('lang')) return;
  const pref = navigator.languages?.length ? navigator.languages : [navigator.language];
  const available = new Set(['en', 'de', 'hu']);
  const lang = Array.from(pref, v => String(v || '').toLowerCase().split(/[-_]/, 1)[0]).find(v => available.has(v)) || 'en';
  if (lang !== 'hu') location.replace('/' + lang + '/' + location.search);
})();
