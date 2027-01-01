(() => {
  'use strict';
  const localeLinks = document.querySelectorAll('nav.languages a[hreflang]');
  // The collection reader and planning cases deliberately link to the first input.
  const localTargets = new Set(['#calculator', '#returns', '#tools', '#v0']);

  function syncLocaleLinks() {
    const { hash } = window.location;
    const section = localTargets.has(hash) && document.getElementById(hash.slice(1)) ? hash : '';
    localeLinks.forEach(link => {
      const destination = link.getAttribute('href').split('#', 1)[0];
      link.setAttribute('href', destination + section);
    });
  }

  syncLocaleLinks();
  window.addEventListener('hashchange', syncLocaleLinks);
  window.addEventListener('pageshow', syncLocaleLinks);

  document.querySelectorAll('[data-calculator]').forEach(box => {
    const inputs = Array.from(box.querySelectorAll('input'));
    const output = box.querySelector('output');
    const mode = box.dataset.calculator;
    const locale = document.documentElement.lang;
    const count = new Intl.NumberFormat(locale);
    const percent = new Intl.NumberFormat(locale, { style: 'percent', maximumFractionDigits: 2 });

    function calculate([a, b, c, d]) {
      switch (mode) {
        case 'delay': return [b + c + d, a - b - c - d];
        case 'team': return [b - c, b - c - a];
        case 'returns': return [b + c, b + c - a];
        case 'stock': return [a * b + c, d - (a * b + c)];
        case 'line': return [b / a, a - b];
        default: throw new Error('Unknown calculator');
      }
    }

    function refresh() {
      const values = inputs.map(input => input.valueAsNumber);
      const invalid = inputs.map((input, i) => !input.validity.valid || !Number.isInteger(values[i]));
      if (mode === 'team' && values[2] > values[1]) { invalid[2] = true; }
      if (mode === 'line' && values[1] > values[0]) { invalid[1] = true; }
      inputs.forEach((input, i) => input.setAttribute('aria-invalid', String(invalid[i])));
      let state = 'error';
      let headline = output.dataset.error;
      let detail = '';
      if (!invalid.includes(true)) {
        const [metric, delta] = calculate(values);
        state = delta < 0 ? 'negative' : delta > 0 ? 'positive' : 'zero';
        headline = output.dataset.metric.replace('{n}', (mode === 'line' ? percent : count).format(metric));
        detail = output.dataset[state].replace('{d}', count.format(Math.abs(delta)));
      }
      output.dataset.state = state;
      output.querySelector('strong').textContent = headline;
      output.querySelector('span').textContent = detail;
    }

    box.addEventListener('input', refresh);
    box.querySelector('button').addEventListener('click', () => {
      inputs.forEach(input => { input.value = input.defaultValue; });
      refresh();
      inputs[0].focus();
    });
    window.addEventListener('pageshow', refresh);
    refresh();
    box.hidden = false;
  });
})();
