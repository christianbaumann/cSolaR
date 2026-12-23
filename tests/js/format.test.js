import assert from 'node:assert/strict';
import { test } from 'node:test';

import { formatDate, formatNumber, formatTime } from '../../web/public/assets/lib/format.js';

test('numbers are German with fixed decimals', () => {
  assert.equal(formatNumber(1234.5, 2), '1.234,50');
  assert.equal(formatNumber(7.45), '7');
});

test('a value that rounds to nothing has no minus sign', () => {
  assert.deepEqual([formatNumber(-0.4), formatNumber(-0), formatNumber(-0.04, 1)], ['0', '0', '0,0']);
  assert.equal(formatNumber(-0.6), '-1');
});

test('an unknown number is a dash', () => {
  for (const unknown of [null, undefined, Number.NaN, Infinity]) {
    assert.equal(formatNumber(unknown, 1), '–');
  }
});

test('times and dates are those of Berlin, in summer and winter', () => {
  assert.equal(formatTime('2026-07-01T22:30:00Z'), '00:30');
  assert.equal(formatDate('2026-07-01T22:30:00Z'), '02.07.2026');
  assert.equal(formatTime('2026-12-01T22:30:00Z'), '23:30');
});

test('an unknown time or date is a dash', () => {
  for (const unknown of [null, undefined, '', 'gestern']) {
    assert.deepEqual([formatTime(unknown), formatDate(unknown)], ['–', '–']);
  }
});
