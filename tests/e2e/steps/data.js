// What the scenarios that start at the login share: the account and the measurements.
import { execFileSync } from 'node:child_process';

import { expect } from '@playwright/test';
import { createBdd } from 'playwright-bdd';

import { test } from './fixtures.js';

const { Before } = createBdd(test);

// The token tests/e2e/serve.py configures.
const TOKEN = 'unused';
const PASSWORD = 'sonnenblume-2026';
const BEFORE_MIDNIGHT = '23:59:30';
// Twelve 5-minute intervals per hour, 1000 W per kW.
export const WATT_INTERVALS_PER_KWH = 12_000;
export const INTERVAL = 300_000;

const berlin = (parts) => new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Berlin', ...parts });
const DATE = berlin({ year: 'numeric', month: '2-digit', day: '2-digit' });
const TIME = berlin({ hour: '2-digit', minute: '2-digit', second: '2-digit' });

// These features start at the login, so the account and the empty tables come from here.
Before({ tags: '@stats or @energy' }, async ({ account }) => {
  execFileSync('uv', ['run', '--locked', 'python', '-m', 'tests.e2e.account', 'anna', PASSWORD], { timeout: 20_000 });
  Object.assign(account, { name: 'anna', password: PASSWORD });
});

export function iso(milliseconds) {
  return new Date(milliseconds).toISOString().replace(/\.\d+/, '');
}

// Waits out the last seconds of a day, so that what is seeded is still today when it is read.
export async function todayDate() {
  while (TIME.format(new Date()) >= BEFORE_MIDNIGHT) await new Promise((resolve) => setTimeout(resolve, 1000));

  return DATE.format(new Date());
}

// Berlin is one or two hours ahead of UTC.
export function startOf(date) {
  const utcMidnight = Date.parse(`${date}T00:00:00Z`);

  return [1, 2].map((hours) => utcMidnight - hours * 3_600_000).find((start) => TIME.format(start) === '00:00:00');
}

export async function ingest(request, data) {
  const response = await request.post('api/ingest.php', { headers: { 'X-Api-Token': TOKEN }, data });
  expect(response.status()).toBe(200);
}
