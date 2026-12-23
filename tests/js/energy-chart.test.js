import assert from 'node:assert/strict';
import { test } from 'node:test';

import { legendNames, option } from '../../web/public/assets/widgets/energy-chart.js';

const VALUES = { generated: 2, self_consumed: 1, fed_in: 1, consumption: null, grid_draw: null };
const REPORT = {
  unit: 'day',
  bars: [{ key: '2026-12-21', values: VALUES, gaps: 0 }, { key: '2026-12-22', values: VALUES, gaps: 1 }],
};
const SELECTED = { Erzeugung: true, Verbrauch: false };

// Ticking then changes only the legend, so the zoom stays.
test('the legend hides the unticked series, unknown is no bar', () => {
  const { series, legend } = option({ report: REPORT, selected: SELECTED }, {});

  assert.equal(legend.selected, SELECTED);
  assert.deepEqual(series[3].data.map((bar) => bar.value), [null, null]);
});

test('a bar with a gap looks different', () => {
  const [generated] = option({ report: REPORT, selected: SELECTED }, { text: '#000' }).series;

  assert.equal(generated.data[0].itemStyle, undefined);
  assert.equal(generated.data[1].itemStyle.borderType, 'dashed');
});

// Axis labels get dropped on narrow screens and paper, so the slot itself is shaded.
test('every gap slot is shaded, even without values or a label', () => {
  const { series, xAxis, yAxis, dataZoom } = option({ report: REPORT, selected: SELECTED }, {});
  const shade = series.at(-1);

  assert.equal(shade.name, 'Daten lückenhaft');
  assert.deepEqual(shade.data, [null, 1]);
  assert.deepEqual([shade.xAxisIndex, shade.yAxisIndex, shade.barWidth], [1, 1, '100%']);
  assert.deepEqual(xAxis[1].data, xAxis[0].data);
  assert.equal(yAxis[1].max, 1);
  assert.deepEqual(dataZoom.map((zoom) => zoom.xAxisIndex), [[0, 1], [0, 1]]);
  assert.deepEqual(xAxis[0].data.map(xAxis[0].axisLabel.formatter), ['21.12.', '22.12.']);
});

test('the legend of a picture explains the shading only where there is some', () => {
  const complete = { ...REPORT, bars: [REPORT.bars[0]] };

  assert.deepEqual(legendNames(REPORT, SELECTED), ['Erzeugung', 'Daten lückenhaft']);
  assert.deepEqual(legendNames(complete, SELECTED), ['Erzeugung']);
  assert.equal(option({ report: complete, selected: SELECTED }, {}).series.length, 5);
});
