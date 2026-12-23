// The ECharts option of the power chart.
import { timeZone } from '../lib/berlin-time.js';
import { formatDate, formatNumber, formatTime } from '../lib/format.js';
import { isolated, series, values } from './power-model.js';

function axisLabels(slots) {
  const severalDays = formatDate(slots[0]) !== formatDate(slots.at(-1));
  function label(slot) {
    const day = severalDays ? `${formatDate(slot).slice(0, 6)} ` : '';

    return `${day}${formatTime(slot)} ${timeZone(slot)}`;
  }

  return slots.map(label);
}

// The tooltip keeps the zone, which tells the repeated hour apart.
function withoutZone(label) {
  return label.slice(0, label.lastIndexOf(' '));
}

function tooltipValue(unit) {
  const decimals = unit === '%' ? 0 : 2;
  const shown = unit === '%' ? '%' : 'kW';

  return { valueFormatter: (value) => `${formatNumber(value, decimals)} ${shown}` };
}

// Every symbol must be offered, or an isolated value may get no dot.
const LINE = { type: 'line', showAllSymbol: true, symbol: 'circle' };

function dots(data) {
  return (value, { dataIndex }) => (isolated(data, dataIndex) ? 5 : 0);
}

function line(one, data, colors) {
  const [yAxisIndex, type] = one.unit === '%' ? [1, 'dashed'] : [0, 'solid'];

  return {
    ...LINE,
    name: one.label,
    data,
    yAxisIndex,
    color: colors[one.color],
    lineStyle: { width: 1.5, type },
    ...{ symbolSize: dots(data), tooltip: tooltipValue(one.unit) },
  };
}

function valueAxis(name, colors, extra) {
  const text = { color: colors.muted };
  const split = { lineStyle: { color: colors.line, opacity: 0.5 } };

  return { type: 'value', name, nameTextStyle: text, axisLabel: text, splitLine: split, ...extra };
}

function axes(slots, colors) {
  const ends = { alignMinLabel: 'left', alignMaxLabel: 'right' };
  const labels = { color: colors.muted, hideOverlap: true, formatter: withoutZone, ...ends };

  return {
    xAxis: { type: 'category', data: axisLabels(slots), boundaryGap: false, axisLabel: labels },
    yAxis: [
      valueAxis('kW', colors),
      valueAxis('%', colors, { min: 0, max: 100, splitLine: { show: false } }),
    ],
  };
}

// The wheel alone keeps scrolling the page; a pinch or Ctrl and the wheel zoom.
const ZOOM = [
  { type: 'inside', zoomOnMouseWheel: 'ctrl', preventDefaultMouseMove: false },
  { type: 'slider', bottom: 4, height: 24 },
];

function frame(colors, selected) {
  const tooltip = { trigger: 'axis', confine: true, backgroundColor: colors.card, textStyle: { color: colors.text } };

  return {
    animation: false,
    textStyle: { color: colors.text },
    grid: { top: 32, right: 4, bottom: 36, left: 4, containLabel: true },
    // Shown only in pictures and on paper; on screen the checkboxes are the legend.
    legend: { show: false, bottom: 0, selected, textStyle: { color: colors.text } },
    ...{ tooltip, dataZoom: ZOOM },
  };
}

/** `selected` maps a series label to whether it is shown. */
export function option({ slots, buckets, selected }, colors) {
  const lines = series.map((one) => line(one, values(slots, buckets, one), colors));

  return { ...frame(colors, selected), ...axes(slots, colors), series: lines };
}

/** Merged into the drawing for a picture or for paper, and taken back afterwards. */
export function legendPatch(shown, width, selected) {
  // The legend wraps into several lines on a phone.
  const room = width < 600 ? 100 : 56;

  return {
    legend: { show: shown, data: series.map(({ label }) => label).filter((label) => selected[label]) },
    grid: { bottom: shown ? room : 36 },
    dataZoom: [{}, { show: !shown }],
  };
}

export function showForExport(instance, shown, selected) {
  if (shown) {
    // A touch or a resting mouse leaves the cursor line behind.
    instance.dispatchAction({ type: 'hideTip' });
    instance.dispatchAction({ type: 'updateAxisPointer', currTrigger: 'leave' });
  }
  instance.setOption(legendPatch(shown, instance.getWidth(), selected));
}
