import * as vendored from '../vendor/echarts/echarts.esm.min.js';

const TOKENS = [
  ...['text', 'muted', 'line', 'card'],
  ...['pv', 'house', 'grid', 'battery', 'soc'],
  ...['bar-generated', 'bar-self-consumed', 'bar-fed-in', 'bar-consumption', 'bar-grid-draw'],
];

function themeColors(element) {
  const page = element.ownerDocument;
  const style = page.defaultView.getComputedStyle(page.documentElement);

  return Object.fromEntries(TOKENS.map((name) => [name, style.getPropertyValue(`--${name}`).trim()]));
}

function follow(element, instance, draw) {
  // Merged into the drawing, so zoom and hidden series stay.
  element.ownerDocument.addEventListener('csolar:theme', () => draw(false));
  new element.ownerDocument.defaultView.ResizeObserver(() => instance.resize()).observe(element);
}

// ECharts swallows every wheel turn over a zoomable chart; only Ctrl (and a pinch) is meant for it.
function keepWheelForPage(element) {
  element.addEventListener('wheel', (event) => event.ctrlKey || event.stopPropagation(), { capture: true });
}

/** An ECharts chart in the element; `build` turns the theme colours into its option. */
export function createChart(element, build, echarts = vendored) {
  const instance = echarts.init(element);
  let current = build;
  function draw(replace) {
    instance.setOption(current(themeColors(element)), replace);
  }
  function update(next) {
    current = next;
    draw(true);
  }
  follow(element, instance, draw);
  keepWheelForPage(element);
  draw(true);

  return { instance, update };
}
