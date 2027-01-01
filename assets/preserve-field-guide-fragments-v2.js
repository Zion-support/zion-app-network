(() => {
  'use strict';

  const fragmentByGuide = new Map([
    ['education', /^network-green-energy-education-showcase(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['planning-tools', /^app-network-batch40-sept25(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['before-closure', /^app-network-operations-evidence-checklist-2026(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['sample-coverage', /^mining-sample-planning-guide(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['metric-coverage', /^app-network-ai-data-analytics-2026(?:-pt|-es|-fr|-de)?\.html$/],
    ['services', /^app-network-batch79-oct05(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['documents', /^app-network-batch80-oct05(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['report-handoff-example', /^field-documentation-readiness(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['transcript-review', /^app-network-ai-voice-omnichannel-2026(?:-pt|-es|-fr|-de)?\.html$/],
    ['request-to-completion', /^form-builder-planning-guide(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['service-intake', /^network-field-service-showcase(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['review-handoff', /^datacenter-service-request-guide-2026(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['client-review', /^storage-maintenance-briefing-2026(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['people-planning', /^app-network-batch78-oct04(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['property-resources', /^network-batch96-showcase(?:-pt|-es|-fr|-de)?\.html$/],
    ['property', /^network-q4-2026-showcase(?:-pt|-es|-fr|-de)?\.html$/],
    ['controlled-change', /^app-network-batch57-sept27(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['representative-test', /^field-service-completion-pack-2026(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['equipment-destination-example', /^equipment-lifecycle-decision-guide-2026(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['operating-hours', /^app-network-energy-utilities(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['sample-handoff', /^field-visit-handoff-2026(?:-pt-br|-es|-fr|-de)?\.html$/],
    ['discovery-scope-example', /^app-to-pilot-paths-2026(?:-pt-br|-es|-fr|-de)?\.html$/],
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

  const additionalSections = {
    'before-closure': ['acceptance-pending-example'],
    education: ['pilot-decision', 'energy'],
    'planning-tools': ['more-planning'],
    property: ['education', 'energy', 'space', 'platform', 'governance'],
    'transcript-review': ['voice-appointments', 'voice-appointment-conflict'],
    services: ['operations'],
    documents: ['review-status'],
    'report-handoff-example': ['pedido-titulo', 'timestamp-reconciliation-example', 'photo-restriction'],
    'controlled-change': ['incident-evidence'],
    'service-intake': ['field-resources', 'service-workflow'],
    'client-review': ['spare-readiness', 'execution-evidence'],
    'people-planning': ['energy-water'],
    'review-handoff': ['define-request', 'prepare-quote', 'rescheduled-installation', 'po-site-mismatch-example'],
    'request-to-completion': ['starting-point', 'tray-fit', 'return-intake'],
    'representative-test': ['partial-verification', 'departure-example-title', 'pos-dual-barcode-test'],
    'sample-handoff': [
      'rack-access-evidence', 'scope-change-example', 'scope-change-title', 'scope-change-message',
      'replacement-serial-mismatch', 'rented-equipment-site-change',
    ],
    'discovery-scope-example': [
      'pilot-acceptance-example', 'pilot-unit-cost-example',
      'pilot-absolute-stop', 'pilot-readiness-gap', 'pilot-privacy-title',
    ],
    'equipment-destination-example': [
      'equipment-availability-example', 'equipment-purchase-lot', 'warranty-repair-cost-example', 'equipment-offer-comparison',
    ],
  };
  const allowed = new Set([sectionId, ...(additionalSections[sectionId] || [])].map(id => '#' + id));
  function syncLanguageLinks() {
    const { hash } = window.location;
    const section = allowed.has(hash) && document.getElementById(hash.slice(1)) ? hash : '';
    for (const [link, baseHref] of languageLinks) {
      link.setAttribute('href', baseHref + section);
    }
  }

  syncLanguageLinks();
  window.addEventListener('hashchange', syncLanguageLinks);
  window.addEventListener('pageshow', syncLanguageLinks);
})();
