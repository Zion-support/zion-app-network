(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const form = byId('capacity');
  if (!form) { return; }

  const inputs = ['tickets', 'staff', 'hours'].map(byId);
  const decimal = new Intl.NumberFormat(document.documentElement.lang, {
    minimumFractionDigits: 2, maximumFractionDigits: 2
  });
  function clearResults() {
    byId('metrics').hidden = true;
    byId('error').hidden = true;
    for (const element of inputs) { element.removeAttribute('aria-invalid'); }
  }
  function forecast(event) {
    event.preventDefault();
    clearResults();
    const [tickets, staff, hours] = inputs.map(input => input.valueAsNumber);
    const invalid = inputs.find((input, index) => !input.validity.valid ||
      (index === 2 ? hours <= 0 : !Number.isSafeInteger(input.valueAsNumber)));
    const ratio = tickets * hours / (staff * 8);
    if (invalid || !Number.isFinite(ratio)) {
      const field = invalid || inputs[2];
      field.setAttribute('aria-invalid', 'true');
      byId('error').hidden = false;
      field.focus();
      return;
    }
    // Preserve the English simulator's workload heuristic and its two cutoffs.
    const risk = Math.min(98, Math.round(ratio * 45));
    const band = risk > 60 ? 'high' : risk > 30 ? 'medium' : 'low';
    byId('load').textContent = decimal.format(Number(ratio.toFixed(2))) + '×';
    byId('risk').textContent = risk + '%';
    for (const level of ['low', 'medium', 'high']) { byId(level).hidden = level !== band; }
    byId('metrics').hidden = false;
  }
  form.addEventListener('submit', forecast);
  form.addEventListener('reset', clearResults);
  form.addEventListener('input', clearResults);
  form.hidden = false;
})();
