import assert from 'node:assert/strict';
import { test } from 'node:test';

import { isolated, range, rangeText, fileName, series, table, values } from '../../web/public/assets/widgets/power-model.js';

const SLOTS = [0, 1, 2].map((slot) => Date.parse('2026-06-21T10:00:00Z') + slot * 300_000);
const BUCKETS = [
  { time: '2026-06-21T10:00:00Z', pv: 3512, consumption: null, grid: -1500, battery: 0, battery_soc: 55 },
  { time: '2026-06-21T10:10:00Z', pv: 0, consumption: 400, grid: null, battery: null, battery_soc: null },
];
function only(key) {
  return series.filter((one) => one.key === key);
}

test('two days are the chosen one and the day before', () => {
  assert.deepEqual(range('2026-06-19', 1), { from: '2026-06-19', to: '2026-06-19' });
  assert.deepEqual(range('2026-06-19', 2), { from: '2026-06-18', to: '2026-06-19' });
});

test('the date and the file name name the shown days', () => {
  assert.equal(rangeText(range('2026-06-19', 1)), '19.06.2026');
  assert.equal(rangeText(range('2026-06-19', 2)), '18.06.2026 – 19.06.2026');
  assert.equal(fileName(range('2026-06-19', 1), 'png'), 'leistung-2026-06-19.png');
  assert.equal(fileName(range('2026-06-19', 2), 'csv'), 'leistung-2026-06-18_2026-06-19.csv');
});

test('a missing interval or value is a gap, a measured zero is not', () => {
  assert.deepEqual(values(SLOTS, BUCKETS, only('pv')[0]), [3.512, null, 0]);
  assert.deepEqual(values(SLOTS, BUCKETS, only('consumption')[0]), [null, null, 0.4]);
  assert.deepEqual(values(SLOTS, BUCKETS, only('battery_soc')[0]), [55, null, null]);
});

test('a value between gaps is isolated', () => {
  assert.deepEqual([0, 1, 2].map((index) => isolated([1, null, 2], index)), [true, false, true]);
  assert.deepEqual([0, 1].map((index) => isolated([1, 2], index)), [false, false]);
});

test('the export holds the shown series of the stored intervals in watts and German time', () => {
  const { header, rows } = table(BUCKETS, [...only('pv'), ...only('grid'), ...only('battery_soc')]);

  assert.deepEqual(header, ['Zeit', 'Zeitzone', 'Erzeugung (W)', 'Netz (+ Bezug / − Einspeisung) (W)', 'Ladestand (%)']);
  assert.deepEqual(rows, [
    ['21.06.2026 12:00', 'MESZ', 3512, -1500, 55],
    ['21.06.2026 12:10', 'MESZ', 0, null, null],
  ]);
});
