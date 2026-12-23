import { execFileSync } from 'node:child_process';

import { expect } from '@playwright/test';
import { createBdd } from 'playwright-bdd';

import { Given, Then, test, When } from './fixtures.js';

const { Before } = createBdd(test);

// The token tests/e2e/serve.py configures.
const TOKEN = 'unused';
const PASSWORD = 'sonnenblume-2026';
// Twelve 5-minute intervals per hour, 1000 W per kW.
const WATT_INTERVALS_PER_KWH = 12_000;
const INTERVAL = 300_000;
const BEFORE_MIDNIGHT = '23:59:30';

const berlin = (parts) => new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Berlin', ...parts });
const DATE = berlin({ year: 'numeric', month: '2-digit', day: '2-digit' });
const TIME = berlin({ hour: '2-digit', minute: '2-digit', second: '2-digit' });

// This feature starts at the login, so the account and the empty tables come from here.
Before({ tags: '@stats' }, async ({ account }) => {
  execFileSync('uv', ['run', '--locked', 'python', '-m', 'tests.e2e.account', 'anna', PASSWORD], { timeout: 20_000 });
  Object.assign(account, { name: 'anna', password: PASSWORD });
});

function iso(milliseconds) {
  return new Date(milliseconds).toISOString().replace(/\.\d+/, '');
}

// Berlin is one or two hours ahead of UTC. Waits out the last seconds of a day, so that
// what is seeded is still today when it is read.
async function startOfToday() {
  while (TIME.format(new Date()) >= BEFORE_MIDNIGHT) await new Promise((resolve) => setTimeout(resolve, 1000));
  const utcMidnight = Date.parse(`${DATE.format(new Date())}T00:00:00Z`);

  return [1, 2].map((hours) => utcMidnight - hours * 3_600_000).find((start) => TIME.format(start) === '00:00:00');
}

async function ingest(request, data) {
  const response = await request.post('api/ingest.php', { headers: { 'X-Api-Token': TOKEN }, data });
  expect(response.status()).toBe(200);
}

// The feature writes kWh with a decimal comma.
function watts(kwh) {
  return Number(kwh.replace(',', '.')) * WATT_INTERVALS_PER_KWH;
}

// Feed-in and draw are the two signs of one value, so they take an interval each.
Given('these kWh had been measured today', async ({ request }, table) => {
  const [kwh] = table.hashes();
  const start = await startOfToday();
  const first = { pv: watts(kwh.generation), consumption: watts(kwh.consumption), grid: -watts(kwh['feed-in']) };
  const second = { pv: 0, consumption: 0, grid: watts(kwh['grid draw']) };
  await ingest(request, { buckets: [{ time: iso(start), ...first }, { time: iso(start + INTERVAL), ...second }] });
});

Given("the inverter's lifetime counters in kWh had shown", async ({ request }, table) => {
  const [kwh] = table.hashes();
  const totals = {
    pv_kwh: Number(kwh.generation),
    feed_in_kwh: Number(kwh['feed-in']),
    consumption_kwh: Number(kwh.consumption),
    grid_draw_kwh: Number(kwh['grid draw']),
  };
  await ingest(request, { live: { time: iso(Date.now()), totals } });
});

const period = (page, name) => page.locator('#widget-stats').getByRole('button', { name, exact: true });

When('she selects the period {string}', async ({ page }, name) => {
  await period(page, name).click();
});

Then('the period {string} will be selected', async ({ page }, name) => {
  await expect(period(page, name)).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('#widget-stats [aria-pressed="true"]')).toHaveCount(1);
});

Then('the statistics {string} will be {string}', async ({ page }, name, text) => {
  const term = page.locator('#widget-stats dt').getByText(name, { exact: true });
  await expect(term.locator('xpath=following-sibling::dd[not(@aria-hidden)][1]')).toHaveText(text);
});
