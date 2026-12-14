const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const root = path.join(__dirname, '..');
const data = require('../_data/network-home.json');
const script = fs.readFileSync(path.join(root, 'assets/visit-window.js'), 'utf8');
for (const { code, file } of data.languages) {
  test('Visit window in ' + code, () => {
    const page = fs.readFileSync(path.join(root, file), 'utf8');
    const copy = data.locales[code].visit;
    const fields = [...page.matchAll(/<input id="visit-\w+"[^>]*min="(\d+)" max="(\d+)" step="1" value="(\d+)"/g)]
      .map(([, min, max, value]) => ({
        value, defaultValue: value, setAttribute() {},
        get valueAsNumber() { return Number(this.value); },
        get validity() {
          const n = this.valueAsNumber;
          return { valid: this.value !== '' && Number.isInteger(n) && n >= +min && n <= +max };
        },
      }));
    assert.equal(fields.length, 5);
    const events = {};
    const listen = (key, cb) => { events[key] = cb; };
    const result = { strong: {}, span: {} };
    const elements = {
      output: { dataset: { ...copy }, querySelector: tag => result[tag] },
      progress: {}, button: { addEventListener: listen }, '.visit-example': {},
      '.visit-controls': { hidden: true, addEventListener: listen,
        querySelectorAll: () => fields, querySelector: tag => elements[tag] },
    };
    const section = { id: 'visit-window', closest: () => section, querySelector: tag => elements[tag] };
    const links = [{}];
    vm.runInNewContext(script, {
      document: { getElementById: id => id === section.id ? section : null, querySelectorAll: () => links },
      location: { hash: '#visit-window' }, window: { addEventListener: listen },
    });
    assert.equal(links[0].hash, section.id);
    assert.equal(result.strong.textContent, copy.spare.replace('{n}', 10));
    assert.equal(elements.progress.value, 110);
    // FS-24 keeps the same scope and adds 15 minutes for a second scan.
    fields[3].value = '30';
    events.input();
    assert.equal(result.strong.textContent, copy.over.replace('{n}', 5));
    assert.equal(result.span.textContent, copy.total.replace('{total}', 125).replace('{window}', 120));
    events.click();
    assert.equal(fields[3].value, '15');
    const prefix = '/' + code;
    const scenario = page.split('<aside class="visit-case"')[1].split('</aside>')[0];
    assert.match(scenario, /FS-24.*15.*30.*125.*120/);
    assert.deepEqual([...scenario.matchAll(/href="([^"]+)"/g)].map(m => m[1]),
      ['site-survey-brief', 'spare-parts-matcher', 'rma-tracker'].map(slug =>
        prefix + '/zion-ai-' + slug + '/#task-example'));

    const stock = page.split('id="depot-exercise"')[1].split('</article>')[0];
    assert.ok(stock.includes(copy.stock.title));
    assert.deepEqual([...stock.matchAll(/href="([^"]+)"/g)].map(m => m[1]),
      ['depot-stock-balancer', 'warranty-lens', 'zion-ai-warranty-tracker']
        .map(slug => prefix + '/' + slug + '/#task-example'));

    for (const [value, state] of [[110, 'exact'], [85, 'over'], [1440, 'spare'],
      [0, 'invalid'], [1441, 'invalid'], [-1, 'invalid'], ['', 'invalid'], [2.5, 'invalid']]) {
      fields[0].value = value;
      events.input();
      assert.equal(elements.output.dataset.state, state);
      if (value === 85) assert.equal(result.strong.textContent, copy.over.replace('{n}', 25));
      assert.equal(elements.progress.hidden, state === 'invalid');
    }
    events.click();
    assert.equal(fields[0].value, '120');
    fields[2].value = 0;
    events.input();
    assert.equal(result.span.textContent, copy.invalid);
    events.click();
    assert.equal(result.span.textContent, copy.total.replace('{total}', 110).replace('{window}', 120));
    assert.ok(page.includes('href="' + data.routes[code].field_apps + '"'));
  });
}
