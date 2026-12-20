(() => {
  'use strict';

  const navigation = document.querySelector('nav[data-preserve-planning-paths]');
  if (!navigation || !document.getElementById('planning-paths')) return;

  const allowedFragments = new Set(['#planning-paths', '#browse-collections', '#logistics-shift-handoff']);
  const languageLinks = Array.from(navigation.querySelectorAll('a[hreflang]'), (link) => [
    link, link.getAttribute('href'),
  ]);

  function syncLanguageLinks() {
    const hash = window.location.hash;
    const section = allowedFragments.has(hash) && document.getElementById(hash.slice(1)) ? hash : '';
    for (const [link, baseHref] of languageLinks) {
      link.setAttribute('href', baseHref + section);
    }
  }

  syncLanguageLinks();
  window.addEventListener('hashchange', syncLanguageLinks);
  window.addEventListener('pageshow', syncLanguageLinks);
})();
