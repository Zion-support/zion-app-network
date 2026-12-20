'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const script = fs.readFileSync(path.join(__dirname, '../assets/project-finder.js'), 'utf8');
const locales = { en: 'en', pt: 'pt-BR', es: 'es', fr: 'fr', de: 'de' };
const prefix = 'https://ziontechgroup.com/zion-app-network/';
const cardAnchor = '#p-ai-inventory-forecaster';
function finder(locale, { query = '', hash = cardAnchor } = {}) {
  const location = new URL(prefix + 'projects-' + locale + '.html' + query + hash);
  const history = { state: {}, replaceState(_, title, url) { location.href = new URL(url, location.href).href; } };
  const languageLinks = Object.keys(locales).map(code => new URL(prefix + 'projects-' + code + '.html'));
  const events = new Map(), windowEvents = new Map();
  let scrolled = 0, focusCalls = 0, searchFocusCalls = 0, summaryFocusCalls = 0;
  const term = { value: '', focus() { focusCalls++; } };
  const controls = Object.fromEntries(['local', 'samples', 'labs', 'briefs'].map(id => [id, { id, checked: false }]));
  const reset = { addEventListener(name, fn) { events.set('reset:' + name, fn); } };
  const output = { dataset: { label: 'Projects', none: 'None' } };
  const form = {
    id: 'search',
    matches(sel) { return sel.split(',').map(v => v.trim()).includes('#search'); },
    querySelector(sel) {
      if (sel === '#find') return term;
      if (sel === 'button') return reset;
      if (sel === 'output') return output;
      return controls[sel.slice(1)];
    },
    scrollIntoView() { scrolled++; },
    focus(options) {
      assert.equal(options.preventScroll, true);
      searchFocusCalls++;
    },
    addEventListener(name, fn) { events.set(name, fn); },
  };
  const originLink = { href: 'https://ziontechgroup.com/', hash: '' };
  function makeCard(id, { example = false, scenario = false, guide = false } = {}) {
    return {
      id: 'p-' + id,
      hidden: false,
      matches(sel) { return sel.includes('#projects article'); },
      scrollIntoView() { scrolled++; },
      querySelectorAll() { return []; },
      querySelector(sel) {
        if (sel === 'h2 a') return { hreflang: locales[locale], pathname: guide ? '/zion-app-network/brief/' + id : '/other/' + id };
        if (sel === '.sample') return example;
        if (sel === '.scenario') return scenario;
        return { ...originLink };
      },
    };
  }
  const cards = [
    makeCard('ai-inventory-forecaster', { example: true, scenario: true }),
    makeCard('newsletter-growth-copilot', { example: true, scenario: true }),
    makeCard('audit-guide', { example: true, guide: true }),
  ];
  const help = { open: false };
  const summary = {
    id: 'case-3',
    hidden: false,
    matches(sel) { return sel === '.finder-head summary[id^="case-"]'; },
    closest(sel) { assert.equal(sel, 'details'); return help; },
    focus(options) {
      assert.equal(options.preventScroll, true);
      assert.equal(help.open, true);
      summaryFocusCalls++;
    },
    scrollIntoView() { scrolled++; },
  };
  const document = {
    documentElement: { lang: locales[locale] },
    getElementById(id) { return [form, ...cards, summary].find(card => card.id === id); },
    querySelector(sel) { return sel === '#search' ? form : { addEventListener(name, fn) { events.set('back:' + name, fn); } }; },
    querySelectorAll(sel) { return sel === '#projects article' ? cards : languageLinks; },
  };
  const window = { addEventListener(name, fn) { windowEvents.set(name, fn); } };
  vm.runInNewContext(script, { document, window, URL, URLSearchParams, location, history });
  return { location, languageLinks, cards, controls, term, output, help,
    input(target) { events.get('input')({ target }); },
    reset() { events.get('reset:click')(); },
    back(modifiers = {}) {
      let prevented = false;
      events.get('back:click')({...modifiers, preventDefault() { prevented = true; }});
      return prevented;
    },
    historyShow() { windowEvents.get('pageshow')(); },
    navigateHash(hash) { location.hash = hash; windowEvents.get('hashchange')(); },
    scrolled: () => scrolled,
    focusCalls: () => focusCalls,
    searchFocusCalls: () => searchFocusCalls,
    summaryFocusCalls: () => summaryFocusCalls,
  };
}

for (const locale of Object.keys(locales)) {
  test(`filtering a shared card updates every language link without moving focus (${locale})`, () => {
    const p = finder(locale, { query: '?labs=1' });
    assert.equal(p.location.hash, cardAnchor);
    const scrolled = p.scrolled();
    p.term.value = 'inventory';
    p.input(p.term);
    assert.equal(p.location.hash, cardAnchor);
    assert.equal(p.scrolled(), scrolled);
    p.term.value = 'newsletter';
    p.input(p.term);
    assert.deepEqual(p.cards.filter(c => !c.hidden).map(c => c.id), ['p-newsletter-growth-copilot']);
    assert.equal(p.location.hash, '');
    assert.equal(p.location.search, '?labs=1');
    assert.ok(p.languageLinks.every(a => a.hash === '' && a.search === '?labs=1'));
    assert.equal(p.scrolled(), scrolled);
    assert.equal(p.focusCalls(), 0);
    assert.match(p.output.textContent, /1 \/ 3$/);
  });
}

test('checkbox changes reconcile hidden cards; reset keeps clean locale links', () => {
  const p = finder('pt');
  p.controls.briefs.checked = true;
  p.input(p.controls.briefs);
  assert.equal(p.location.hash, '');
  assert.equal(p.location.search, '?briefs=1');
  assert.ok(p.languageLinks.every(a => a.hash === '' && a.search === '?briefs=1'));
  p.reset();
  assert.equal(p.location.search, '');
  assert.ok(p.languageLinks.every(a => !a.hash && !a.search));
  assert.equal(p.focusCalls(), 1);
});

test('real fragment navigation still scrolls and opens shared examples', () => {
  const p = finder('es');
  const before = p.scrolled();
  p.navigateHash('#case-3');
  assert.equal(p.help.open, true);
  assert.ok(p.scrolled() > before);
  assert.ok(p.languageLinks.every(a => a.hash === '#case-3'));
  assert.equal(p.summaryFocusCalls(), 1);
  assert.equal(p.focusCalls(), 0);
  p.historyShow();
  assert.ok(p.languageLinks.every(a => a.hash === '#case-3'));
  assert.equal(p.summaryFocusCalls(), 1);
  p.term.value = 'inventory';
  p.input(p.term);
  assert.equal(p.summaryFocusCalls(), 1);
});

test('the homepage search fragment survives across all locales without sharing the search term', () => {
  for (const locale of Object.keys(locales)) {
    const p = finder(locale, { query: '?labs=1', hash: '#search' });
    assert.equal(p.searchFocusCalls(), 1);
    assert.ok(p.languageLinks.every(a => a.hash === '#search' && a.search === '?labs=1'));
    assert.ok(p.scrolled() > 0);
    const before = p.scrolled();
    p.term.value = 'inventory';
    p.input(p.term);
    assert.ok(p.languageLinks.every(a => a.hash === '#search' && a.search === '?labs=1'));
    assert.equal(p.scrolled(), before);
    assert.equal(p.focusCalls(), 0);
    assert.equal(p.searchFocusCalls(), 1);
    p.navigateHash('#unrecognized');
    assert.ok(p.languageLinks.every(a => a.hash === ''));
  }
});

test('returning from a result keeps the search landmark and only public filters in every locale', () => {
  for (const locale of Object.keys(locales)) {
    const p = finder(locale, {query: '?labs=1'});
    p.term.value = 'inventory';
    p.input(p.term);
    const before = p.scrolled();
    assert.equal(p.back({ctrlKey: true}), false);
    assert.equal(p.location.hash, cardAnchor);
    assert.equal(p.scrolled(), before);
    assert.equal(p.back(), true);
    assert.equal(p.location.hash, '#search');
    assert.equal(p.location.search, '?labs=1');
    assert.equal(p.term.value, 'inventory');
    assert.equal(p.searchFocusCalls(), 1);
    assert.equal(p.focusCalls(), 0);
    assert.ok(p.languageLinks.every(a => a.hash === '#search' && a.search === '?labs=1'));
  }
});
