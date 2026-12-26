// The flow widget: fills #widget-flow and the status in the header.
import { getJson } from '../lib/api.js';
import { flowModel } from './flow-model.js';
import { write } from './flow-nodes.js';

const POLL_MS = 15_000;
const MS_PER_SECOND = 1000;

const widget = document.getElementById('widget-flow');
const status = document.createElement('span');
status.className = 'flow-status';
status.setAttribute('role', 'status');
document.getElementById('header-status').append(status);

let values = {};
let readAt = clocks();
let reading = false;

function clocks() {
  return { monotonic: performance.now(), device: Date.now() };
}

// The monotonic clock may stand still while the device sleeps, the device clock may be set back:
// the longer time of the two never makes old values young.
function secondsSinceRead() {
  const now = clocks();

  return Math.max(now.monotonic - readAt.monotonic, now.device - readAt.device) / MS_PER_SECOND;
}

// Each picture on the page is drawn by the module of its layout.
const pictures = await Promise.all([...widget.querySelectorAll('.flow-picture')].map(async (root) => {
  const layout = await import(`../flow/${root.dataset.layout}.js`);

  return (model) => layout.render(root, model);
}));

function showHead({ status: shown, fault }) {
  status.dataset.state = shown.state;
  write(status, shown.text);
  const line = widget.querySelector('.flow-fault');
  write(line, fault);
  line.hidden = !fault;
}

function render() {
  const model = flowModel(values, secondsSinceRead(), Date.now());
  showHead(model);
  for (const draw of pictures) draw(model);
}

async function load() {
  try {
    ({ values } = await getJson('api/live.php'));
    readAt = clocks();
  } catch (error) {
    console.warn('Live values not read', error);
  }
}

async function refresh() {
  if (reading || document.hidden) return;
  reading = true;
  await load();
  reading = false;
  render();
}

// Renders first: values age even while the website does not answer.
function tick() {
  if (document.hidden) return;
  render();
  refresh();
}

setInterval(tick, POLL_MS);
document.addEventListener('visibilitychange', tick);
refresh();
