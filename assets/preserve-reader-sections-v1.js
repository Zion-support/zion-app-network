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

  let lastRead = '';
  let scrollTimer;

  function sync() {
    const { hash } = window.location;
    const candidate = hash || lastRead;
    const section = allowed.has(candidate) && document.getElementById(candidate.slice(1)) ? candidate : '';
    for (const [link, href] of links) link.setAttribute('href', href + section);
  }

  function rememberSection() {
    // An explicit fragment owns navigation. Moving focus to the language
    // links can itself scroll the reader to the top.
    if (window.location.hash || links.some(([link]) => link === document.activeElement)) return;
    const height = window.innerHeight;
    let best = null;
    for (const hash of allowed) {
      const target = document.getElementById(hash.slice(1));
      if (!target) continue;
      const bounds = target.getBoundingClientRect();
      const overlap = Math.min(bounds.bottom, height) - Math.max(bounds.top, 0);
      if (overlap <= 0) continue;
      const containsCenter = bounds.top <= height / 2 && bounds.bottom >= height / 2;
      if (!best || (containsCenter && !best.containsCenter) ||
          (containsCenter === best.containsCenter && overlap > best.overlap)) {
        best = { hash, containsCenter, overlap };
      }
    }
    if (best) {
      lastRead = best.hash;
      sync();
    }
  }

  // Only record a settled viewport so scrolling back to the selector does
  // not replace the last section with content merely passed on the way.
  window.addEventListener('scroll', () => {
    window.clearTimeout(scrollTimer);
    scrollTimer = window.setTimeout(rememberSection, 100);
  }, { passive: true });

  sync();
  window.addEventListener('hashchange', sync);
  window.addEventListener('pageshow', sync);
})();
