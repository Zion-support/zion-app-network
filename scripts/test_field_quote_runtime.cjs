// Exercise the inline worksheet scripts with a small event-driven DOM harness.
// No browser permissions, clipboard writes or network requests leave this test.
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');
const editions = [
  ['field-quote-readiness-2026.html', 'en'],
  ['field-quote-readiness-2026-pt-br.html', 'pt-BR'],
  ['field-quote-readiness-2026-es.html', 'es'],
  ['field-quote-readiness-2026-fr.html', 'fr'],
  ['field-quote-readiness-2026-de.html', 'de'],
];
const costs = ['labor', 'travel', 'parts', 'tax', 'other'];
const incomplete = {
  "en": "Complete every cost field. Enter zero only once you have confirmed there is no separate charge.",
  "pt-BR": "Preencha todos os campos de custo. Informe zero apenas quando confirmar que não há cobrança à parte.",
  "es": "Complete todos los campos de coste. Introduzca cero solo si ha confirmado que no hay un cargo aparte.",
  "fr": "Renseignez tous les champs de coût. Saisissez zéro seulement après avoir confirmé qu’aucuns frais distincts ne s’appliquent.",
  "de": "Füllen Sie alle Kostenfelder aus. Geben Sie nur dann null ein, wenn feststeht, dass nichts separat berechnet wird."
};

function worksheet(filename, clipboard) {
  const source = readFileSync(path.join(root, filename), 'utf8');
  const scripts = [...source.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)];
  assert.equal(scripts.length, 1, 'run the actual standalone page script');
  const writes = [];
  // Read monetary defaults from the actual HTML, not a simulated zero value.
  const inputDefaults = new Map();
  for (const [tag] of source.matchAll(/<input\b[^>]*>/gi)) {
    const id = /\bid="([^"]+)"/.exec(tag)?.[1];
    if (id) inputDefaults.set(id, /\bvalue="([^"]*)"/.exec(tag)?.[1] ?? '');
  }
  for (const id of costs) assert.ok(inputDefaults.has(id), `cost input: ${id}`);
  const nodes = new Map();
  for (const match of source.matchAll(/\bid="([^"]+)"/g)) {
    const id = match[1];
    const listeners = {};
    nodes.set(id, {
      value: inputDefaults.has(id) ? inputDefaults.get(id) : (['asset', 'service', 'window'].includes(id) ? '0' : ''),
      textContent: '',
      hidden: id === 'result',
      focused: false,
      selected: false,
      addEventListener(event, callback) {
        (listeners[event] ||= []).push(callback);
      },
      async dispatch(event) {
        for (const callback of listeners[event] || []) await callback({ target: this });
      },
      checkValidity() {
        const number = Number(this.value);
        return Number.isFinite(number) && number >= 0 &&
          Math.abs(number * 100 - Math.round(number * 100)) < 1e-6;
      },
      focus() { this.focused = true; },
      select() { this.selected = true; },
    });
  }
  nodes.get('currency').value = 'USD';
  const context = vm.createContext({
    document: { getElementById: id => {
      assert.ok(nodes.has(id), `known page element: ${id}`);
      return nodes.get(id);
    } },
    navigator: { clipboard: { writeText: async text => {
      writes.push(text);
      if (clipboard) await clipboard(text);
    } } },
    Intl,
  });
  vm.runInContext(scripts[0][1], context, { filename, timeout: 1000 });
  return { node: id => nodes.get(id), writes };
}

function confirmCosts(app, labor) {
  for (const id of costs) app.node(id).value = '0';
  app.node('labor').value = labor;
}

for (const [filename, locale] of editions) {
  test(`${locale}: fresh monetary inputs require explicit values`, () => {
    const app = worksheet(filename);
    assert.deepEqual(costs.map(id => app.node(id).value), ['', '', '', '', '']);
  });

  for (const button of ['calculate', 'copy']) {
    test(`${locale}: fresh ${button} refuses only labor`, async () => {
      const app = worksheet(filename);
      app.node('labor').value = '250';
      await app.node('labor').dispatch('input');
      await app.node(button).dispatch('click');
      assert.equal(app.node('result').hidden, true);
      assert.equal(app.node('brief').value, '');
      assert.equal(app.node('travel').focused, true);
      assert.equal(app.node('message').textContent, incomplete[locale]);
      assert.equal(app.writes.length, 0);
    });
  }

  test(`${locale}: explicit confirmed zero values calculate and clearing hides the result`, async () => {
    const app = worksheet(filename);
    confirmCosts(app, '800');
    app.node('tax').value = '125';
    const money = n => new Intl.NumberFormat(locale, { style: 'currency', currency: 'USD' }).format(n);
    await app.node('calculate').dispatch('click');
    assert.equal(app.node('result').hidden, false);
    assert.equal(app.node('total').textContent, money(925));
    assert.equal(app.node('floor').textContent, money(1295));
    await app.node('copy').dispatch('click');
    assert.equal(app.writes.length, 1);
    assert.ok(app.writes[0].includes(money(1295)));
    app.node('tax').value = '';
    await app.node('tax').dispatch('input');
    assert.equal(app.node('result').hidden, true);
    assert.equal(app.node('brief').value, '');
    await app.node('copy').dispatch('click');
    assert.equal(app.writes.length, 1);
    assert.equal(app.node('result').hidden, true);
    assert.equal(app.node('brief').value, '');
  });

  test(`${locale}: changing any quote input invalidates the visible result`, async () => {
    for (const field of ['country', 'asset', 'service', 'window', 'currency', ...costs]) {
      for (const event of ['input', 'change']) {
        const app = worksheet(filename);
        confirmCosts(app, '100');
        await app.node('calculate').dispatch('click');
        assert.equal(app.node('result').hidden, false);
        app.node(field).value = field === 'currency' ? 'BRL' : field === 'country' ? 'City B' : '1';
        await app.node(field).dispatch(event);
        assert.equal(app.node('result').hidden, true, `${field}/${event}: hide obsolete price`);
        assert.equal(app.node('brief').value, '', `${field}/${event}: clear obsolete brief`);
        assert.ok(app.node('message').textContent, `${field}/${event}: explain how to refresh`);
      }
    }
  });

  test(`${locale}: Copy uses current cost, currency and scope even without input events`, async () => {
    const app = worksheet(filename);
    confirmCosts(app, '100');
    app.node('country').value = 'City A';
    await app.node('calculate').dispatch('click');
    const oldBrief = app.node('brief').value;
    app.node('labor').value = '200';
    app.node('travel').value = '25';
    app.node('currency').value = 'BRL';
    app.node('country').value = 'City B';
    app.node('asset').value = '1';
    app.node('service').value = '1';
    app.node('window').value = '1';
    await app.node('copy').dispatch('click');
    const price = new Intl.NumberFormat(locale, { style: 'currency', currency: 'BRL' }).format(315);
    assert.equal(app.writes.length, 1);
    assert.notEqual(app.writes[0], oldBrief);
    assert.equal(app.node('floor').textContent, price);
    assert.ok(app.writes[0].includes(price));
    assert.ok(app.writes[0].includes('City B'));
    assert.ok(!app.writes[0].includes('City A'));
    assert.equal(app.writes[0], app.node('brief').value);
  });

  test(`${locale}: Copy refuses a previously valid estimate after invalid or zero costs`, async () => {
    for (const invalid of ['-1', '0', '0.001', 'not-a-number', 'Infinity']) {
      const app = worksheet(filename);
      confirmCosts(app, '100');
      await app.node('calculate').dispatch('click');
      app.node('labor').value = invalid;
      await app.node('copy').dispatch('click');
      assert.equal(app.writes.length, 0, `do not copy after ${invalid}`);
      assert.equal(app.node('result').hidden, true);
      assert.equal(app.node('brief').value, '');
    }
  });

  test(`${locale}: blank costs block calculation and Copy; a confirmed zero is valid`, async () => {
    const app = worksheet(filename);
    const firstFloor = new Intl.NumberFormat(locale, { style: 'currency', currency: 'USD' }).format(140);
    confirmCosts(app, '100');
    await app.node('calculate').dispatch('click');
    assert.equal(app.node('result').hidden, false);
    assert.equal(app.node('floor').textContent, firstFloor);
    app.node('travel').value = '';
    await app.node('calculate').dispatch('click');
    assert.equal(app.node('result').hidden, true);
    assert.equal(app.node('brief').value, '');
    assert.equal(app.node('travel').focused, true);
    assert.equal(app.node('message').textContent, incomplete[locale]);
    await app.node('copy').dispatch('click');
    assert.equal(app.writes.length, 0);
    app.node('travel').value = '0';
    await app.node('copy').dispatch('click');
    assert.equal(app.writes.length, 1);
    assert.equal(app.node('result').hidden, false);
    assert.equal(app.node('floor').textContent, firstFloor);
  });

  test(`${locale}: Copy calculates the first estimate and preserves upward cent rounding`, async () => {
    const app = worksheet(filename);
    confirmCosts(app, '1.01');
    await app.node('copy').dispatch('click');
    assert.equal(app.writes.length, 1);
    assert.equal(app.node('floor').textContent,
      new Intl.NumberFormat(locale, { style: 'currency', currency: 'USD' }).format(1.42));
  });

  test(`${locale}: a failed clipboard permission selects the current brief for manual copy`, async () => {
    const app = worksheet(filename, async () => { throw new Error('permission denied'); });
    confirmCosts(app, '100');
    await app.node('calculate').dispatch('click');
    app.node('labor').value = '200';
    await app.node('copy').dispatch('click');
    assert.ok(app.node('brief').focused);
    assert.ok(app.node('brief').selected);
    assert.ok(app.node('brief').value.includes(
      new Intl.NumberFormat(locale, { style: 'currency', currency: 'USD' }).format(280)));
  });
}
