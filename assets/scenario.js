(() => {
  const form = document.querySelector('form[data-model]');
  const fields = [...form.querySelectorAll('input')];
  const panel = form.querySelector('.reading');
  const table = form.querySelector('table');
  const metric = form.querySelectorAll('.metrics strong');
  const notes = panel.querySelectorAll('p');
  const formatter = new Intl.NumberFormat(document.documentElement.lang, {maximumFractionDigits: 3});
  const error = document.createElement('span');
  error.textContent = panel.dataset.error;
  error.hidden = true;
  panel.append(error);

  // Only carry the worked-example position between language editions.
  function syncExampleLocale() {
    const hash = location.hash === '#task-example' ? location.hash : '';
    for (const link of document.querySelectorAll('nav.languages a[hreflang]')) {
      link.hash = hash;
    }
  }

  function calculate([a, b, c, d, years]) {
    switch (form.dataset.model) {
      case 'compute': {
        const z = (b - a) / c;
        return [[b - a, z], Math.abs(z) > 3 ? 2 : Math.abs(z) > 2 ? 1 : 0];
      }
      case 'plan': {
        const rows = Array.from({length: years + 1}, (_, year) =>
          [a, b, c].map((v, i) => Math.round(v * (1 + d / 100 * [1, 1.2, 0.8][i]) ** year)));
        return [rows[years], 0, rows];
      }
      case 'risk': {
        const score = Math.round((35 * a + 20 * b + 25 * c + 20 * d) / 10) / 10;
        return [[score], score >= 3.5 ? 2 : score >= 2.5 ? 1 : 0];
      }
      case 'carbon': {
        const grams = a / 1024 * 0.442 * 442;
        return [[grams, grams * b / 1000], 0];
      }
      case 'impact': {
        const total = a * b / 60;
        const saved = total * (c / 100);
        return [[total, saved, total - saved], 0];
      }
    }
  }

  function render(focusError = false) {
    fields.forEach(input => input.setAttribute('aria-invalid', String(!input.validity.valid)));
    const invalid = fields.find(input => !input.validity.valid);
    panel.toggleAttribute('data-invalid', !!invalid);
    error.hidden = !invalid;
    if (table) table.hidden = !!invalid;
    if (invalid) {
      notes.forEach(p => { p.hidden = true; });
      if (focusError) invalid.focus();
      return;
    }
    const [values, note, rows] = calculate(fields.map(input => input.valueAsNumber));
    values.forEach((value, i) => {
      metric[i].textContent = value > 0 && value < 0.001 ? '< ' + formatter.format(0.001) : formatter.format(value);
    });
    notes.forEach((p, i) => { p.hidden = i !== note; });
    if (table) {
      const body = table.tBodies[0];
      body.replaceChildren();
      rows.forEach((values, index) => {
        const tr = body.insertRow();
        const th = document.createElement('th');
        th.scope = 'row';
        th.textContent = index;
        tr.append(th);
        values.forEach(v => { tr.insertCell().textContent = formatter.format(v); });
      });
    }
  }

  form.addEventListener('submit', event => { event.preventDefault(); render(true); });
  form.addEventListener('input', () => render());
  form.addEventListener('reset', () => requestAnimationFrame(() => render()));
  window.addEventListener('pageshow', () => render());
  window.addEventListener('hashchange', syncExampleLocale);
  window.addEventListener('pageshow', syncExampleLocale);
  syncExampleLocale();
  render();
  form.hidden = false;
})();
