const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');
const source = fs.readFileSync(path.join(__dirname, '../assets/collection-index.js'), 'utf8');
const rows = require('../_data/collection_index.json');
const topics = require('../_data/project_topics.json');

for (const [locale, label] of Object.entries({
  pt: 'escala de plantao', es: 'turnos de guardia', fr: "planning d'astreinte",
  de: 'Bereitschaftsplan', en: 'On-Call Optimizer'
})) {
  test('Whole names, localized tasks and partial searches in ' + locale, () => {
    const events = {};
    const input = { value: '', addEventListener: (key, fn) => { events[key] = fn; } };
    const topic = { value: '', addEventListener() {} };
    const select = {
      input, '#topic': topic, output: { dataset: {} }, button: { addEventListener() {} }
    };
    const cards = rows.map(row => ({
      id: row.id, dataset: { topic: row.topic },
      querySelector: key => ({
        textContent: key === 'h2' ? row.titles[locale] : row.practice[locale].answer,
        firstChild: { textContent: row.practice[locale].question }
      }),
      querySelectorAll: () => row.projects.map(item => {
        const dest = item[locale] || item.base;
        const title = topics[dest.url]?.[locale];
        return {
          pathname: dest.url,
          querySelector: key => key === 'span'
            ? { firstChild: { textContent: title || dest.name } }
            : title && { textContent: dest.name }
        };
      })
    }));
    const document = {
      querySelector: key => key === '.filter'
        ? { querySelector: key => select[key] } : { addEventListener() {} },
      querySelectorAll: key => key === '#collections article' ? cards : []
    };
    vm.runInNewContext(source, { document, location: { hash: '', search: '' },
      window: { addEventListener() {} }, URLSearchParams });
    function results(value) {
      input.value = value;
      events.input();
      return cards.filter(c => !c.hidden).map(c => c.id);
    }
    for (const query of [label, 'On-Call Optimizer', 'on call   optimizer', 'oncall-optimizer-ai']) {
      assert.deepEqual(results(query), ['batch50-sept26']);
    }
    assert.ok(results('optimizer').length > 1);
    assert.ok(results('/oncall-optimizer-ai/').includes('batch50-sept26'));
    topic.value = 'unrelated';
    assert.deepEqual(results(label), []);
    topic.value = '';
    assert.equal(results('').length, rows.length);
  });
}
