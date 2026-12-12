'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = path.join(__dirname, '..');
const script = fs.readFileSync(path.join(root, 'assets/preserve-planning-paths.js'), 'utf8');
const suffixes = ['', '-pt-br', '-es', '-fr', '-de'];

for (const suffix of suffixes) {
  test(`Preserve the two supported guide sections from ${suffix || 'English'}`, () => {
    const page = fs.readFileSync(path.join(root, `app/network-industry-planning${suffix}.html`), 'utf8');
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
    const available = new Set(['planning-paths', 'browse-collections']);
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
    for (const hash of ['#practice', '#planning-paths-extra', '#browse-collections-extra', '#x%20y', '']) {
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
