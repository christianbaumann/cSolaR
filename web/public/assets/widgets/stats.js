// The stats widget: fills #widget-stats.
import { getJson } from '../lib/api.js';
import { statsModel } from './stats-model.js';

const REFRESH_MS = 5 * 60_000;

const widget = document.getElementById('widget-stats');
const buttons = widget.querySelectorAll('[data-period]');

let periods = null;
let selected = 'today';
let reading = false;

function render() {
  for (const button of buttons) button.setAttribute('aria-pressed', String(button.dataset.period === selected));
  if (!periods) return;
  const { texts, bars, note } = statsModel(periods[selected]);
  for (const [key, text] of Object.entries(texts)) {
    widget.querySelector(`[data-text="${key}"]`).textContent = text;
  }
  for (const [key, percent] of Object.entries(bars)) {
    widget.querySelector(`[data-bar="${key}"]`).style.width = `${percent}%`;
  }
  widget.querySelector('.stats-note').textContent = note;
}

async function refresh() {
  if (reading || document.hidden) return;
  reading = true;
  try {
    periods = await getJson('api/stats.php');
    render();
  } catch (error) {
    console.warn('Statistics not read', error);
  }
  reading = false;
}

for (const button of buttons) {
  button.addEventListener('click', () => {
    selected = button.dataset.period;
    render();
  });
}

setInterval(refresh, REFRESH_MS);
document.addEventListener('visibilitychange', refresh);
refresh();
