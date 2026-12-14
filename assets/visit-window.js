(() => {
  const planner = document.getElementById('visit-window');
  if (!planner) return;
  const controls = planner.querySelector('.visit-controls');
  const fields = Array.from(controls.querySelectorAll('input'));
  const result = controls.querySelector('output');
  const balance = result.querySelector('strong');
  const summary = result.querySelector('span');
  const meter = controls.querySelector('progress');
  const messages = result.dataset;

  function update() {
    const valid = fields.every(field => field.validity.valid);
    for (const field of fields) {
      field.setAttribute('aria-invalid', String(!field.validity.valid));
    }
    meter.hidden = !valid;
    if (!valid) {
      result.dataset.state = 'invalid';
      balance.textContent = '';
      summary.textContent = messages.invalid;
      return;
    }
    const [duration, ...steps] = fields.map(field => field.valueAsNumber);
    const total = steps.reduce((sum, value) => sum + value, 0);
    const delta = duration - total;
    const state = delta > 0 ? 'spare' : delta < 0 ? 'over' : 'exact';
    result.dataset.state = state;
    balance.textContent = messages[state].replace('{n}', Math.abs(delta));
    summary.textContent = messages.total.replace('{total}', total).replace('{window}', duration);
    meter.max = duration;
    meter.value = Math.min(total, duration);
  }

  controls.addEventListener('input', update);
  controls.querySelector('button').addEventListener('click', () => {
    for (const field of fields) field.value = field.defaultValue;
    update();
  });
  update();
  controls.hidden = false;
  planner.querySelector('.visit-example').hidden = true;

  // Keep a shared section when switching languages, without copying field values.
  function keepSection() {
    const target = document.getElementById(location.hash.slice(1));
    const section = target && target.closest('main section[id], main article[id]');
    for (const link of document.querySelectorAll('.home-header .languages a')) {
      link.hash = section ? section.id : '';
    }
  }
  keepSection();
  window.addEventListener('hashchange', keepSection);
})();
