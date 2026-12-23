// The flow widget: fills #widget-flow and the status in the header.
import { getJson } from '../lib/api.js';
import { chargeWidth, flowModel } from './flow-model.js';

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

// Unchanged text stays untouched, so screen readers hear changes only.
function write(element, text) {
  if (element.textContent !== text) element.textContent = text;
}

function showNode(name, node) {
  const element = widget.querySelector(`.flow-node[data-node="${name}"]`);
  const part = (className) => element.querySelector(`.flow-${className}`);
  const texts = { value: node.value, unit: node.value === '–' ? '' : 'kW', word: node.word, level: node.level };
  for (const [className, text] of Object.entries(texts)) write(part(className), text);
  const grey = { power: node.stale, word: node.stale, level: node.levelStale };
  for (const [className, stale] of Object.entries(grey)) part(className).classList.toggle('stale', stale);
  part('level').classList.toggle('dated', node.dated);
}

function showCharge({ charge, levelStale }) {
  const icon = widget.querySelector('.icon-battery');
  icon.style.setProperty('--charge-width', `${chargeWidth(charge)}px`);
  icon.classList.toggle('stale', levelStale);
}

function showLink(name, flow) {
  const link = widget.querySelector(`.flow-link[data-node="${name}"]`);
  if (!link) return;
  if (flow) link.dataset.flow = flow;
  else delete link.dataset.flow;
}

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
  showCharge(model.nodes.battery);
  for (const [name, node] of Object.entries(model.nodes)) {
    showNode(name, node);
    showLink(name, node.flow);
  }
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
