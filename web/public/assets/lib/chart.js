import * as vendored from '../vendor/echarts/echarts.esm.min.js';

const TOKENS = ['text', 'muted', 'line', 'card', 'pv', 'battery', 'grid'];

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

function handle(element, instance) {
  const toPng = () => instance.getDataURL({ pixelRatio: 2, backgroundColor: themeColors(element).card });

  return { instance, toPng };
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

  return { ...handle(element, instance), update };
}

/** A patch that shows the legend for a picture or paper, and takes it back afterwards. */
export function exportPatch(shown, width, names) {
  // The legend wraps into several lines on a phone.
  const room = width < 600 ? 100 : 56;

  return {
    legend: { show: shown, data: names },
    grid: { bottom: shown ? room : 36 },
    dataZoom: [{}, { show: !shown }],
  };
}

export function showForExport(instance, patch) {
  if (patch.legend.show) {
    // A touch or a resting mouse leaves the cursor line behind.
    instance.dispatchAction({ type: 'hideTip' });
    instance.dispatchAction({ type: 'updateAxisPointer', currTrigger: 'leave' });
  }
  instance.setOption(patch);
}
