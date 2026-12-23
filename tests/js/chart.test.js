import assert from 'node:assert/strict';
import { test } from 'node:test';

import { createChart } from '../../web/public/assets/lib/chart.js';

function fakePage(tokens) {
  const page = Object.assign(new EventTarget(), {
    documentElement: {},
    getComputedStyle: () => ({ getPropertyValue: (name) => tokens[name] ?? '' }),
    ResizeObserver: class {
      constructor(callback) {
        page.resize = callback;
      }

      observe() {}
    },
  });
  page.defaultView = page;

  return page;
}

function setUp() {
  const tokens = { '--text': ' #111 ' };
  const drawn = [];
  const replaced = [];
  const instance = { resized: 0, setOption: (option, replace) => drawn.push(option) && replaced.push(replace) };
  instance.resize = () => (instance.resized += 1);
  const page = fakePage(tokens);

  const element = Object.assign(new EventTarget(), { ownerDocument: page });

  return { element, echarts: { init: () => instance }, page, tokens, drawn, replaced, instance };
}

test('a chart is drawn with the theme colours and again after a theme change', () => {
  const { element, echarts, page, tokens, drawn } = setUp();
  createChart(element, (colors) => ({ color: colors.text }), echarts);

  tokens['--text'] = '#eee';
  page.dispatchEvent(new Event('csolar:theme'));

  assert.deepEqual(drawn, [{ color: '#111' }, { color: '#eee' }]);
});

test('a theme change keeps what the reader zoomed or hid', () => {
  const { element, echarts, page, replaced } = setUp();
  createChart(element, () => ({}), echarts);

  page.dispatchEvent(new Event('csolar:theme'));

  assert.deepEqual(replaced, [true, false]);
});

test('new data replaces the drawing', () => {
  const { element, echarts, drawn } = setUp();
  const chart = createChart(element, () => ({ series: 1 }), echarts);

  chart.update(() => ({ series: 2 }));

  assert.deepEqual(drawn.at(-1), { series: 2 });
});

test('a chart follows the size of its element', () => {
  const { element, echarts, page, instance } = setUp();
  createChart(element, () => ({}), echarts);

  page.resize();

  assert.equal(instance.resized, 1);
});

test('the picture of a chart has the card colour behind it', () => {
  const { element, echarts, tokens } = setUp();
  const init = () => ({ ...echarts.init(), getDataURL: (options) => options.backgroundColor });
  tokens['--card'] = '#fff';

  assert.equal(createChart(element, () => ({}), { init }).toPng(), '#fff');
});

test('the wheel alone is kept from the chart, so the page scrolls', () => {
  const { element, echarts } = setUp();
  const stopped = [];
  createChart(element, () => ({}), echarts);

  for (const ctrlKey of [false, true]) {
    const wheel = Object.assign(new Event('wheel'), { ctrlKey, stopPropagation: () => stopped.push(ctrlKey) });
    element.dispatchEvent(wheel);
  }

  assert.deepEqual(stopped, [false]);
});
