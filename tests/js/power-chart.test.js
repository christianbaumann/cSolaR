import assert from 'node:assert/strict';
import { test } from 'node:test';

import { showForExport } from '../../web/public/assets/lib/chart.js';
import { legendPatch, option } from '../../web/public/assets/widgets/power-chart.js';
import { series } from '../../web/public/assets/widgets/power-model.js';

test('the legend of a picture names the shown series only', () => {
  const selected = Object.fromEntries(series.map((one) => [one.label, one.key === 'pv']));

  assert.deepEqual(legendPatch(true, 1000, selected).legend, { show: true, data: ['Erzeugung'] });
});

test('gaps are not bridged and a lone value gets a dot', () => {
  const slots = [0, 1, 2].map((slot) => Date.parse('2026-06-21T10:00:00Z') + slot * 300_000);
  const buckets = [{ time: '2026-06-21T10:00:00Z', pv: 1000 }];
  const [pv] = option({ slots, buckets, selected: {} }, {}).series;

  assert.equal(pv.connectNulls, undefined);
  assert.deepEqual(pv.data, [1, null, null]);
  assert.equal(pv.symbolSize(1, { dataIndex: 0 }), 5);
});

test('a finger swiping over the chart scrolls the page', () => {
  const [inside] = option({ slots: [0], buckets: [], selected: {} }, {}).dataZoom;

  assert.equal(inside.preventDefaultMouseMove, false);
});

test('the tooltip tells the repeated hour apart, the axis stays short', () => {
  const slots = [0, 12].map((slot) => Date.parse('2025-10-26T00:00:00Z') + slot * 300_000);
  const { xAxis } = option({ slots, buckets: [], selected: {} }, {});

  // The tooltip is headed by the category, the axis by its formatted label.
  assert.deepEqual(xAxis.data, ['02:00 MESZ', '02:00 MEZ']);
  assert.deepEqual(xAxis.data.map(xAxis.axisLabel.formatter), ['02:00', '02:00']);
});

test('a picture or paper shows the legend and no cursor', () => {
  const done = [];
  const instance = {
    getWidth: () => 1000,
    dispatchAction: (action) => done.push(action.type),
    setOption: (patch) => done.push(patch.legend.show),
  };

  showForExport(instance, legendPatch(true, 1000, {}));
  showForExport(instance, legendPatch(false, 1000, {}));

  assert.deepEqual(done, ['hideTip', 'updateAxisPointer', true, false]);
});
