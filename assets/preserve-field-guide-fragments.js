(() => {
  'use strict';

  const fragmentByGuide = new Map([
    ['equipment-destination-example', /^equipment-lifecycle-decision-guide-2026(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['sample-handoff', /^field-visit-handoff-2026(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['discovery-scope-example', /^app-to-pilot-paths-2026(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['quote-cost-evidence-example', /^field-quote-readiness-2026(?:-pt-br|-es|-fr|-de)?\.html$/],
  ]);
  const navigation = document.querySelector('nav[data-field-guide-fragment]');
  const sectionId = navigation?.getAttribute('data-field-guide-fragment');
  const guide = fragmentByGuide.get(sectionId);
  if (!guide || !document.getElementById(sectionId)) return;

  const guideDirectory = new URL('.', window.location.href).pathname;
  const languageLinks = [];
  for (const link of navigation.querySelectorAll('a[lang][href]')) {
    const href = link.getAttribute('href');
    const destination = new URL(href, window.location.href);
    const filename = destination.pathname.split('/').pop();
    if (destination.origin === window.location.origin && !destination.search &&
        !destination.hash && destination.pathname === guideDirectory + filename && guide.test(filename)) {
      languageLinks.push([link, href]);
    }
  }

  const allowedHash = '#' + sectionId;
  function syncLanguageLinks() {
    const section = window.location.hash === allowedHash ? allowedHash : '';
    for (const [link, baseHref] of languageLinks) {
      link.setAttribute('href', baseHref + section);
    }
  }

  syncLanguageLinks();
  window.addEventListener('hashchange', syncLanguageLinks);
  window.addEventListener('pageshow', syncLanguageLinks);
})();
