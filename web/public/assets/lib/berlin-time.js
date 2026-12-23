// Calendar dates ('YYYY-MM-DD') and instants as the household sees them, whatever zone the browser is in.
import { formatDate, formatTime } from './format.js';

const SLOT_MS = 300_000;
const HOUR_MS = 3_600_000;
const ZONE = new Intl.DateTimeFormat('de-DE', { timeZone: 'Europe/Berlin', timeZoneName: 'short' });

export const germanDate = (date) => date.split('-').reverse().join('.');

export function addDays(date, days) {
  return new Date(Date.parse(date) + days * 24 * HOUR_MS).toISOString().slice(0, 10);
}

export function today(now = Date.now()) {
  return formatDate(now).split('.').reverse().join('-');
}

// Berlin is one or two hours ahead of UTC, and its clock never changes at midnight.
function midnight(date) {
  const summer = Date.parse(date) - 2 * HOUR_MS;

  return formatTime(summer) === '00:00' ? summer : summer + HOUR_MS;
}

/** The starts of all 5-minute intervals from the first to the last date. */
export function slots(from, to) {
  const start = midnight(from);
  const count = (midnight(addDays(to, 1)) - start) / SLOT_MS;

  return Array.from({ length: count }, (unused, slot) => start + slot * SLOT_MS);
}

/** MEZ or MESZ. */
export function timeZone(instant) {
  return ZONE.formatToParts(instant).find((part) => part.type === 'timeZoneName').value;
}
