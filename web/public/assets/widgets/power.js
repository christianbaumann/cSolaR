// The power widget: fills #widget-power.
import { getJson } from '../lib/api.js';
import { addDays, slots, today } from '../lib/berlin-time.js';
import { createChart, showForExport } from '../lib/chart.js';
import { downloadCsv, downloadPng } from '../lib/download.js';
import { latestOnly } from '../lib/latest.js';
import { printOnly } from '../lib/print.js';
import { seriesToggle, showState } from '../lib/report.js';
import { legendPatch, option } from './power-chart.js';
import { fileName, range, rangeText, series, table } from './power-model.js';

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

// Nothing to do before the first chart.
function showLegend(visible) {
  if (chart) showForExport(chart.instance, legendPatch(visible, chart.instance.getWidth(), selected));
}

function savePng() {
  showLegend(true);
  downloadPng(fileName(shown, 'png'), chart);
  showLegend(false);
}

function saveCsv() {
  const { header, rows } = table(buckets, series.filter((one) => selected[one.label]));
  downloadCsv(fileName(shown, 'csv'), header, rows);
}

const EXPORTS = { csv: saveCsv, png: savePng, print: () => printOnly(widget) };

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
  for (const button of all('[data-export]')) button.addEventListener('click', EXPORTS[button.dataset.export]);
  // A cleared or half typed field has no value.
  picker.addEventListener('change', () => picker.value && choose({ day: picker.value }));
}

function toggle({ target }) {
  selected[target.value] = target.checked;
  chart?.instance.setOption({ legend: { selected } });
}

find('.report-series').append(...series.map(seriesToggle));
find('.report-series').addEventListener('change', toggle);
// Registered after app.js, so the light redraw for paper has already happened.
addEventListener('beforeprint', () => showLegend(true));
addEventListener('afterprint', () => showLegend(false));
listen();
load();
