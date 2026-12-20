(() => {
  const form = document.querySelector('#search');
  const term = form.querySelector('#find');
  const local = form.querySelector('#local');
  const samples = form.querySelector('#samples');
  const labs = form.querySelector('#labs');
  const briefs = form.querySelector('#briefs') || {id: 'briefs', checked: false};
  const output = form.querySelector('output');
  const code = document.documentElement.lang.split('-')[0];
  const fold = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/ß/g, 'ss').replace(/[’']/g, '').replace(/[-_./]/g, ' ');
  const list = Array.from(document.querySelectorAll('#projects article'), card => ({
    card,
    lang: card.querySelector('h2 a').hreflang.split('-')[0],
    example: !!card.querySelector('.sample'),
    scenario: !!card.querySelector('.scenario'),
    guide: card.querySelector('h2 a').pathname.startsWith('/zion-app-network/brief/'),
    prev: card.querySelector('.previous'),
    next: card.querySelector('.next'),
    words: fold([card.id.slice(2), ...Array.from(card.querySelectorAll('h2, .original, .context a:not(.sample)'), el => el.textContent)].join(' '))
  }));

  function filter() {
    const tokens = fold(term.value).trim().split(/\s+/);
    const visible = [];
    for (const row of list) {
      row.card.hidden = (local.checked && row.lang !== code) || (samples.checked && !row.example)
        || (labs.checked && !row.scenario) || (briefs.checked && !row.guide)
        || !tokens.every(token => row.words.includes(token));
      if (!row.card.hidden) visible.push(row);
    }
    // A filtered next or previous link must never clear the search.
    const count = visible.length;
    // Direct standalone cards without a previous/next pair still count as results;
    // keep the existing navigation ring among the visible navigable cards.
    const navigable = visible.filter(row => row.prev && row.next);
    const navigationCount = navigable.length;
    navigable.forEach((row, i) => {
      row.prev.hidden = row.next.hidden = navigationCount < 2;
      for (const [link, offset] of [[row.prev, -1], [row.next, 1]]) {
        const hash = '#' + navigable[(i + navigationCount + offset) % navigationCount].card.id;
        if (link.hash !== hash) link.hash = hash;
      }
    });
    const current = new URL(location.href);
    // Preserve only the language-independent switches, never a typed search.
    const switches = [local, samples, labs, briefs];
    function copySwitches(url) {
      for (const box of switches) {
        if (box.checked) url.searchParams.set(box.id, '1');
        else url.searchParams.delete(box.id);
      }
    }
    copySwitches(current);
    if (current.href !== location.href) history.replaceState(history.state, '', current);
    for (const link of document.querySelectorAll('.languages a')) {
      const url = new URL(link.href);
      copySwitches(url);
      link.href = url.href;
    }
    output.textContent = count ? output.dataset.label + ' · ' + count + ' / ' + list.length : output.dataset.none;
  }

  function reset() {
    term.value = '';
    briefs.checked = labs.checked = samples.checked = local.checked = false;
    filter();
    showTarget(false);
  }

  function showTarget(reveal = true) {
    const target = document.getElementById(location.hash.slice(1));
    // A shared project may not satisfy the same filters in another language.
    // Drop the incompatible anchor, not the filters the visitor selected.
    if (target && target.matches('#projects article') && target.hidden) {
      history.replaceState(history.state, '', location.pathname + location.search);
      if (reveal) form.scrollIntoView();
    }
    // Keep homepage shortcuts at the filter controls or the same worked example after a language change.
    const story = target?.matches('.finder-head summary[id^="case-"]');
    const selected = target && !target.hidden && (story || target.matches('#search, #projects article'));
    if (reveal && selected) {
      if (story) target.closest('details').open = true;
      target.scrollIntoView();
    }
    for (const link of document.querySelectorAll('.languages a')) {
      link.hash = selected ? target.id : '';
    }
    return selected ? target : null;
  }

  const flags = new URLSearchParams(location.search);
  for (const box of [local, samples, labs, briefs]) box.checked = flags.get(box.id) === '1';
  if (briefs.checked) labs.checked = false;
  form.addEventListener('input', event => {
    if (event.target === briefs && briefs.checked) labs.checked = false;
    if (event.target === labs && labs.checked) briefs.checked = false;
    filter();
    // Updating a filter must not leave a hidden card selected or scroll away from the controls.
    showTarget(false);
  });
  form.querySelector('button').addEventListener('click', () => { reset(); term.focus(); });
  const back = document.querySelector('.back');
  if ('IntersectionObserver' in window) {
    back.hidden = true;
    new IntersectionObserver(([entry]) => {
      back.hidden = entry.boundingClientRect.bottom >= 0;
    }).observe(form);
  }
  back.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const search = new URL(location.href);
    search.hash = form.id;
    history.replaceState(history.state, '', search);
    followFragment();
  });
  function followFragment() {
    const target = showTarget();
    // Focus the search landmark, not the input: Tab enters the field without opening a touch keyboard.
    if (target === form) form.focus({preventScroll: true});
    // The native fragment is focusable at document load; focus it here on later hash changes as well.
    else if (target?.matches('.finder-head summary[id^="case-"]')) {
      target.focus({preventScroll: true});
    }
  }

  window.addEventListener('hashchange', followFragment);
  window.addEventListener('pageshow', () => { filter(); showTarget(); });
  form.hidden = false;
  filter();
  followFragment();
})();
