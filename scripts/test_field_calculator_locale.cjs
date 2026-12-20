const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { test } = require('node:test');
const { runInNewContext } = require('node:vm');

const source = readFileSync(join(__dirname, '../assets/field-calculators.js'), 'utf8');
const locales = ['en', 'pt', 'es', 'fr', 'de'];

function boot({ model = 'batch73-oct03', hash = '', returns = true } = {}) {
  const sections = new Set(['calculator', 'tools', ...(returns ? ['returns'] : [])]);
  const paths = locales.map(locale =>
    '/zion-app-network/app-network-' + model + (locale === 'en' ? '' : '-' + locale) + '.html'
  );
  const links = paths.map(path => ({
    href: path,
    getAttribute(name) { assert.equal(name, 'href'); return this.href; },
    setAttribute(name, value) { assert.equal(name, 'href'); this.href = value; },
  }));
  const events = {};
  const window = {
    location: { hash, search: '?preview=not-for-forwarding' },
    addEventListener(name, callback) { events[name] = callback; },
  };
  const document = {
    getElementById(id) { return sections.has(id) ? {} : null; },
    querySelectorAll(selector) {
      if (selector === 'nav.languages a[hreflang]') return links;
      assert.equal(selector, '[data-calculator]');
      return [];
    },
  };
  runInNewContext(source, { window, document });
  return {
    expect(suffix) { assert.deepEqual(links.map(link => link.href), paths.map(path => path + suffix)); },
    fire(event, nextHash) { window.location.hash = nextHash; events[event](); },
  };
}

test('preserves the section from an initial deep link in every language', () => {
  for (const hash of ['#calculator', '#returns', '#tools']) boot({ hash }).expect(hash);
});

test('follows internal section changes and restores the fragment after page restoration', () => {
  const page = boot({ hash: '#calculator' });
  page.fire('hashchange', '#returns');
  page.expect('#returns');
  page.fire('pageshow', '#tools');
  page.expect('#tools');
  page.fire('hashchange', '');
  page.expect('');
});

test('does not forward query strings, unknown fragments, or unavailable sections', () => {
  for (const hash of ['#returns', '#missing', '#main', '#%72eturns', '']) {
    boot({ model: 'batch55-sept27', hash, returns: false }).expect('');
  }
});
