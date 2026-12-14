(() => {
  const filter = document.querySelector('.filter');
  const input = filter.querySelector('input');
  const topic = filter.querySelector('#topic');
  const output = filter.querySelector('output');
  const normalize = value => value.toLowerCase().normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '').replace(/ß/g, 'ss').replace(/[’‘]/g, "'")
    .replace(/[-_\s]+/g, ' ').trim();
  const entries = Array.from(document.querySelectorAll('#collections article'), card => {
    const names = new Set();
    const paths = [];
    for (const link of card.querySelectorAll('li a')) {
      // Keep a localized task and the original project name as separate phrases.
      paths.push(link.pathname);
      const label = link.querySelector('span');
      const original = link.querySelector('.project-name');
      if (label) { names.add(normalize(label.firstChild.textContent)); }
      if (original) { names.add(normalize(original.textContent)); }
      names.add(normalize(link.pathname.replace(/^\/|\/$/g, '')));
    }
    const terms = [card.id, card.querySelector('h2').textContent, card.querySelector('.ref').textContent,
      card.querySelector('summary').firstChild.textContent, card.querySelector('details p').textContent,
      card.querySelector('.full-guide')?.textContent || '', ...names, ...paths];
    return { card, names, terms: normalize(terms.join(' ')) };
  });
  // Preserve the topic when following a link to another language. Search words are language-specific.
  function updateLinks() {
    const target = entries.find(row => '#' + row.card.id === location.hash && !row.card.hidden);
    for (const link of document.querySelectorAll('.languages a')) {
      link.hash = target ? target.card.id : '';
      link.search = topic?.value ? '?topic=' + encodeURIComponent(topic.value) : '';
    }
  }
  function search() {
    const query = normalize(input.value);
    const words = query.split(' ');
    // A full name should not match fragments scattered across unrelated projects.
    // Partial terms still search every field, including the exercise and its answer.
    const exact = words.length > 1 && entries.some(row => row.names.has(query));
    let count = 0;
    for (const { card, names, terms } of entries) {
      card.hidden = Boolean(topic?.value && card.dataset.topic !== topic.value) ||
        (exact ? !names.has(query) : !words.every(word => terms.includes(word)));
      if (!card.hidden) { count++; }
    }
    output.textContent = count ? output.dataset.count + ' · ' + count + ' / ' + entries.length : output.dataset.none;
    updateLinks();
  }
  function clearFilters() {
    input.value = '';
    if (topic) { topic.value = ''; }
    search();
  }
  function reveal() {
    const target = entries.find(row => '#' + row.card.id === location.hash);
    if (target?.card.hidden) {
      clearFilters();
      target.card.scrollIntoView();
    }
    updateLinks();
  }
  // Reveal hidden neighbours before the browser tries to focus the fragment.
  filter.querySelector('button').addEventListener('click', () => {
    clearFilters();
    input.focus();
  });
  document.querySelector('#collections').addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) { return; }
    const link = event.target.closest('.follow');
    if (link && document.getElementById(link.hash.slice(1))?.hidden) { clearFilters(); }
  });
  input.addEventListener('input', search);
  topic?.addEventListener('change', search);
  window.addEventListener('hashchange', reveal);
  window.addEventListener('pageshow', () => { search(); reveal(); });
  const requested = new URLSearchParams(location.search).get('topic');
  if (topic && requested && Array.from(topic.options).some(o => o.value === requested)) {
    topic.value = requested;
  }
  filter.hidden = false;
  search();
  reveal();
})();
