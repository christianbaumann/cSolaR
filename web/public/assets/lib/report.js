// What the report widgets do alike: series checkboxes and the state of a load.
const MESSAGES = {
  loading: 'Wird geladen …',
  ready: '',
  empty: 'Keine Daten für diesen Zeitraum',
  failed: 'Daten konnten nicht geladen werden',
};

export function seriesToggle({ label, color }) {
  const box = Object.assign(document.createElement('input'), { type: 'checkbox', checked: true, value: label });
  const item = document.createElement('label');
  item.style.setProperty('--series', `var(--${color})`);
  item.append(box, label);

  return item;
}

export function showState(widget, state) {
  widget.querySelector('[data-state]').dataset.state = state;
  widget.querySelector('.report-message').textContent = MESSAGES[state];
  widget.querySelector('.report-chart').hidden = state !== 'ready';
  for (const button of widget.querySelectorAll('[data-export]')) button.disabled = state !== 'ready';
}
