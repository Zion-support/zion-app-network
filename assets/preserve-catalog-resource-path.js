(() => {
  'use strict';

  const nav = document.querySelector('nav[data-preserve-catalog-resource-path]');
  if (!nav) return;
  const directory = new URL('.', window.location.href);
  const filenames = new Map([
    ['catalog-navigation.html', 'en'],
    ['catalog-navigation-pt-br.html', 'pt'],
    ['catalog-navigation-es.html', 'es'],
    ['catalog-navigation-fr.html', 'fr'],
    ['catalog-navigation-de.html', 'de'],
  ]);
  const current = filenames.get(window.location.pathname.slice(directory.pathname.length));
  if (!current) return;
  const sectionPrefixes = ['start-here', 'resource-path', 'field-ticket', 'operational-planning', 'translated-collections'];

  const links = [];
  for (const link of nav.querySelectorAll('a[hreflang][href]')) {
    const href = link.getAttribute('href');
    const url = new URL(href, window.location.href);
    const code = filenames.get(url.pathname.slice(directory.pathname.length));
    if (url.origin === directory.origin && url.pathname.startsWith(directory.pathname) &&
        !url.search && !url.hash && code && link.hreflang.toLowerCase() === (code === 'pt' ? 'pt-br' : code)) {
      links.push([link, href, code]);
    }
  }

  function syncLinks() {
    const prefix = sectionPrefixes.find((candidate) => {
      const id = candidate + '-' + current;
      return window.location.hash === '#' + id && document.getElementById(id);
    });
    for (const [link, href, code] of links) {
      link.setAttribute('href', prefix ? href + '#' + prefix + '-' + code : href);
    }
  }
  syncLinks();
  window.addEventListener('hashchange', syncLinks);
  window.addEventListener('pageshow', syncLinks);
})();
