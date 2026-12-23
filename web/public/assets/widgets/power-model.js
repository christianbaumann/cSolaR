// What the power widget shows and exports, without the page.
import { addDays, germanDate, timeZone } from '../lib/berlin-time.js';
import { formatDate, formatTime } from '../lib/format.js';

export const series = [
  { key: 'pv', label: 'Erzeugung', color: 'pv', unit: 'W' },
  { key: 'consumption', label: 'Hausverbrauch', color: 'text', unit: 'W' },
  { key: 'grid', label: 'Netz (+ Bezug / − Einspeisung)', color: 'grid', unit: 'W' },
  { key: 'battery', label: 'Batterie (+ Entladen / − Laden)', color: 'battery', unit: 'W' },
  { key: 'battery_soc', label: 'Ladestand', color: 'muted', unit: '%' },
];

export function range(day, days) {
  return { from: addDays(day, 1 - days), to: day };
}

export function rangeText({ from, to }) {
  return from === to ? germanDate(to) : `${germanDate(from)} – ${germanDate(to)}`;
}

export function fileName({ from, to }, extension) {
  return `leistung-${from === to ? to : `${from}_${to}`}.${extension}`;
}

/** One value per slot in kW or %, null where nothing is known. */
export function values(slots, buckets, { key, unit }) {
  const stored = new Map(buckets.map((bucket) => [Date.parse(bucket.time), bucket[key]]));
  const scale = unit === 'W' ? 1000 : 1;

  return slots.map((slot) => {
    const value = stored.get(slot);

    return Number.isFinite(value) ? value / scale : null;
  });
}

/** A value without neighbours draws no line, so it needs a dot. */
export function isolated(data, index) {
  return (data[index - 1] ?? null) === null && (data[index + 1] ?? null) === null;
}

function row(bucket, shown) {
  const instant = Date.parse(bucket.time);
  const when = `${formatDate(instant)} ${formatTime(instant)}`;

  return [when, timeZone(instant), ...shown.map(({ key }) => bucket[key])];
}

export function table(buckets, shown) {
  const header = ['Zeit', 'Zeitzone', ...shown.map(({ label, unit }) => `${label} (${unit})`)];

  return { header, rows: buckets.map((bucket) => row(bucket, shown)) };
}
