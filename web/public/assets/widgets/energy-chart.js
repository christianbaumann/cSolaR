// The ECharts option of the energy chart.
import { formatNumber } from '../lib/format.js';
import { barName, gapText, series, shortName } from './energy-model.js';

const GAPS = 'Daten lückenhaft';

// A bar with missing data is pale and dashed.
function gapStyle(colors) {
  return { opacity: 0.45, borderType: 'dashed', borderWidth: 1, borderColor: colors.text };
}

function bars({ key, label, color }, report, colors) {
  const data = report.bars.map(({ values, gaps }) => ({
    value: values[key],
    ...(gaps ? { itemStyle: gapStyle(colors) } : {}),
  }));

  return { type: 'bar', name: label, color: colors[color], barGap: '0%', data };
}

// Shades the whole slot, on its own axis so that it takes no room from the bars.
function shade({ bars }, colors) {
  const data = bars.map(({ gaps }) => (gaps ? 1 : null));
  const look = { barWidth: '100%', itemStyle: { color: colors.muted, opacity: 0.25 }, z: 1 };
  const off = { silent: true, tooltip: { show: false } };

  return { type: 'bar', name: GAPS, data, xAxisIndex: 1, yAxisIndex: 1, ...look, ...off };
}

function categories({ unit, bars }, colors) {
  const names = bars.map(({ key, gaps }) => (gaps ? `${barName(key)} (${gapText(unit, gaps)})` : barName(key)));
  const short = new Map(bars.map(({ key }, index) => [names[index], shortName(key)]));
  const look = { color: colors.muted, hideOverlap: true, alignMaxLabel: 'right' };
  const axisLabel = { ...look, formatter: (name) => short.get(name) };

  return { type: 'category', data: names, axisLabel };
}

function energyAxis(colors) {
  const text = { color: colors.muted };
  const splitLine = { lineStyle: { color: colors.line, opacity: 0.5 } };

  return { type: 'value', name: 'kWh', nameTextStyle: text, axisLabel: text, splitLine };
}

function axes(report, colors) {
  const labelled = categories(report, colors);
  const under = { type: 'category', data: labelled.data, show: false, axisPointer: { show: false } };
  const full = { type: 'value', min: 0, max: 1, show: false };

  return { xAxis: [labelled, under], yAxis: [energyAxis(colors), full] };
}

// The wheel alone keeps scrolling the page; a pinch or Ctrl and the wheel zoom.
const ZOOM = [
  { type: 'inside', zoomOnMouseWheel: 'ctrl', preventDefaultMouseMove: false, xAxisIndex: [0, 1] },
  { type: 'slider', bottom: 4, height: 24, xAxisIndex: [0, 1] },
];

const kwh = (value) => `${formatNumber(value, 1)} kWh`;

function frame(colors, selected) {
  const look = { backgroundColor: colors.card, textStyle: { color: colors.text } };
  const tooltip = { trigger: 'axis', confine: true, valueFormatter: kwh, ...look };

  return {
    animation: false,
    textStyle: { color: colors.text },
    grid: { top: 32, right: 4, bottom: 36, left: 4, containLabel: true },
    // Shown only in pictures and on paper; on screen the checkboxes are the legend.
    legend: { show: false, bottom: 0, selected, textStyle: { color: colors.text } },
    ...{ tooltip, dataZoom: ZOOM },
  };
}

function hasGaps({ bars }) {
  return bars.some(({ gaps }) => gaps);
}

/** What the legend of a picture or of paper names. */
export function legendNames(report, selected) {
  const names = series.map(({ label }) => label).filter((label) => selected[label]);

  return hasGaps(report) ? [...names, GAPS] : names;
}

/** `selected` maps a series label to whether it is shown. */
export function option({ report, selected }, colors) {
  const drawn = series.map((one) => bars(one, report, colors));
  if (hasGaps(report)) drawn.push(shade(report, colors));

  return { ...frame(colors, selected), ...axes(report, colors), series: drawn };
}
