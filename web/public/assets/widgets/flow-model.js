// What the flow picture shows for the values of api/live.php: texts and flags, no DOM.
import { DEADBAND_WATTS } from '../lib/flow-split.js';
import { formatDate, formatNumber, formatTime } from '../lib/format.js';

const STALE_AFTER_SECONDS = 120;
const WATTS_PER_KW = 1000;
const UNKNOWN = '–';
// The fill of the battery icon, in units of its viewBox. A low charge stays visible.
const FULL_WIDTH = 168;
const MIN_WIDTH = 8;

// The direction seen from the house and its name, by the sign of the value.
const GRID = { positive: ['in', 'Bezug'], negative: ['out', 'Einspeisung'] };
const BATTERY = { positive: ['in', 'Entladen'], negative: ['out', 'Laden'] };

/** `elapsed` are the seconds since the values were read, `now` the browser's time. */
export function flowModel(values, elapsed, now) {
  const read = reader(values, elapsed);
  const status = statusOf(Object.keys(values), read, now);
  const nodes = nodesOf(read, now);
  if (status.state !== 'online') Object.values(nodes).forEach((node) => Object.assign(node, { flow: null, watts: null }));
  const fault = status.state === 'fault' ? read('faults').value.join(', ') : '';

  return { status, fault, nodes };
}

// A missing value is never stale and never 0: it is unknown.
function reader(values, elapsed) {
  return (field) => {
    const { value = null, time = null, age = 0 } = values[field] ?? {};

    return { value, time, stale: value !== null && age + elapsed > STALE_AFTER_SECONDS };
  };
}

// The car has its own source: only the other values tell whether the house still sends.
function statusOf(fields, read, now) {
  const house = fields.filter((field) => !field.startsWith('car.')).map(read);
  const last = house.map((entry) => entry.time).sort().at(-1);
  if (house.every((entry) => entry.stale)) return offline(last, now);
  const faults = read('faults');
  // A reported fault holds until an empty list arrives, however old the report gets.
  const faulty = faults.value?.length > 0;
  const [state, name] = faulty ? ['fault', 'Störung'] : ['online', 'Online'];

  return { state, text: `${name} · ${when(last, now)}` };
}

function offline(last, now) {
  return { state: 'offline', text: last ? `Offline · zuletzt ${when(last, now)}` : 'Offline' };
}

function when(time, now) {
  const day = formatDate(time);

  return day === formatDate(now) ? formatTime(time) : `${day} ${formatTime(time)}`;
}

function nodesOf(read, now) {
  return {
    solar: oneWay(read('pv'), 'in'),
    house: house(read),
    grid: twoWay(read('grid'), GRID),
    battery: battery(read),
    car: car(read, now),
  };
}

// `watts` is the signed power to draw with: null if unknown, old or not online.
function power({ value, stale }) {
  const known = Number.isFinite(value);
  const text = known ? formatNumber(Math.abs(value) / WATTS_PER_KW, 2) : UNKNOWN;
  const watts = known && !stale ? value : null;

  return { value: text, watts, stale, flow: null, word: '', level: '', levelStale: false, dated: false };
}

function oneWay(entry, flow) {
  const moves = !entry.stale && entry.value >= DEADBAND_WATTS;

  return { ...power(entry), flow: moves ? flow : null };
}

function twoWay(entry, directions) {
  const node = power(entry);
  if (!(Math.abs(entry.value ?? 0) >= DEADBAND_WATTS)) return node;
  const [flow, word] = entry.value > 0 ? directions.positive : directions.negative;

  return { ...node, word, flow: entry.stale ? null : flow };
}

// The charge point is part of the consumption. Both fresh, or both old from one reading, belong together.
function house(read) {
  const used = read('consumption');
  const charged = read('car.power');
  const matching = used.stale === charged.stale && (!used.stale || used.time === charged.time);
  if (used.value === null || charged.value === null || !matching) return oneWay(used, 'out');

  return oneWay({ ...used, value: Math.max(0, used.value - charged.value) }, 'out');
}

function percent(value) {
  return `${formatNumber(value)} %`;
}

/** How far the battery icon is filled; empty if the charge is 0 or unknown. */
export function chargeWidth(charge) {
  return charge ? Math.max(MIN_WIDTH, (FULL_WIDTH * charge) / 100) : 0;
}

function battery(read) {
  const node = twoWay(read('battery'), BATTERY);
  const soc = read('battery_soc');
  if (soc.value === null) return { ...node, charge: null };

  return { ...node, charge: soc.value, level: percent(soc.value), levelStale: soc.stale };
}

function carState(connected, charging) {
  if (connected === false) return 'Nicht verbunden';
  if (charging === true) return 'Lädt';

  return connected === true ? 'Verbunden' : UNKNOWN;
}

// An unplugged car sends no charge level, so the last one is shown with its time.
function car(read, now) {
  const connected = read('car.connected').value;
  const word = carState(connected, read('car.charging').value);
  const node = { ...oneWay(read('car.power'), 'out'), word };
  const soc = read('car.soc');
  if (soc.value === null) return node;
  const dated = soc.stale || connected === false;
  const level = percent(soc.value) + (dated ? ` · ${when(soc.time, now)}` : '');

  return { ...node, level, dated, levelStale: soc.stale };
}
