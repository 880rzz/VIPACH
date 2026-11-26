(() => {
  const url = new URL(location.href);
  // Only the unlocalized opening page negotiates, never deep or explicit locale URLs.
  if (!['/', '/index.html'].includes(url.pathname)) return;
  const supported = new Set(['en', 'de', 'hu']);
  const explicit = url.searchParams.get('lang');
  let language;
  if (explicit !== null) {
    language = explicit.toLowerCase();
    if (!supported.has(language)) return;
  } else {
    if (url.hash) return;
    const preferences = navigator.languages?.length ? navigator.languages : [navigator.language];
    language = Array.from(preferences, value => String(value || '').toLowerCase().split(/[-_]/, 1)[0])
      .find(value => supported.has(value)) || 'en';
    if (language === 'en') return;
  }
  url.pathname = '/' + language + '/';
  if (explicit !== null) url.searchParams.delete('lang');
  location.replace(url.href);
})();
