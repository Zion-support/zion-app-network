(() => {
  'use strict';

  const nav = document.querySelector('nav[data-preserve-reader-sections]');
  const reader = window.location.pathname.match(/^\/zion-app-network\/read\/(?:en|pt|es|fr|de)\/([a-z0-9-]+\.html)$/);
  if (!nav || !reader) return;

  const allowed = new Set(['#example', '#projects']);
  const routes = new Set(['en', 'pt', 'es', 'fr', 'de'].map(
    (locale) => '/zion-app-network/read/' + locale + '/' + reader[1],
  ));
  const links = Array.from(nav.querySelectorAll('a[hreflang][href]'), (link) =>
    [link, link.getAttribute('href')]
  ).filter(([, href]) => routes.has(href));

  function sync() {
    const { hash } = window.location;
    const section = allowed.has(hash) && document.getElementById(hash.slice(1)) ? hash : '';
    for (const [link, href] of links) link.setAttribute('href', href + section);
  }

  sync();
  window.addEventListener('hashchange', sync);
  window.addEventListener('pageshow', sync);
})();
