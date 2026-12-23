import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

const copies = {
  'echarts.esm.min.js': 'dist/echarts.esm.min.js',
  LICENSE: 'LICENSE',
  NOTICE: 'NOTICE',
};

for (const [vendored, original] of Object.entries(copies)) {
  test(`the vendored ${vendored} is the one of the installed ECharts`, () => {
    const copy = readFileSync(`web/public/assets/vendor/echarts/${vendored}`);

    assert.ok(copy.equals(readFileSync(`node_modules/echarts/${original}`)));
  });
}
