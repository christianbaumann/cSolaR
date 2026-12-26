// Dots on the paths from each source to its consumers, split by lib/flow-split.js.
import { splitPower } from '../lib/flow-split.js';
import { showNodes } from '../widgets/flow-nodes.js';

export function render(root, model) {
  showNodes(root, model);
  const running = new Set(splitPower(model.nodes).map(({ from, to }) => `${from}>${to}`));
  for (const dots of root.querySelectorAll('.direct-dots')) {
    dots.toggleAttribute('data-flow', running.has(dots.dataset.path));
  }
  // The battery icon fills while it charges, whether or not the paths are known.
  root.querySelector('.flow-node[data-node="battery"]')
    .toggleAttribute('data-charging', model.nodes.battery.flow === 'out');
}
