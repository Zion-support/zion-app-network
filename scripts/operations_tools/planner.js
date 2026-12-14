// Inputs are processed locally. No storage or requests.
(() => {
  'use strict';
  const form = document.querySelector('form[data-tool]');
  const kind = form.dataset.tool;
  const {messages: msg, label, error, columns, points} = JSON.parse(form.dataset.text);
  const fields = Array.from(form.querySelectorAll('input,select'));
  const result = form.querySelector('#result');
  const warning = form.querySelector('.error');
  const format = new Intl.NumberFormat(document.documentElement.lang, {maximumFractionDigits: 2});
  const n = value => format.format(value);
  const node = (tag, text) => {
    const el = document.createElement(tag);
    el.textContent = text;
    return el;
  };

  function calculate(values) {
    const [a, b, c, growth, years] = values;
    const parts = [node('h2', label)];
    const metric = text => parts.push(node('strong', text));
    const note = text => parts.push(node('p', text));
    if (kind === 'cpu') {
      const z = (b - a) / c;
      metric(n(z));
      note(msg[z > 3 ? 2 : z > 2 ? 1 : 0]);
    } else if (kind === 'sla') {
      const index = Math.min(99, Math.round(b / a * 60 + c));
      metric(index + ' / 99');
      note(msg[4] + ' · ' + n(Math.max(0, a - b)));
      note(msg[b >= a ? 3 : index > 70 ? 2 : index > 40 ? 1 : 0]);
    } else if (kind === 'capacity') {
      const table = document.createElement('table');
      const header = table.createTHead().insertRow();
      for (const col of columns) header.append(node('th', col));
      const body = table.createTBody();
      for (let year = 0; year <= years; year++) {
        const row = body.insertRow();
        row.append(node('th', year));
        [1, 1.2, .8].forEach((factor, i) => {
          const demand = values[i] * (1 + growth / 100 * factor) ** year;
          row.insertCell().textContent = n(Math.round(demand));
        });
      }
      parts.push(table);
      note(msg[0]);
    } else if (kind === 'context') {
      const used = values.slice(1).reduce((total, value) => total + value, 0);
      metric(n(used) + ' / ' + n(a));
      const bar = document.createElement('progress');
      bar.max = a;
      bar.value = Math.min(used, a);
      bar.setAttribute('aria-label', label);
      parts.push(bar);
      note(msg[used > a ? 1 : 0] + ' · ' + n(Math.abs(a - used)));
      if (used > a) note(msg[2]);
    } else if (kind === 'carbon') {
      const grams = a / 1024 * .442 * 442;
      const carbon = new Intl.NumberFormat(document.documentElement.lang, {maximumSignificantDigits: 4});
      metric(carbon.format(grams) + ' ' + msg[0]);
      note(carbon.format(grams * b / 1000) + ' ' + msg[1]);
    } else if (kind === 'health') {
      const weights = fields.map(field => Math.round(Number(field.dataset.weight) * 10));
      const score = Math.round(values.reduce((total, v, i) => total + v * weights[i], 0)
        / weights.reduce((total, w) => total + w, 0));
      metric(score + ' ' + points + ' · ' + msg[score >= 65 ? 2 : score >= 35 ? 1 : 0]);
      const list = document.createElement('ul');
      fields.forEach((field, i) => {
        if (values[i] > 40) return;
        const li = document.createElement('li');
        const link = node('a', field.labels[0].querySelector('span').textContent);
        link.href = '#' + field.id;
        li.append(link, ' · ' + field.selectedOptions[0].textContent);
        list.append(li);
      });
      note(msg[list.childElementCount ? 3 : 4]);
      if (list.childElementCount) parts.push(list);
    }
    result.replaceChildren(...parts);
  }

  function clear() {
    result.replaceChildren();
    warning.textContent = '';
    for (const field of fields) field.removeAttribute('aria-invalid');
  }
  function run(focus) {
    clear();
    const invalid = fields.find(field => !field.validity.valid);
    if (invalid) {
      invalid.setAttribute('aria-invalid', 'true');
      warning.textContent = error;
      if (focus) invalid.focus();
      return;
    }
    calculate(fields.map(field => Number(field.value)));
    if (focus) result.focus();
  }
  form.addEventListener('submit', event => {
    event.preventDefault();
    run(true);
  });
  form.addEventListener('input', () => {
    if (kind === 'health') clear();
    else run(false);
  });
  form.addEventListener('reset', () => {
    clear();
    setTimeout(() => { if (kind !== 'health') run(false); }, 0);
  });
  form.querySelector('#demo').addEventListener('click', () => {
    for (const field of fields) {
      if (kind === 'health') field.selectedIndex = Number(field.dataset.example) + 1;
      else field.value = field.defaultValue;
    }
    run(true);
  });
  form.hidden = false;
  if (kind !== 'health') run(false);
})();
