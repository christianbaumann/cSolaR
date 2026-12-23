// The energy widget: fills #widget-energy.
import { getJson } from '../lib/api.js';
import { createChart, exportPatch, showForExport } from '../lib/chart.js';
import { downloadCsv, downloadPng } from '../lib/download.js';
import { latestOnly } from '../lib/latest.js';
import { printOnly } from '../lib/print.js';
import { seriesToggle, showState } from '../lib/report.js';
import { legendNames, option } from './energy-chart.js';
import { fileName, isEmpty, noteText, periodText, series, sumText, table } from './energy-model.js';

const widget = document.getElementById('widget-energy');
const find = (selector) => widget.querySelector(selector);
const all = (selector) => [...widget.querySelectorAll(selector)];
const selected = Object.fromEntries(series.map((one) => [one.label, true]));

let period = 'month';
let back = 0;
let report = null;
let chart;

const shownSeries = () => series.filter(({ label }) => selected[label]);

function sumRow({ key, label }) {
  const term = Object.assign(document.createElement('dt'), { textContent: label });
  const value = Object.assign(document.createElement('dd'), { textContent: sumText(report.sums[key]) });

  return [term, value];
}

function showSums(ready) {
  find('.energy-sums').replaceChildren(...(ready ? shownSeries().flatMap(sumRow) : []));
}

function draw() {
  const data = { report, selected };
  function build(colors) {
    return option(data, colors);
  }
  if (chart) chart.update(build);
  else chart = createChart(find('.report-chart'), build);
}

function showSelection() {
  for (const button of all('[data-period]')) button.ariaPressed = String(button.dataset.period === period);
  for (const button of all('[data-step]')) button.hidden = !['week', 'month', 'year'].includes(period);
}

// Not `disabled`, which would take the keyboard focus away from the arrow just used.
function enableStep(step, enabled) {
  find(`[data-step="${step}"]`).ariaDisabled = String(!enabled);
}

function showPeriod(answer) {
  find('.report-date').textContent = answer ? periodText(answer) : '';
  find('.report-chart').ariaLabel = answer ? `Energie ${periodText(answer)}` : 'Energie';
  enableStep('1', answer?.previous);
  enableStep('-1', answer?.next);
  find('.report-note').textContent = noteText(answer);
}

function show(state) {
  showState(widget, state);
  showSums(state === 'ready');
}

function stateOf(answer) {
  if (answer === null) return 'failed';

  return isEmpty(answer) ? 'empty' : 'ready';
}

async function fetchReport(query) {
  try {
    return await getJson(`api/energy.php?${query}`);
  } catch (error) {
    console.warn('No energy values', error);

    return null;
  }
}

function showAnswer(answer) {
  report = answer;
  showPeriod(answer);
  show(stateOf(answer));
  if (answer && !isEmpty(answer)) draw();
}

// An answer for an older selection is dropped.
const fetchAndShow = latestOnly(fetchReport, showAnswer);

function load() {
  report = null;
  showSelection();
  showPeriod(null);
  show('loading');
  fetchAndShow(new URLSearchParams({ period, back }));
}

// Nothing to do before the first chart.
function showLegend(visible) {
  if (!chart || !report) return;
  const names = legendNames(report, selected);
  showForExport(chart.instance, exportPatch(visible, chart.instance.getWidth(), names));
}

function savePng() {
  showLegend(true);
  downloadPng(fileName(report, 'png'), chart);
  showLegend(false);
}

function saveCsv() {
  const { header, rows } = table(report, shownSeries());
  downloadCsv(fileName(report, 'csv'), header, rows);
}

const EXPORTS = { csv: saveCsv, png: savePng, print: () => printOnly(widget) };

function choose(name, stepsBack = 0) {
  period = name;
  back = stepsBack;
  load();
}

function listen() {
  for (const button of all('[data-period]')) button.addEventListener('click', () => choose(button.dataset.period));
  for (const button of all('[data-step]')) {
    button.addEventListener('click', () => {
      if (button.ariaDisabled !== 'true') choose(period, back + Number(button.dataset.step));
    });
  }
  for (const button of all('[data-export]')) button.addEventListener('click', EXPORTS[button.dataset.export]);
}

function toggle({ target }) {
  selected[target.value] = target.checked;
  showSums(report !== null && !isEmpty(report));
  chart?.instance.setOption({ legend: { selected } });
}

find('.report-series').append(...series.map(seriesToggle));
find('.report-series').addEventListener('change', toggle);
// Registered after app.js, so the light redraw for paper has already happened.
addEventListener('beforeprint', () => showLegend(true));
addEventListener('afterprint', () => showLegend(false));
listen();
load();
