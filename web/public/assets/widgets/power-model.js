// What the power widget shows, without the page.
import { addDays, germanDate } from '../lib/berlin-time.js';

export const series = [
  { key: 'pv', label: 'Erzeugung', color: 'pv', unit: 'W' },
  { key: 'consumption', label: 'Hausverbrauch', color: 'text', unit: 'W' },
  { key: 'grid', label: 'Netz (+ Bezug / − Einspeisung)', color: 'grid', unit: 'W' },
  { key: 'battery', label: 'Batterie (+ Entladen / − Laden)', color: 'battery', unit: 'W' },
  { key: 'battery_soc', label: 'Ladestand', color: 'muted', unit: '%', dashed: true },
];

export function range(day, days) {
  return { from: addDays(day, 1 - days), to: day };
}

export function rangeText({ from, to }) {
  return from === to ? germanDate(to) : `${germanDate(from)} – ${germanDate(to)}`;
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
