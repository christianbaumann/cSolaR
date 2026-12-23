import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

const copies = {
  'echarts.esm.min.js': 'echarts/dist/echarts.esm.min.js',
  LICENSE: 'echarts/LICENSE',
  NOTICE: 'echarts/NOTICE',
  // LICENSE points to this one, and the bundle holds zrender, which asks for its own notice.
  'licenses/LICENSE-d3': 'echarts/licenses/LICENSE-d3',
  'LICENSE-zrender': 'zrender/LICENSE',
};

for (const [vendored, original] of Object.entries(copies)) {
  test(`the vendored ${vendored} is the one of the installed ECharts`, () => {
    const copy = readFileSync(`web/public/assets/vendor/echarts/${vendored}`);

    assert.ok(copy.equals(readFileSync(`node_modules/${original}`)));
  });
}
