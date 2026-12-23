import assert from 'node:assert/strict';
import { test } from 'node:test';

import { toCsv } from '../../web/public/assets/lib/download.js';

test('CSV opens in a German spreadsheet', () => {
  const csv = toCsv(['Zeit', 'PV (W)'], [['00:05', 1234.5], ['00:10', null]]);

  assert.equal(csv, '﻿Zeit;PV (W)\r\n00:05;1234,5\r\n00:10;\r\n');
});

test('text with a separator, quote or line break is quoted', () => {
  assert.equal(toCsv(['a;b', 'say "x"'], [['1\n2', -3]]), '﻿"a;b";"say ""x"""\r\n"1\n2";-3\r\n');
});

test('text that a spreadsheet would run as a formula stays text', () => {
  const row = ['=1+1', '+49', '-x', '@cmd', '\tx', '\rx', -3];

  assert.equal(toCsv([], [row]), '\uFEFF\r\n\'=1+1;\'+49;\'-x;\'@cmd;\'\tx;"\'\rx";-3\r\n');
});
