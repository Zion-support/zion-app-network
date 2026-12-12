(() => {
  'use strict';

  const navigation = document.querySelector('nav[data-preserve-planning-paths]');
  if (!navigation || !document.getElementById('planning-paths')) return;

  const fragment = '#planning-paths';
  const languageLinks = Array.from(navigation.querySelectorAll('a[hreflang]'), (link) => [
    link, link.getAttribute('href'),
  ]);

  function syncLanguageLinks() {
    const section = window.location.hash === fragment ? fragment : '';
    for (const [link, baseHref] of languageLinks) {
      link.setAttribute('href', baseHref + section);
    }
  }

  syncLanguageLinks();
  window.addEventListener('hashchange', syncLanguageLinks);
  window.addEventListener('pageshow', syncLanguageLinks);
})();
