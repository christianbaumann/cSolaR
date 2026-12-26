// Sources left, consumers right, joined by bands as wide as their power.
import { showNodes } from '../widgets/flow-nodes.js';
import { BAR_LEFT, BAR_WIDTH, sankeyGeometry } from './sankey-bands.js';

const drawn = new WeakMap();
// The labels set the heights: draws again when one wraps or a hidden picture is shown.
const resized = new ResizeObserver((entries) => {
  for (const root of new Set(entries.map((entry) => entry.target.closest('.flow-picture')))) draw(root);
});

function shape(tag, attributes) {
  const element = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);

  return element;
}

function placeLabels(labels, nodes) {
  for (const label of labels) {
    const { side, top } = nodes[label.dataset.node];
    label.dataset.side = side;
    label.style.top = `${top}px`;
  }
}

function barShape([name, { side, bar }]) {
  const place = { x: BAR_LEFT[side], y: bar.top, width: BAR_WIDTH, height: bar.height };

  return shape('rect', { class: 'sankey-bar', 'data-node': name, ...place });
}

function bandShape({ from, to, d }) {
  return shape('path', { class: 'sankey-band', 'data-from': from, 'data-to': to, d });
}

function draw(root) {
  const labels = [...root.querySelectorAll('.flow-node')];
  const heights = Object.fromEntries(labels.map((label) => [label.dataset.node, label.offsetHeight]));
  const { height, nodes, bands } = sankeyGeometry(drawn.get(root), heights);
  root.style.height = `${height}px`;
  placeLabels(labels, nodes);
  const bars = Object.entries(nodes).filter(([, node]) => node.bar.height).map(barShape);
  root.querySelector('.sankey-bands').replaceChildren(...bands.map(bandShape), ...bars);
}

export function render(root, model) {
  showNodes(root, model);
  // The battery icon fills while it charges, whether or not the bands are known.
  root.querySelector('.flow-node[data-node="battery"]')
    .toggleAttribute('data-charging', model.nodes.battery.flow === 'out');
  drawn.set(root, model.nodes);
  draw(root);
  for (const label of root.querySelectorAll('.flow-node')) resized.observe(label);
}
