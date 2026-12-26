// Fills the devices and links of a flow picture (cSolaR\View\FlowMarkup).
import { chargeWidth } from './flow-model.js';

// Unchanged text stays untouched, so screen readers hear changes only.
export function write(element, text) {
  if (element.textContent !== text) element.textContent = text;
}

function showNode(root, name, node) {
  const element = root.querySelector(`.flow-node[data-node="${name}"]`);
  const part = (className) => element.querySelector(`.flow-${className}`);
  const texts = { value: node.value, unit: node.value === '–' ? '' : 'kW', word: node.word, level: node.level };
  for (const [className, text] of Object.entries(texts)) write(part(className), text);
  const grey = { power: node.stale, word: node.stale, level: node.levelStale };
  for (const [className, stale] of Object.entries(grey)) part(className).classList.toggle('stale', stale);
  part('level').classList.toggle('dated', node.dated);
}

function showCharge(root, { charge, levelStale }) {
  const icon = root.querySelector('.icon-battery');
  icon.style.setProperty('--charge-width', `${chargeWidth(charge)}px`);
  icon.classList.toggle('stale', levelStale);
}

function showLink(root, name, flow) {
  const link = root.querySelector(`.flow-link[data-node="${name}"]`);
  if (!link) return;
  if (flow) link.dataset.flow = flow;
  else delete link.dataset.flow;
}

export function showNodes(root, { nodes }) {
  showCharge(root, nodes.battery);
  for (const [name, node] of Object.entries(nodes)) {
    showNode(root, name, node);
    showLink(root, name, node.flow);
  }
}
