(() => {
  const filter = document.querySelector('.filter');
  const input = filter.querySelector('input');
  const output = filter.querySelector('output');
  const normalize = value => value.toLowerCase().normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '').replace(/ß/g, 'ss').replace(/[-_\u2010-\u2015'\u2018\u2019\u02bc]/g, ' ');
  const entries = Array.from(document.querySelectorAll('#collections article'), card => {
    const names = Array.from(card.querySelectorAll('li a'), a => a.textContent + ' ' + a.pathname);
    return { card, terms: normalize([card.id, card.querySelector('h2').textContent, card.querySelector('summary').firstChild.textContent, card.querySelector('details p').textContent, ...names].join(' ')) };
  });
  function search() {
    const words = normalize(input.value).trim().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const { card, terms } of entries) {
      card.hidden = !words.every(word => terms.includes(word));
      if (!card.hidden) { count++; }
    }
    output.textContent = count ? output.dataset.count + ' · ' + count + ' / ' + entries.length : output.dataset.none;
  }
  function updateLanguageLinks() {
    const target = entries.find(row => '#' + row.card.id === location.hash);
    if (target && target.card.hidden) {
      input.value = '';
      search();
      target.card.scrollIntoView();
    }
    for (const link of document.querySelectorAll('.languages a')) {
      link.hash = target ? target.card.id : '';
    }
  }
  // Reveal filtered neighbours before the browser tries to focus the fragment.
  for (const { card } of entries) {
    card.querySelector('.follow').addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) { return; }
      input.value = '';
      search();
    });
  }
  filter.querySelector('button').addEventListener('click', () => {
    input.value = '';
    search();
    input.focus();
  });
  input.addEventListener('input', search);
  window.addEventListener('hashchange', updateLanguageLinks);
  window.addEventListener('pageshow', () => { search(); updateLanguageLinks(); });
  filter.hidden = false;
  search();
  updateLanguageLinks();
})();
