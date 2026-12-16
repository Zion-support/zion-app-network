(() => {
  'use strict';

  const navigation = document.querySelector('nav[data-preserve-return-guide]');
  if (!navigation) return;

  const allowed = new Set(['#rental-kit', '#verify-return', '#split-custody']);
  const guidePath = /^\/zion-app-network\/asset-return-verification-guide(?:-pt-br|-es|-fr|-de)?\.html$/;
  const languages = Array.from(navigation.querySelectorAll('a[hreflang][href]'), (link) =>
    [link, link.getAttribute('href')]
  ).filter(([, href]) => guidePath.test(href));

  function sync() {
    const { hash } = window.location;
    const matching = allowed.has(hash) && document.getElementById(hash.slice(1)) ? hash : '';
    for (const [link, href] of languages) link.setAttribute('href', href + matching);
  }

  sync();
  window.addEventListener('hashchange', sync);
  window.addEventListener('pageshow', sync);
})();
