(() => {
  const cards = Array.from(document.querySelectorAll('article[data-correct]'));
  const reset = document.querySelector('#reset');
  const topics = document.querySelector('nav#topics');
  const responses = new Map();
  const score = document.querySelector('#score');
  const updateScore = () => {
    score.querySelector('#answered').textContent = responses.size;
    score.querySelector('#points').textContent = [...responses.values()].filter(Boolean).length;
    score.querySelector('progress').value = responses.size;
    reset.disabled = responses.size === 0;
  };
  function pointTo(target) {
    for (const a of document.querySelectorAll('.languages a')) {
      a.hash = target ? target.id : '';
    }
  }
  function syncHash() {
    const id = location.hash.slice(1);
    pointTo(id === topics?.id ? topics : cards.find(card => card.id === id));
  }
  for (const card of cards) {
    const feedback = card.querySelector('.feedback');
    const solution = card.querySelector('.solution');
    const choices = card.querySelectorAll('button');
    solution.hidden = true;
    card.addEventListener('focusin', () => pointTo(card));
    for (const button of choices) {
      button.addEventListener('click', () => {
        if (responses.has(card)) { return; }
        const right = button.value === card.dataset.correct;
        responses.set(card, right);
        for (const choice of choices) {
          choice.setAttribute('aria-disabled', 'true');
          choice.setAttribute('aria-pressed', String(choice === button));
        }
        feedback.dataset.result = right ? 'right' : 'wrong';
        const verdict = right ? feedback.dataset.right : feedback.dataset.wrong;
        feedback.textContent = verdict + '. ' + solution.querySelector('p').lastChild.textContent.trim();
        pointTo(card);
        updateScore();
      });
    }
  }
  reset.addEventListener('click', () => {
    responses.clear();
    for (const card of cards) {
      const feedback = card.querySelector('.feedback');
      feedback.textContent = '';
      delete feedback.dataset.result;
      for (const button of card.querySelectorAll('button')) {
        button.removeAttribute('aria-disabled');
        button.removeAttribute('aria-pressed');
      }
      card.querySelector('.projects').open = false;
    }
    updateScore();
    location.hash = cards[0].id;
    cards[0].focus();
    cards[0].scrollIntoView();
  });
  window.addEventListener('hashchange', syncHash);
  syncHash();
  updateScore();
  for (const element of document.querySelectorAll('[data-interactive]')) {
    element.hidden = false;
  }
})();
