// The power widget: fills #widget-power.
import { getJson } from '../lib/api.js';
import { addDays, slots, today } from '../lib/berlin-time.js';
import { createChart } from '../lib/chart.js';
import { latestOnly } from '../lib/latest.js';
import { seriesToggle, showState } from '../lib/report.js';
import { option } from './power-chart.js';
import { range, rangeText, series } from './power-model.js';

const widget = document.getElementById('widget-power');
const find = (selector) => widget.querySelector(selector);
const all = (selector) => [...widget.querySelectorAll(selector)];
const picker = find('input[type="date"]');
const selected = Object.fromEntries(series.map((one) => [one.label, true]));

let day = today();
let days = 1;
let shown = range(day, days);
let buckets = [];
let chart;

function showSelection() {
  const now = today();
  // Writing either, even unchanged, can make the browser forget the digits typed so far.
  if (picker.max !== now) picker.max = now;
  if (picker.value !== day) picker.value = day;
  for (const button of all('[data-back]')) button.ariaPressed = String(day === addDays(now, -button.dataset.back));
  for (const button of all('[data-days]')) button.ariaPressed = String(days === Number(button.dataset.days));
  find('.report-date').textContent = rangeText(shown);
  find('.report-chart').ariaLabel = `Leistung ${rangeText(shown)}`;
}

function draw() {
  const data = { slots: slots(shown.from, shown.to), buckets, selected };
  function build(colors) {
    return option(data, colors);
  }
  if (chart) chart.update(build);
  else chart = createChart(find('.report-chart'), build);
}

async function fetchBuckets({ from, to }) {
  try {
    return (await getJson(`api/power.php?from=${from}&to=${to}`)).buckets;
  } catch (error) {
    console.warn('No power values', error);

    return null;
  }
}

function showAnswer(answer) {
  buckets = answer ?? [];
  showState(widget, answer === null ? 'failed' : buckets.length ? 'ready' : 'empty');
  if (buckets.length) draw();
}

// An answer for an older selection is dropped.
const fetchAndShow = latestOnly(fetchBuckets, showAnswer);

function load() {
  shown = range(day, days);
  showSelection();
  showState(widget, 'loading');
  fetchAndShow(shown);
}

function choose(next) {
  day = next.day ?? day;
  days = next.days ?? days;
  load();
}

function listen() {
  for (const button of all('[data-back]')) {
    button.addEventListener('click', () => choose({ day: addDays(today(), -button.dataset.back) }));
  }
  for (const button of all('[data-days]')) {
    button.addEventListener('click', () => choose({ days: Number(button.dataset.days) }));
  }
  // A cleared or half typed field has no value.
  picker.addEventListener('change', () => picker.value && choose({ day: picker.value }));
}

function toggle({ target }) {
  selected[target.value] = target.checked;
  chart?.instance.setOption({ legend: { selected } });
}

find('.report-series').append(...series.map(seriesToggle));
find('.report-series').addEventListener('change', toggle);
listen();
load();
