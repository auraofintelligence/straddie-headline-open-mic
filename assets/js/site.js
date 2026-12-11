'use strict';
const filters = document.querySelector('#filters');
if (filters) {
  const search = filters.querySelector('#search');
  const category = filters.querySelector('#category');
  const cards = Array.from(document.querySelectorAll('[data-clipping]'));
  const result = document.querySelector('#results');
  const empty = document.querySelector('#no-results');
  const normalise = value => value.normalize('NFKD').toLocaleLowerCase('en-AU').replace(/[\u0300-\u036f]/g, '');
  const update = () => {
    const words = normalise(search.value).trim().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const card of cards) {
      const match = (!category.value || card.dataset.category === category.value)
        && words.every(word => normalise(card.dataset.query).includes(word));
      card.hidden = !match;
      if (match) count++;
    }
    empty.hidden = count !== 0;
    result.textContent = `${count} reviewed clipping${count === 1 ? '' : 's'}`;
  };
  filters.hidden = false;
  filters.addEventListener('input', update);
  filters.addEventListener('change', update);
  filters.addEventListener('reset', () => requestAnimationFrame(update));
  filters.addEventListener('submit', event => event.preventDefault());
}
const next = document.querySelector('#next-pair');
if (next) {
  const prompts = [
    ['Local committee adjourns after someone finds the good biscuits.', 'Lost umbrella says it was taking the scenic route.'],
    ['Island ferry timetable nominated for best supporting character.', 'Wheelie bin rolls into library seeking a quieter street.'],
    ['Beach towel awarded long-service leave after twelve summers.', 'Bakery asks customers to stop reviewing the seagulls.'],
    ['Council’s new street sweeper insists on a stage name.', 'Raffle winner asks if prize esky comes with a career plan.'],
  ];
  let pair = 0;
  const a = document.querySelector('#prompt-a');
  const b = document.querySelector('#prompt-b');
  const timer = document.querySelector('#timer');
  const display = document.querySelector('#timer-display');
  const start = document.querySelector('#start');
  const reset = document.querySelector('#reset');
  const status = document.querySelector('#timer-status');
  let tick;
  const show = seconds => {
    display.textContent = `0:${String(seconds).padStart(2, '0')}`;
    display.setAttribute('aria-label', `${seconds} seconds remaining`);
  };
  const stop = () => {
    clearInterval(tick);
    start.disabled = false;
  };
  const resetClock = () => {
    stop();
    show(30);
    status.textContent = 'Timer ready.';
  };
  next.hidden = timer.hidden = false;
  next.addEventListener('click', () => {
    pair = (pair + 1) % prompts.length;
    a.textContent = `A. ${prompts[pair][0]}`;
    b.textContent = `B. ${prompts[pair][1]}`;
    resetClock();
  });
  reset.addEventListener('click', resetClock);
  start.addEventListener('click', () => {
    const until = Date.now() + 30000;
    show(30);
    start.disabled = true;
    status.textContent = 'Thirty seconds started.';
    tick = setInterval(() => {
      const remaining = Math.max(0, Math.ceil((until - Date.now()) / 1000));
      show(remaining);
      if (!remaining) {
        stop();
        status.textContent = 'Time’s up.';
      }
    }, 150);
  });
}
