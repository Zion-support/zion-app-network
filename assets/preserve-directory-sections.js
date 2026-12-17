// Keep an explicitly linked, focusable directory section when changing language.
(() => {
  'use strict';
  const navigation = document.querySelector('nav[data-directory-section-switch]');
  const historySections = new Set(['resource-paths-title', 'service-planning-title', 'field-documentation-card']);
  const codes = new Map([['en', 'en'], ['pt-BR', 'pt'], ['es', 'es'], ['fr', 'fr'], ['de', 'de']]);
  const directoryPath = code => '/zion-app-network/directory-' + code + '.html';
  if (!navigation || ![...codes.values()].some(code => location.pathname === directoryPath(code))) return;

  const languageLinks = [...navigation.querySelectorAll('a[lang][hreflang][href]')].flatMap(link => {
    const lang = link.getAttribute('hreflang');
    const code = codes.get(lang);
    const href = link.getAttribute('href');
    return code && link.getAttribute('lang') === lang && href === directoryPath(code) ? [[link, href]] : [];
  });

  function sync() {
    const id = location.hash.slice(1);
    const target = historySections.has(id) ? document.getElementById(id) : null;
    const suffix = target?.matches('main h2[tabindex="-1"], main h3[tabindex="-1"]') ? '#' + id : '';
    for (const [link, href] of languageLinks) link.setAttribute('href', href + suffix);
  }

  sync();
  window.addEventListener('hashchange', sync);
  window.addEventListener('pageshow', sync);
})();
