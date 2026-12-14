const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');
const root = path.join(__dirname, '..');
const script = fs.readFileSync(path.join(root, 'assets/field-calculators.js'), 'utf8');
const pages = require('../_data/collection_index.json').filter(r => r.calculator);
const copy = require('../_data/field_calculators.json');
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
        assert.ok(source.includes('href="' + (item[code] || item.base).url + '"'));
      }
      const section = source.split('data-calculator="' + id + '"')[1].split('</section>')[0];
      const fields = [...section.matchAll(/min="(\d+)" max="(\d+)" step="1" value="(\d+)"/g)]
        .map(([, min, max, value]) => ({
          value, defaultValue: value, setAttribute() {}, focus() {},
          get valueAsNumber() { return +this.value; },
          get validity() { return { valid: this.value !== '' && +this.value >= +min && +this.value <= +max }; },
        }));
      const events = {};
      const listen = (name, fn) => { events[name] = fn; };
      const result = { strong: {}, span: {} };
      const output = { dataset: { ...(id === 'returns' ? returns[code] : text[id]) }, querySelector: tag => result[tag] };
      const box = {
        dataset: { calculator: id }, hidden: true, addEventListener: listen,
        querySelectorAll: () => fields, querySelector: tag => tag === 'output' ? output : { addEventListener: listen },
      };
      vm.runInNewContext(script, {
        document: { querySelectorAll: () => [box], documentElement: { lang: code } },
        window: { addEventListener: listen },
      });
      const initial = result.strong.textContent;
      assert.equal(box.hidden, false);
      const [values, state, metric, difference, bad] = fixtures[id];
      assert.equal(fields.length, values.length);
      const enter = numbers => {
        numbers.forEach((n, i) => { fields[i].value = String(n); });
        events.input();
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
        events.click();
        assert.equal(result.strong.textContent, initial);
      }
    });
  }
}
