import assert from 'node:assert/strict';
import { test } from 'node:test';

import { statsModel } from '../../web/public/assets/widgets/stats-model.js';

const figures = (values) => ({
  generated_kwh: null,
  fed_in_kwh: null,
  self_consumed_kwh: null,
  grid_draw_kwh: null,
  consumption_kwh: null,
  autarky: null,
  self_consumption: null,
  ...values,
});

test('one decimal below 1000, none from 1000', () => {
  const { texts } = statsModel(figures({ generated_kwh: 999.94, fed_in_kwh: 999.96, grid_draw_kwh: 4128, consumption_kwh: 16.7, autarky: 82.04 }));

  assert.equal(texts.generated_kwh, '999,9 kWh');
  assert.equal(texts.fed_in_kwh, '1.000 kWh');
  assert.equal(texts.grid_draw_kwh, '4.128 kWh');
  assert.equal(texts.consumption_kwh, '16,7 kWh');
  assert.equal(texts.autarky, '82 %');
});

test('unknown is a dash without unit and an empty bar', () => {
  const { texts, bars, note } = statsModel(figures({}));

  assert.deepEqual(new Set(Object.values(texts)), new Set(['–']));
  assert.deepEqual(bars, { autarky: 0, self_consumption: 0 });
  assert.equal(note, '');
});

test('the note names the time of today and gaps', () => {
  const until = '2026-06-01T12:05:00Z';

  assert.equal(statsModel(figures({ until, gaps: false })).note, 'Stand 14:05');
  assert.equal(statsModel(figures({ until, gaps: true })).note, 'Stand 14:05 · Daten lückenhaft');
  assert.equal(statsModel(figures({ gaps: true })).note, 'Daten lückenhaft');
});
