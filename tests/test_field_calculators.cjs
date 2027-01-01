const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');
const root = path.join(__dirname, '..');
const script = fs.readFileSync(path.join(root, 'assets/field-calculators.js'), 'utf8');
const pages = require('../_data/collection_index.json').filter(r => r.calculator);
const copy = require('../_data/field_calculators.json');
const projectMap = require('../_data/project_map.json');
const onboarding = projectMap['vendor-onboarding-copilot'].standalone;
const procurement = projectMap['ai-procurement-copilot'].standalone;
const guide = require('../_data/guide-ui.json');
const procurementPaths = {
  en: '/ai-procurement-copilot/#scope-example',
  pt: '/ai-procurement-copilot/index-pt-br.html#scope-example',
  es: '/ai-procurement-copilot/index-es.html#scope-example',
  fr: '/ai-procurement-copilot/index-fr.html#scope-example',
  de: '/ai-procurement-copilot/index-de.html#scope-example',
};
const onboardingPaths = {
  en: '/vendor-onboarding-copilot/#onboarding-example',
  pt: '/vendor-onboarding-copilot/index-pt-br.html#onboarding-example',
  es: '/vendor-onboarding-copilot/index-es.html#onboarding-example',
  fr: '/vendor-onboarding-copilot/index-fr.html#onboarding-example',
  de: '/vendor-onboarding-copilot/index-de.html#onboarding-example',
};
const escapeHtml = value => value.replace(/[&<>"']/g, c => ({
  '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#x27;',
})[c]);
const canonicalSlug = item => (item.en || item.base).url.replace(/\/$/, '').split('/').pop().replace(/\.html$/, '');
const destination = (item, id, code) => {
  const slug = canonicalSlug(item);
  if (id === 'delay' && slug === 'vendor-onboarding-copilot') return onboarding[code];
  if ((id === 'stock' || id === 'returns') && slug === 'ai-procurement-copilot') return procurement[code];
  return item[code] || item.base;
};

const fixtures = {
  delay: [[120, 40, 60, 20], 'zero', 120, 0, [120, 0, 0, 20]],
  team: [[3, 8, 2], 'positive', 6, 3, [1, 2, 3]],
  stock: [[3, 4, 4, 17], 'positive', 16, 1, [3, 366, 1, 20]],
  returns: [[10, 8, 1], 'negative', 9, 1, [0, 0, 100000]],
  line: [[500, 475], 'positive', 95, 25, [500, 501]],
};
assert.equal(pages.length, 4);
const stock = pages.find(p => p.calculator === 'stock');
const returns = require('../_data/return_check.json');
for (const page of [...pages, { ...stock, calculator: 'returns' }]) {
  const id = page.calculator;
  for (const [code, text] of Object.entries(copy)) {
    test(id + ' calculator in ' + code, () => {
      const file = page.file.replace('.html', (code === 'en' ? '' : '-' + code) + '.html');
      const source = fs.readFileSync(path.join(root, file), 'utf8');
      assert.ok(source.includes('data-calculator="' + id + '"'));
      assert.equal((source.match(/rel="alternate"/g) || []).length, 6);
      assert.ok(source.includes('assets/field-calculators.js'));
      for (const item of page.projects) {
        assert.ok(source.includes('href="' + destination(item, id, code).url + '"'));
      }
      if (id === 'delay') {
        const expectedLang = code === 'pt' ? 'pt-BR' : code;
        assert.equal(onboarding[code].url, onboardingPaths[code]);
        assert.equal(onboarding[code].lang, expectedLang);
        const tools = source.split('id="tools"')[1].split('</section>')[0];
        const cards = [...tools.matchAll(/<li><p>(.*?)<\/p><div class="card-links"><a href="([^"]+)" hreflang="([^"]+)">(.*?)<\/a><small>(.*?)<\/small><\/div><\/li>/g)]
          .map(([, prompt, href, lang, label, badge]) => [prompt, href, lang, label, badge]);
        const expectedCards = page.projects.map(item => {
          const dest = destination(item, id, code);
          return [escapeHtml(text.projects[canonicalSlug(item)]), dest.url, dest.lang,
            escapeHtml(dest.name), dest.lang.split('-')[0].toUpperCase()];
        });
        assert.deepEqual(cards, expectedCards);
        assert.equal(cards.filter(card => card[1] === onboardingPaths[code]).length, 1);
        assert.ok(!tools.includes('href="/vendor-onboarding-copilot/"'));
      }
      if (id === 'stock' || id === 'returns') {
        const expectedLang = code === 'pt' ? 'pt-BR' : code;
        assert.equal(procurement[code].url, procurementPaths[code]);
        assert.equal(procurement[code].lang, expectedLang);
        const tools = source.split('id="tools"')[1].split('</section>')[0];
        const cards = [...tools.matchAll(/<li><p>(.*?)<\/p><div class="card-links"><a href="([^"]+)" hreflang="([^"]+)">(.*?)<\/a><small>(.*?)<\/small><a href="([^"]+)" hreflang="en">(.*?)<\/a><\/div><\/li>/g)]
          .map(([, prompt, href, lang, label, badge, sourceHref, sourceLabel]) =>
            [prompt, href, lang, label, badge, sourceHref, sourceLabel]);
        const expectedCards = page.projects.map(item => {
          const slug = canonicalSlug(item);
          const dest = destination(item, id, code);
          return [escapeHtml(text.projects[slug]), dest.url, dest.lang, escapeHtml(dest.name),
            dest.lang.split('-')[0].toUpperCase(), 'https://github.com/Zion-support/' + slug,
            escapeHtml(guide[code].source)];
        });
        assert.deepEqual(cards, expectedCards);
        assert.equal(cards.filter(card => card[1] === procurementPaths[code]).length, 1);
        assert.ok(!tools.includes('href="/ai-procurement-copilot/"'));
      }
      const section = source.split('data-calculator="' + id + '"')[1].split('</section>')[0];
      const fields = [...section.matchAll(/min="(\d+)" max="(\d+)" step="1" value="(\d+)"/g)]
        .map(([, min, max, value]) => ({
          value, defaultValue: value, setAttribute() {}, focus() {},
          get valueAsNumber() { return +this.value; },
          get validity() { return { valid: this.value !== '' && +this.value >= +min && +this.value <= +max }; },
        }));
      const events = {};
      const listen = (name, fn) => { (events[name] ||= []).push(fn); };
      const fire = name => events[name].forEach(fn => fn());
      const result = { strong: {}, span: {} };
      const output = { dataset: { ...(id === 'returns' ? returns[code] : text[id]) }, querySelector: tag => result[tag] };
      const box = {
        dataset: { calculator: id }, hidden: true, addEventListener: listen,
        querySelectorAll: () => fields, querySelector: tag => tag === 'output' ? output : { addEventListener: listen },
      };
      const lang = source.match(/<html lang="([^"]+)"/)[1];
      const nav = source.match(/<nav class="wrap languages"[^>]*>(.*?)<\/nav>/s)[1];
      const links = [...nav.matchAll(/<a href="([^"]+)"[^>]*hreflang="[^"]+"/g)]
        .map(([, href]) => ({
          href,
          getAttribute(name) { assert.equal(name, 'href'); return this.href; },
          setAttribute(name, value) { assert.equal(name, 'href'); this.href = value; },
        }));
      assert.equal(links.length, 5);
      const originalLinks = links.map(link => link.href);
      const sectionIds = new Set([...source.matchAll(/<section[^>]+id="([^"]+)"/g)].map(([, sectionId]) => sectionId));
      const window = { location: { hash: id === 'returns' ? '#returns' : '#calculator' }, addEventListener: listen };
      vm.runInNewContext(script, {
        document: {
          querySelectorAll(selector) {
            if (selector === 'nav.languages a[hreflang]') return links;
            assert.equal(selector, '[data-calculator]');
            return [box];
          },
          getElementById(sectionId) { return sectionIds.has(sectionId) ? {} : null; },
          documentElement: { lang },
        },
        window,
      });
      assert.deepEqual(links.map(link => link.href), originalLinks.map(href => href + window.location.hash));
      window.location.hash = '#tools';
      fire('pageshow');
      assert.deepEqual(links.map(link => link.href), originalLinks.map(href => href + '#tools'));
      window.location.hash = '#unknown';
      fire('hashchange');
      assert.deepEqual(links.map(link => link.href), originalLinks);
      const initial = result.strong.textContent;
      assert.equal(box.hidden, false);
      const [values, state, metric, difference, bad] = fixtures[id];
      assert.equal(fields.length, values.length);
      const enter = numbers => {
        numbers.forEach((n, i) => { fields[i].value = String(n); });
        fire('input');
      };
      enter(values);
      assert.equal(output.dataset.state, state);
      assert.ok(result.strong.textContent.includes(String(metric)));
      assert.equal(result.span.textContent, (id === 'returns' ? returns[code] : text[id])[state].replace('{d}', difference));
      if (id === 'returns') {
        enter([10,8,2]);
        assert.equal(output.dataset.state, 'zero');
        enter([10,8,3]);
        assert.equal(output.dataset.state, 'positive');
        enter([0,0,0]);
        assert.equal(output.dataset.state, 'zero');
      }
      for (const numbers of [bad, [''], [-1], [1.5]]) {
        enter(numbers);
        assert.equal(output.dataset.state, 'error');
        assert.equal(result.span.textContent, '');
        fire('click');
        assert.equal(result.strong.textContent, initial);
      }
    });
  }
}
