import assert from 'node:assert/strict';
import { test } from 'node:test';

import {
  barName, fileName, gapText, isEmpty, noteText, periodText, series, shortName, sumText, table,
} from '../../web/public/assets/widgets/energy-model.js';

const NONE = { generated: null, self_consumed: null, fed_in: null, consumption: null, grid_draw: null };
const BARS = [
  { key: '2026-12-21', values: { ...NONE, generated: 20.5 }, gaps: 0 },
  { key: '2026-12-22', values: { ...NONE, generated: 0 }, gaps: 1 },
];

function only(...keys) {
  return series.filter((one) => keys.includes(one.key));
}

test('the period is named as the household reads it', () => {
  function text(period, from, to) {
    return periodText({ period, from, to });
  }

  assert.equal(text('yesterday', '2026-12-22', '2026-12-22'), '22.12.2026');
  assert.equal(text('week', '2026-12-28', '2027-01-03'), '28.12.2026 – 03.01.2027');
  assert.equal(text('month', '2026-03-01', '2026-03-31'), 'März 2026');
  assert.equal(text('year', '2026-01-01', '2026-12-31'), '2026');
  assert.equal(text('total', '2025-06-15', '2026-12-23'), 'Summe der erfassten Tage');
});

test('a bar is a day, a month or a year', () => {
  assert.deepEqual(['2026-12-21', '2026-03', '2026'].map(barName), ['21.12.2026', 'März 2026', '2026']);
  assert.deepEqual(['2026-12-21', '2026-03', '2026'].map(shortName), ['21.12.', 'Mär', '2026']);
});

test('a gap is told for a day, counted for a month or year', () => {
  assert.equal(gapText('day', 0), '');
  assert.equal(gapText('day', 3), 'Daten lückenhaft');
  assert.equal(gapText('month', 1), '1 Tag lückenhaft');
  assert.equal(gapText('year', 4), '4 Tage lückenhaft');
});

test('a period without any value has no gap note', () => {
  const sums = { ...NONE, generated: 1 };

  assert.equal(noteText({ unit: 'day', bars: BARS, sums }), 'Daten lückenhaft');
  assert.equal(noteText({ unit: 'day', bars: BARS, sums: NONE }), '');
  assert.equal(noteText(null), '');
});

test('unknown is never zero', () => {
  assert.equal(sumText(null), '–');
  assert.equal(sumText(0), '0,0 kWh');
  assert.equal(sumText(1234.5), '1.234,5 kWh');
});

test('a period is empty only without any value', () => {
  assert.equal(isEmpty({ sums: NONE }), true);
  assert.equal(isEmpty({ sums: { ...NONE, grid_draw: 0 } }), false);
});

test('the export holds the shown series of every bar with its gaps', () => {
  const { header, rows } = table({ unit: 'day', bars: BARS }, only('generated', 'consumption'));

  assert.deepEqual(header, ['Zeitraum', 'Erzeugung (kWh)', 'Verbrauch (kWh)', 'Hinweis']);
  assert.deepEqual(rows, [['21.12.2026', 20.5, null, ''], ['22.12.2026', 0, null, 'Daten lückenhaft']]);
});

test('the file name names the shown days', () => {
  assert.equal(fileName({ from: '2026-12-22', to: '2026-12-22' }, 'png'), 'energie-2026-12-22.png');
  assert.equal(fileName({ from: '2026-12-01', to: '2026-12-31' }, 'csv'), 'energie-2026-12-01_2026-12-31.csv');
});
