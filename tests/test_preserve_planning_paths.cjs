'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = path.join(__dirname, '..');
const script = fs.readFileSync(path.join(root, 'assets/preserve-planning-paths-v2.js'), 'utf8');
const suffixes = ['', '-pt-br', '-es', '-fr', '-de'];

for (const suffix of suffixes) {
  test(`Preserve the three supported guide sections from ${suffix || 'English'}`, () => {
    const page = fs.readFileSync(path.join(root, `app/network-industry-planning${suffix}.html`), 'utf8');
    assert.ok(page.includes('src="/zion-app-network/assets/preserve-planning-paths-v2.js"'));
    assert.ok(!page.includes('src="/zion-app-network/assets/preserve-planning-paths.js"'));
    const nav = page.match(/<nav[^>]+data-preserve-planning-paths[^>]*>(.*?)<\/nav>/s)[1];
    const original = [...nav.matchAll(/<a href="([^"]+)"/g)].map((match) => match[1]);
    const getHrefs = () => links.map((link) => link.href);
    assert.equal(original.length, 5);
    assert.ok(original.every((href) => !href.includes('#')));
    const links = original.map((href) => ({
      href,
      getAttribute(name) { assert.equal(name, 'href'); return this.href; },
      setAttribute(name, value) { assert.equal(name, 'href'); this.href = value; },
    }));
    const handlers = new Map();
    const window = {
      location: { hash: '#planning-paths' },
      addEventListener(name, handler) { handlers.set(name, handler); },
    };
    assert.equal((page.match(/id="logistics-shift-handoff" tabindex="-1"/g) || []).length, 1);
    const available = new Set(['planning-paths', 'browse-collections', 'logistics-shift-handoff']);
    vm.runInNewContext(script, {
      window,
      document: {
        getElementById(id) { return available.has(id) ? {} : null; },
        querySelector(selector) {
          assert.equal(selector, 'nav[data-preserve-planning-paths]');
          return { querySelectorAll(selector) { assert.equal(selector, 'a[hreflang]'); return links; } };
        },
      },
    });
    const anchored = original.map((href) => href + '#planning-paths');
    assert.deepEqual(getHrefs(), anchored);
    // Multiple lifecycle events never append the fragment twice.
    handlers.get('pageshow')();
    assert.deepEqual(getHrefs(), anchored);
    window.location.hash = '#browse-collections';
    handlers.get('hashchange')();
    assert.deepEqual(getHrefs(), original.map((href) => href + '#browse-collections'));
    handlers.get('pageshow')();
    assert.deepEqual(getHrefs(), original.map((href) => href + '#browse-collections'));
    available.delete('browse-collections');
    handlers.get('pageshow')();
    assert.deepEqual(getHrefs(), original);
    available.add('browse-collections');
    window.location.hash = '#logistics-shift-handoff';
    handlers.get('hashchange')();
    const handoff = original.map((href) => href + '#logistics-shift-handoff');
    assert.deepEqual(getHrefs(), handoff);
    handlers.get('pageshow')();
    assert.deepEqual(getHrefs(), handoff);
    available.delete('logistics-shift-handoff');
    handlers.get('pageshow')();
    assert.deepEqual(getHrefs(), original);
    available.add('logistics-shift-handoff');
    for (const hash of ['#practice', '#planning-paths-extra', '#browse-collections-extra', '#logistics-shift-handoff-extra', '#%6cogistics-shift-handoff', '#x%20y', '']) {
      window.location.hash = hash;
      handlers.get('hashchange')();
      assert.deepEqual(getHrefs(), original);
    }
    window.location.hash = '#planning-paths';
    handlers.get('pageshow')();
    assert.deepEqual(getHrefs(), anchored);
  });
}

test('Does not register handlers without the opted-in guide section', () => {
  vm.runInNewContext(script, {
    document: { querySelector() { return {}; }, getElementById() { return null; } },
    window: { addEventListener() { assert.fail('unexpected handler'); } },
  });
});

const fieldGuideScript = fs.readFileSync(path.join(root, 'assets/preserve-field-guide-fragments.js'), 'utf8');
const multiSectionGuideScript = fs.readFileSync(path.join(root, 'assets/preserve-field-guide-fragments-v2.js'), 'utf8');
const pilotSections = ['discovery-scope-example', 'pilot-acceptance-example', 'pilot-unit-cost-example', 'pilot-absolute-stop', 'pilot-readiness-gap', 'pilot-privacy-title'];
const equipmentSections = ['equipment-destination-example', 'equipment-availability-example', 'equipment-purchase-lot', 'warranty-repair-cost-example', 'equipment-offer-comparison'];
const datacenterSections = ['review-handoff', 'define-request', 'prepare-quote', 'rescheduled-installation', 'po-site-mismatch-example'];
const handoffSections = [
  'sample-handoff', 'rack-access-evidence', 'scope-change-example',
  'scope-change-title', 'scope-change-message',
  'replacement-serial-mismatch', 'rented-equipment-site-change',
];
const fieldGuideCases = [
  ['app-network-batch40-sept25', 'planning-tools', '#practice'],
  ['equipment-lifecycle-decision-guide-2026', 'equipment-destination-example', '#sample-handoff'],
  ['datacenter-service-request-guide-2026', 'review-handoff', '#practice'],
  ['field-visit-handoff-2026', 'sample-handoff', '#equipment-destination-example'],
  ['app-to-pilot-paths-2026', 'discovery-scope-example', '#pilot-acceptance-title'],
  ['app-network-batch57-sept27', 'controlled-change', '#on-call-planning'],
  ['app-network-ai-voice-omnichannel-2026', 'transcript-review', '#support-handoff'],
  ['field-documentation-readiness', 'report-handoff-example', '#preparar'],
  ['form-builder-planning-guide', 'request-to-completion', '#practice'],
  ['mining-sample-planning-guide', 'sample-coverage', '#practice'],
  ['app-network-batch78-oct04', 'people-planning', '#practice'],
  ['network-batch96-showcase', 'property-resources', '#practice'],
  ['network-q4-2026-showcase', 'property', '#practice'],
  ['storage-maintenance-briefing-2026', 'client-review', '#practice'],
  ['network-field-service-showcase', 'service-intake', '#practice'],
  ['app-network-batch79-oct05', 'services', '#practice'],
  ['app-network-batch80-oct05', 'documents', '#practice'],
  ['app-network-ai-data-analytics-2026', 'metric-coverage', '#sample-coverage'],
  ['network-green-energy-education-showcase', 'education', '#energy-extra'],
];

for (const [family, section, unknown] of fieldGuideCases) {
  const isVoice = family === 'app-network-ai-voice-omnichannel-2026';
  const isFieldService = family === 'network-field-service-showcase';
  const isRealEstate = family === 'network-batch96-showcase';
  const isQuarterlyShowcase = family === 'network-q4-2026-showcase';
  const isGreenEducation = family === 'network-green-energy-education-showcase';
  const directory = isFieldService || isRealEstate || isQuarterlyShowcase || isGreenEducation ? 'app/' : '';
  const isAnalytics = family === 'app-network-ai-data-analytics-2026';
  const familySuffixes = isVoice || isAnalytics || isRealEstate || isQuarterlyShowcase ? suffixes.map((s) => s === '-pt-br' ? '-pt' : s) : suffixes;
  for (const sourceSuffix of familySuffixes) {
    test(`Preserve ${section} across every language from ${sourceSuffix || 'English'}`, () => {
      const file = `${family}${sourceSuffix}.html`;
      const page = fs.readFileSync(path.join(root, directory, file), 'utf8');
      const nav = page.match(new RegExp(`<nav\\s[^>]*\\bdata-field-guide-fragment="${section}"[^>]*>(.*?)</nav>`, 's'))[1];
      const original = [...nav.matchAll(/href="([^"]+)"/g)].map((m) => m[1]);
      assert.equal(original.length, 5);
      assert.deepEqual(original.map((href) => href.split('/').pop()), familySuffixes.map((s) => `${family}${s}.html`));
      assert.ok(original.every((href) => !href.includes('#')));
      const isPilot = family === 'app-to-pilot-paths-2026';
      const isEquipment = family === 'equipment-lifecycle-decision-guide-2026';
      const isDatacenter = family === 'datacenter-service-request-guide-2026';
      const isSre = family === 'app-network-batch57-sept27';
      const isCalculatorPlanning = family === 'app-network-batch40-sept25';
      const isFieldDoc = family === 'field-documentation-readiness';
      const isFormBuilder = family === 'form-builder-planning-guide';
      const isMining = family === 'mining-sample-planning-guide';
      const isPeopleEnergy = family === 'app-network-batch78-oct04';
      const isStorage = family === 'storage-maintenance-briefing-2026';
      const isGovTech = family === 'app-network-batch79-oct05';
      const isLegal = family === 'app-network-batch80-oct05';
      const scriptName = isFieldService ? 'preserve-field-guide-fragments-v2.js?v=field-service-workflow'
        : isMining ? 'preserve-field-guide-fragments-v2.js?v=mining-sample-coverage'
        : isPeopleEnergy ? 'preserve-field-guide-fragments-v2.js?v=people-energy-baseline'
        : isRealEstate ? 'preserve-field-guide-fragments-v2.js?v=property-resources'
        : isQuarterlyShowcase ? 'preserve-field-guide-fragments-v2.js?v=q4-showcase-sections'
        : isStorage ? 'preserve-field-guide-fragments-v2.js?v=storage-execution-evidence'
        : isAnalytics ? 'preserve-field-guide-fragments-v2.js?v=analytics-coverage'
        : isGovTech ? 'preserve-field-guide-fragments-v2.js?v=govtech-review-sections'
        : isLegal ? 'preserve-field-guide-fragments-v2.js?v=legal-review-sections'
        : isFieldDoc ? 'preserve-field-guide-fragments-v2.js?v=field-photo-example'
        : isFormBuilder ? 'preserve-field-guide-fragments-v2.js?v=form-builder-starting-point'
        : isVoice ? 'preserve-field-guide-fragments-v2.js?v=voice-appointment-conflict'
        : isSre ? 'preserve-field-guide-fragments-v2.js?v=incident-evidence'
        : isGreenEducation ? 'preserve-field-guide-fragments-v2.js?v=green-education-energy-anchor'
        : isCalculatorPlanning ? 'preserve-field-guide-fragments-v2.js?v=calculator-planning-sections'
        : isEquipment ? 'preserve-field-guide-fragments-v2.js?v=equipment-cases-3'
        : isDatacenter ? 'preserve-field-guide-fragments-v2.js?v=service-request-po-site'
        : isPilot ? 'preserve-field-guide-fragments-v2.js' : 'preserve-field-guide-fragments-v2.js?v=handoff-worked-examples';
      const helpers = [...page.matchAll(/<script\b[^>]*>/g)].map(([tag]) => tag)
        .filter((tag) => tag.includes(`src="/zion-app-network/assets/${scriptName}"`));
      assert.equal(helpers.length, 1);
      assert.match(helpers[0], /\sdefer(?=\s|>)/);
      const sections = isFieldService ? ['service-intake', 'field-resources', 'service-workflow']
        : isMining ? ['sample-coverage']
        : isPeopleEnergy ? ['people-planning', 'energy-water']
        : isRealEstate ? ['property-resources']
        : isQuarterlyShowcase ? ['property', 'education', 'energy', 'space', 'platform', 'governance']
        : isStorage ? ['client-review', 'spare-readiness', 'execution-evidence']
        : isAnalytics ? ['metric-coverage']
        : isGovTech ? ['services', 'operations']
        : isLegal ? ['documents', 'review-status']
        : isFieldDoc ? ['report-handoff-example', 'pedido-titulo', 'timestamp-reconciliation-example', 'photo-restriction']
        : isFormBuilder ? ['request-to-completion', 'starting-point', 'tray-fit', 'return-intake']
        : isVoice ? ['transcript-review', 'voice-appointments', 'voice-appointment-conflict']
        : isSre ? ['controlled-change', 'incident-evidence']
        : isGreenEducation ? ['education', 'pilot-decision', 'energy']
        : isCalculatorPlanning ? ['planning-tools', 'more-planning']
        : isDatacenter ? datacenterSections : isEquipment ? equipmentSections : isPilot ? pilotSections : handoffSections;
      const available = new Set(sections);
      for (const id of available) {
        const targets = page.match(new RegExp(`<[a-z][^>]*\\sid="${id}"[^>]*>`, 'g')) || [];
        assert.equal(targets.length, 1, `unique target: ${id}`);
        assert.match(targets[0], /\stabindex="-1"(?=\s|>)/, `focusable target: ${id}`);
      }
      const makeLink = (href) => ({
        href,
        getAttribute(name) { assert.equal(name, 'href'); return this.href; },
        setAttribute(name, value) { assert.equal(name, 'href'); this.href = value; },
      });
      const links = original.map(makeLink);
      const decoys = [
        makeLink(`https://example.org/${file}`),
        makeLink('directory-en.html'),
        makeLink(`/other/${file}`),
        makeLink(`${file}?other=1`),
        makeLink(`${file}#existing`),
      ];
      const decoyHrefs = decoys.map((link) => link.href);
      const handlers = new Map();
      const origin = 'https://ziontechgroup.com';
      const window = {
        location: { hash: '#' + section, origin, href: `${origin}/zion-app-network/${directory}${file}#${section}` },
        addEventListener(name, fn) { handlers.set(name, fn); },
      };
      vm.runInNewContext(multiSectionGuideScript, {
        URL, window,
        document: {
          querySelector(sel) {
            assert.equal(sel, 'nav[data-field-guide-fragment]');
            return {
              getAttribute(name) { assert.equal(name, 'data-field-guide-fragment'); return section; },
              querySelectorAll(sel) { assert.equal(sel, 'a[lang][href]'); return [...links, ...decoys]; },
            };
          },
          getElementById(id) { return available.has(id) ? {} : null; },
        },
      });
      const getHrefs = () => links.map((link) => link.href);
      const anchored = original.map((href) => href + '#' + section);
      assert.deepEqual(getHrefs(), anchored);
      handlers.get('pageshow')();
      assert.deepEqual(getHrefs(), anchored);
      for (const hash of ['', '#main', unknown, '#' + section + '-extra', '#x%20y',
        ...(isFieldService ? ['#service-workflow-extra', '#%73ervice-workflow'] : [])]) {
        window.location.hash = hash;
        handlers.get('hashchange')();
        assert.deepEqual(getHrefs(), original);
      }
      window.location.hash = '#' + section;
      handlers.get('hashchange')();
      assert.deepEqual(getHrefs(), anchored);
      {
        for (const id of sections) {
          window.location.hash = '#' + id;
          handlers.get('hashchange')();
          handlers.get('pageshow')();
          assert.deepEqual(getHrefs(), original.map((href) => href + '#' + id));
        }
        const missing = isFieldService ? 'service-intake'
          : isMining ? 'sample-coverage'
          : isPeopleEnergy ? 'energy-water'
          : isRealEstate ? 'property-resources'
          : isQuarterlyShowcase ? 'governance'
          : isStorage ? 'spare-readiness'
          : isAnalytics ? 'metric-coverage'
          : isGovTech ? 'operations'
          : isLegal ? 'review-status'
          : isFieldDoc ? 'report-handoff-example'
          : isFormBuilder ? 'starting-point'
          : isVoice ? 'transcript-review'
          : isSre ? 'incident-evidence'
          : isGreenEducation ? 'pilot-decision'
          : isCalculatorPlanning ? 'more-planning'
          : isDatacenter ? 'po-site-mismatch-example' : isEquipment ? 'equipment-purchase-lot' : isPilot ? 'pilot-absolute-stop' : 'scope-change-message';
        const missingSections = isFieldService ? [missing, 'service-workflow']
          : isVoice ? [missing, ...sections.slice(1)]
          : isFieldDoc ? [missing, 'timestamp-reconciliation-example']
          : section === 'sample-handoff' ? [missing, 'replacement-serial-mismatch', 'rented-equipment-site-change']
          : isStorage ? [missing, 'execution-evidence']
          : isGreenEducation ? [missing, 'energy'] : isEquipment ? [missing, 'warranty-repair-cost-example', 'equipment-offer-comparison'] : [missing];
        for (const id of missingSections) {
          window.location.hash = '#' + id;
          available.delete(id);
          handlers.get('pageshow')();
          assert.deepEqual(getHrefs(), original);
          available.add(id);
        }
      }
      assert.deepEqual(decoys.map((link) => link.href), decoyHrefs);
    });
  }
}

for (const suffix of suffixes) {
  test(`Preserve the POS quantity example only on completion guides from ${suffix || 'English'}`, () => {
    const file = `field-service-completion-pack-2026${suffix}.html`;
    const page = fs.readFileSync(path.join(root, file), 'utf8');
    assert.ok(page.includes('src="/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=completion-departure"'));
    const nav = page.match(/<nav[^>]+data-field-guide-fragment="representative-test"[^>]*>(.*?)<\/nav>/s)[1];
    const original = [...nav.matchAll(/href="([^"]+)"/g)].map((match) => match[1]);
    assert.deepEqual(original, suffixes.map((s) => `field-service-completion-pack-2026${s}.html`));
    const sections = ['representative-test', 'partial-verification', 'departure-example-title', 'pos-dual-barcode-test'];
    const available = new Set(sections);
    for (const id of available) {
      const targets = page.match(new RegExp(`<[a-z][^>]*\\sid="${id}"[^>]*>`, 'g')) || [];
      assert.equal(targets.length, 1, `unique target: ${id}`);
      assert.match(targets[0], /\stabindex="-1"(?=\s|>)/, `focusable target: ${id}`);
    }
    const makeLink = (href) => ({
      href,
      getAttribute(name) { assert.equal(name, 'href'); return this.href; },
      setAttribute(name, value) { assert.equal(name, 'href'); this.href = value; },
    });
    const links = original.map(makeLink);
    const decoys = [
      makeLink(`https://example.org/${file}`),
      makeLink('directory-en.html'),
      makeLink(`/other/${file}`),
      makeLink(`${file}?other=1`),
      makeLink(`${file}#existing`),
    ];
    const decoyHrefs = decoys.map((link) => link.href);
    const handlers = new Map();
    const origin = 'https://ziontechgroup.com';
    const current = 'pos-dual-barcode-test';
    const window = {
      location: { hash: '#' + current, origin, href: `${origin}/zion-app-network/${file}#${current}` },
      addEventListener(name, fn) { handlers.set(name, fn); },
    };
    vm.runInNewContext(multiSectionGuideScript, {
      URL, window,
      document: {
        querySelector(sel) {
          assert.equal(sel, 'nav[data-field-guide-fragment]');
          return {
            getAttribute(name) { assert.equal(name, 'data-field-guide-fragment'); return 'representative-test'; },
            querySelectorAll(sel) { assert.equal(sel, 'a[lang][href]'); return [...links, ...decoys]; },
          };
        },
        getElementById(id) { return available.has(id) ? {} : null; },
      },
    });
    const getHrefs = () => links.map((link) => link.href);
    assert.deepEqual(getHrefs(), original.map((href) => href + '#' + current));
    handlers.get('pageshow')();
    assert.deepEqual(getHrefs(), original.map((href) => href + '#' + current));
    for (const hash of ['', '#report', '#scanner-incident-handoff', '#pos-dual-barcode-test-extra', '#%70os-dual-barcode-test']) {
      window.location.hash = hash;
      handlers.get('hashchange')();
      assert.deepEqual(getHrefs(), original);
    }
    for (const id of sections) {
      window.location.hash = '#' + id;
      handlers.get('hashchange')();
      handlers.get('pageshow')();
      assert.deepEqual(getHrefs(), original.map((href) => href + '#' + id));
    }
    available.delete(current);
    handlers.get('pageshow')();
    assert.deepEqual(getHrefs(), original);
    assert.deepEqual(decoys.map((link) => link.href), decoyHrefs);
  });
}

test('Does not handle an unapproved field guide section', () => {
  vm.runInNewContext(fieldGuideScript, {
    document: {
      querySelector() { return { getAttribute() { return 'main'; } }; },
      getElementById() { assert.fail('unexpected fragment lookup'); },
    },
    window: { addEventListener() { assert.fail('unexpected handler'); } },
  });
});

const returnGuideScript = fs.readFileSync(path.join(root, 'assets/preserve-return-guide-v2.js'), 'utf8');

for (const suffix of suffixes) {
  test(`Return guide language links retain only known sections from ${suffix || 'English'}`, () => {
    const page = fs.readFileSync(path.join(root, `asset-return-verification-guide${suffix}.html`), 'utf8');
    const nav = page.match(/<nav[^>]+data-preserve-return-guide[^>]*>(.*?)<\/nav>/s)[1];
    const original = [...nav.matchAll(/href="([^"]+)"/g)].map((match) => match[1]);
    assert.deepEqual(original, suffixes.map((s) => `/zion-app-network/asset-return-verification-guide${s}.html`));
    assert.ok(page.includes('src="/zion-app-network/assets/preserve-return-guide-v2.js"'));
    const validSections = new Set(['rental-kit', 'verify-return', 'split-custody']);
    assert.ok([...validSections].every((section) => page.includes(`id="${section}"`)));
    const makeLink = (href) => ({
      href,
      getAttribute() { return this.href; },
      setAttribute(name, value) { assert.equal(name, 'href'); this.href = value; },
    });
    const links = original.map(makeLink);
    const decoy = makeLink(original[0] + '?foreign=1');
    const handlers = new Map();
    const window = {
      location: { hash: '#rental-kit', search: '?private-example=1' },
      addEventListener(name, handler) { handlers.set(name, handler); },
    };
    vm.runInNewContext(returnGuideScript, {
      window,
      document: {
        querySelector(sel) {
          assert.equal(sel, 'nav[data-preserve-return-guide]');
          return { querySelectorAll() { return [...links, decoy]; } };
        },
        getElementById(id) { return validSections.has(id) ? {} : null; },
      },
    });
    const check = (hash) => {
      assert.deepEqual(links.map((link) => link.href), original.map((href) => href + hash));
      assert.equal(decoy.href, original[0] + '?foreign=1');
    };
    check('#rental-kit');
    window.location.hash = '#verify-return';
    handlers.get('hashchange')();
    check('#verify-return');
    handlers.get('pageshow')();
    check('#verify-return');
    validSections.delete('verify-return');
    handlers.get('pageshow')();
    check('');
    window.location.hash = '#split-custody';
    handlers.get('hashchange')();
    check('#split-custody');
    handlers.get('pageshow')();
    check('#split-custody');
    validSections.delete('split-custody');
    handlers.get('pageshow')();
    check('');
    for (const hash of ['', '#main', '#practice', '#rental-kit-other', '#split-custody-extra', '#%72ental-kit']) {
      window.location.hash = hash;
      handlers.get('hashchange')();
      check('');
    }
  });
}

test('Return guide enhancement exits without touching non-opted-in pages', () => {
  vm.runInNewContext(returnGuideScript, {
    document: { querySelector() { return null; } },
    window: { addEventListener() { assert.fail('unexpected handler'); } },
  });
});


const readerScript = fs.readFileSync(path.join(root, 'assets/preserve-reader-sections-v1.js'), 'utf8');
const readerLayout = fs.readFileSync(path.join(root, '_layouts/collection_reader.html'), 'utf8');
const readerLocales = ['en', 'pt', 'es', 'fr', 'de'];
const readerSlug = 'batch48-sept26.html';
const readerHref = (locale) => '/zion-app-network/read/' + locale + '/' + readerSlug;

for (const locale of readerLocales) {
  test(`Reader ${locale} preserves example and project sections only`, () => {
    const page = fs.readFileSync(path.join(root, 'read', locale, readerSlug), 'utf8');
    assert.ok(page.includes(`layout: collection_reader\nlocale: ${locale}\nentry_key: batch48-sept26`));
    assert.ok(readerLayout.includes('src="{{ base }}assets/preserve-reader-sections-v1.js?v=scroll-section-1"'));
    const nav = readerLayout.split(' data-preserve-reader-sections', 2)[1].split('</nav>', 1)[0];
    assert.ok(nav.includes('href="{{ base }}read/{{ c }}/{{ row.id }}.html"'));
    assert.ok(readerLayout.includes('<link rel="canonical" href="{{ url }}">'));
    const valid = new Set(['example', 'projects']);
    for (const id of valid) assert.ok(readerLayout.includes(`id="${id}" tabindex="-1"`));
    const makeLink = (href) => ({
      href,
      getAttribute(name) { assert.equal(name, 'href'); return this.href; },
      setAttribute(name, next) { assert.equal(name, 'href'); this.href = next; },
    });
    const links = readerLocales.map((code) => makeLink(readerHref(code)));
    const extras = [
      makeLink('https://example.org' + readerHref('en')),
      makeLink(readerHref('fr') + '?other=1'),
      makeLink(readerHref('es') + '#existing'),
      makeLink('/zion-app-network/read/pt/batch51-sept26.html'),
    ];
    const untouched = extras.map((link) => link.href);
    const handlers = new Map();
    const window = {
      location: { hash: '#example', pathname: readerHref(locale), search: '?private=1' },
      addEventListener(name, fn) { handlers.set(name, fn); },
    };
    vm.runInNewContext(readerScript, {
      window,
      document: {
        querySelector(query) {
          assert.equal(query, 'nav[data-preserve-reader-sections]');
          return { querySelectorAll(query) {
            assert.equal(query, 'a[hreflang][href]');
            return [...links, ...extras];
          } };
        },
        getElementById(id) { return valid.has(id) ? {} : null; },
      },
    });
    const check = (expected) => {
      assert.deepEqual(links.map((link) => link.href), readerLocales.map((code) => readerHref(code) + expected));
      assert.deepEqual(extras.map((link) => link.href), untouched);
    };
    check('#example');
    handlers.get('pageshow')();
    check('#example');
    window.location.hash = '#projects';
    handlers.get('hashchange')();
    check('#projects');
    valid.delete('projects');
    handlers.get('pageshow')();
    check('');
    for (const hash of ['', '#main', '#example-title', '#%65xample', '#projects-more']) {
      window.location.hash = hash;
      handlers.get('hashchange')();
      check('');
    }
  });
}

test('Reader enhancement exits without touching unrelated routes', () => {
  vm.runInNewContext(readerScript, {
    document: { querySelector() { return {}; } },
    window: { location: { pathname: '/pt/discovery/' }, addEventListener() { assert.fail('unexpected handler'); } },
  });
});

const catalogCollectionsScript = fs.readFileSync(path.join(root, 'assets/preserve-catalog-resource-path.js'), 'utf8');
const catalogCodes = ['en', 'pt', 'es', 'fr', 'de'];
const catalogLangs = ['en', 'pt-BR', 'es', 'fr', 'de'];
const catalogHrefs = suffixes.map((suffix) => `/zion-app-network/catalog-navigation${suffix}.html`);

for (const [index, code] of catalogCodes.entries()) {
  test(`Preserve the translated collections and existing catalog sections from ${catalogLangs[index]}`, () => {
    const page = fs.readFileSync(path.join(root, catalogHrefs[index].split('/').pop()), 'utf8');
    assert.match(page, /<script defer src="\/zion-app-network\/assets\/preserve-catalog-resource-path\.js\?v=translated-collections"><\/script>/);
    const [, nav] = page.match(/<nav\s[^>]*data-preserve-catalog-resource-path[^>]*>(.*?)<\/nav>/s);
    const entries = [...nav.matchAll(/<a href="([^"]+)" lang="[^"]+" hreflang="([^"]+)"/g)];
    assert.deepEqual(entries.map((entry) => entry.slice(1)), catalogHrefs.map((href, i) => [href, catalogLangs[i]]));
    const makeLink = (href, hreflang) => ({
      href, hreflang,
      getAttribute(name) { assert.equal(name, 'href'); return this.href; },
      setAttribute(name, value) { assert.equal(name, 'href'); this.href = value; },
    });
    const links = entries.map((entry) => makeLink(entry[1], entry[2]));
    const unrelated = makeLink('/elsewhere/catalog-navigation.html', 'en');
    const name = `translated-collections-${code}`;
    const sections = [...page.matchAll(new RegExp(`<section[^>]*\\sid="${name}"[^>]*>`, 'g'))];
    assert.equal(sections.length, 1);
    assert.match(sections[0][0], /\stabindex="-1"(?=\s|>)/);
    const prefixes = ['start-here', 'resource-path', 'field-ticket', 'operational-planning', 'translated-collections'];
    const available = new Set(prefixes.map((prefix) => `${prefix}-${code}`));
    const location = new URL(`https://ziontechgroup.com${catalogHrefs[index]}#${name}`);
    const handlers = new Map();
    vm.runInNewContext(catalogCollectionsScript, {
      URL,
      window: { location, addEventListener(event, handler) { handlers.set(event, handler); } },
      document: {
        getElementById(id) { return available.has(id) ? {} : null; },
        querySelector(selector) {
          assert.equal(selector, 'nav[data-preserve-catalog-resource-path]');
          return { querySelectorAll(query) {
            assert.equal(query, 'a[hreflang][href]');
            return [...links, unrelated];
          } };
        },
      },
    });
    const hrefs = () => links.map((link) => link.href);
    const localized = (prefix) => catalogHrefs.map((href, i) => `${href}#${prefix}-${catalogCodes[i]}`);
    assert.deepEqual(hrefs(), localized('translated-collections'));
    for (const prefix of prefixes) {
      location.hash = `${prefix}-${code}`;
      handlers.get('hashchange')();
      handlers.get('pageshow')();
      assert.deepEqual(hrefs(), localized(prefix));
    }
    const wrongCode = catalogCodes[(index + 1) % catalogCodes.length];
    for (const hash of ['', 'practice', 'translated-collections-unlisted', `translated-collections-${wrongCode}`]) {
      location.hash = hash;
      handlers.get('hashchange')();
      assert.deepEqual(hrefs(), catalogHrefs);
    }
    available.delete(name);
    location.hash = name;
    handlers.get('pageshow')();
    assert.deepEqual(hrefs(), catalogHrefs);
    assert.equal(unrelated.href, '/elsewhere/catalog-navigation.html');
  });
}


// Cross-family navigation must stay local to each language, including PT suffixes.
const analyticsShowcasePairs = [
  [
    "en",
    "app-network-consolidated-2026-10-23.html",
    "app-network-ai-data-analytics-2026.html",
    "AI, data and analytics guide",
    "Consolidated App Network showcase"
  ],
  [
    "pt-BR",
    "app-network-consolidated-2026-10-23-pt-br.html",
    "app-network-ai-data-analytics-2026-pt.html",
    "Guia de IA, dados e análise",
    "Vitrine consolidada da rede de apps"
  ],
  [
    "es",
    "app-network-consolidated-2026-10-23-es.html",
    "app-network-ai-data-analytics-2026-es.html",
    "Guía de IA, datos y análisis",
    "Muestra consolidada de la red de apps"
  ],
  [
    "fr",
    "app-network-consolidated-2026-10-23-fr.html",
    "app-network-ai-data-analytics-2026-fr.html",
    "Guide IA, données et analytique",
    "Vitrine consolidée du réseau d’apps"
  ],
  [
    "de",
    "app-network-consolidated-2026-10-23-de.html",
    "app-network-ai-data-analytics-2026-de.html",
    "Leitfaden KI, Daten und Analytik",
    "Konsolidierte Übersicht des App-Netzwerks"
  ]
];
for (const [lang, showcase, analytics, analyticsLabel, showcaseLabel] of analyticsShowcasePairs) {
  test(`Reciprocal analytics and consolidated showcase links in ${lang}`, () => {
    const links = [[showcase, analytics, analyticsLabel], [analytics, showcase, showcaseLabel]];
    for (const [source, target, label] of links) {
      const page = fs.readFileSync(path.join(root, source), 'utf8');
      const destination = fs.readFileSync(path.join(root, target), 'utf8');
      assert.ok(page.includes(`<html lang="${lang}">`));
      assert.ok(destination.includes(`<html lang="${lang}">`));
      const canonical = 'https://ziontechgroup.com/zion-app-network/' + target;
      assert.ok(destination.includes(`<link rel="canonical" href="${canonical}"`));
      const anchor = `<a href="${target}" hreflang="${lang}">${label}</a>`;
      assert.equal(page.split(anchor).length - 1, 1);
      const family = target.startsWith('app-network-consolidated-')
        ? 'app-network-consolidated-2026-10-23' : 'app-network-ai-data-analytics-2026';
      const actual = [...page.matchAll(/<a\b[^>]*href="([^"]+)"[^>]*>/g)]
        .map((m) => m[1]).filter((href) => href.includes(family));
      assert.deepEqual(actual, [target]);
    }
  });
}


// A provider's acceptance is not a guarantee of recipient inbox delivery.
const discoveryDeliveryCopy = [
  [
    "en",
    "app-network-consolidated-2026-10-23.html",
    "Instant dual delivery: results to you and to commercial@ziontechgroup.com",
    "Request a report copy by email for you and commercial@ziontechgroup.com; provider acceptance does not confirm inbox delivery."
  ],
  [
    "pt-BR",
    "app-network-consolidated-2026-10-23-pt-br.html",
    null,
    "Você pode copiar ou baixar o relatório. O envio por e-mail para o endereço informado e para commercial@ziontechgroup.com é solicitado ao provedor. A página informa a aceitação da solicitação ou oferece uma alternativa manual; aceitação não confirma recebimento nas caixas de entrada."
  ],
  [
    "es",
    "app-network-consolidated-2026-10-23-es.html",
    "Entrega doble instantánea: para ti y commercial@ziontechgroup.com",
    "Solicita una copia del informe por correo electrónico para ti y commercial@ziontechgroup.com; la aceptación del proveedor no confirma la recepción en las bandejas de entrada."
  ],
  [
    "fr",
    "app-network-consolidated-2026-10-23-fr.html",
    "Double envoi instantané : résultats pour vous et pour commercial@ziontechgroup.com",
    "Demandez une copie du rapport par e-mail pour vous et commercial@ziontechgroup.com ; l’acceptation par le fournisseur ne confirme pas la réception dans les boîtes de réception."
  ],
  [
    "de",
    "app-network-consolidated-2026-10-23-de.html",
    "Sofortige Doppelzustellung: Ergebnisse an Sie und an commercial@ziontechgroup.com",
    "Fordern Sie eine Berichtskopie per E-Mail für sich und commercial@ziontechgroup.com an; die Annahme durch den Anbieter bestätigt nicht den Eingang in den Postfächern."
  ]
];
for (const [lang, showcase, obsolete, copy] of discoveryDeliveryCopy) {
  test(`Discovery delivery wording in ${lang}`, () => {
    const page = fs.readFileSync(path.join(root, showcase), 'utf8');
    assert.ok(page.includes(`<html lang="${lang}">`));
    assert.equal(page.split(copy).length - 1, 1);
    if (obsolete) {
      assert.ok(page.includes(`<li>${copy}</li>`));
      assert.ok(!page.includes(obsolete));
    }
    assert.ok(page.includes('commercial@ziontechgroup.com'));
  });
}
