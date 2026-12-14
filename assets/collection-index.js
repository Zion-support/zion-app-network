(() => {
  const filter = document.querySelector('.filter');
  const input = filter.querySelector('input');
  const output = filter.querySelector('output');
  const normalize = value => value.toLowerCase().normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '').replace(/ß/g, 'ss').replace(/[-_]/g, ' ');
  const entries = Array.from(document.querySelectorAll('#collections article'), card => {
    const names = Array.from(card.querySelectorAll('li a'), a => a.textContent + ' ' + a.pathname);
    return { card, terms: normalize([card.id, card.querySelector('h2').textContent, ...names].join(' ')) };
  });
  function search() {
    const words = normalize(input.value).trim().split(/\s+/);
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
