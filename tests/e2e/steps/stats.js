import { expect } from '@playwright/test';

import { INTERVAL, ingest, iso, startOf, todayDate, WATT_INTERVALS_PER_KWH } from './data.js';
import { Given, Then, When } from './fixtures.js';

// The feature writes kWh with a decimal comma.
function watts(kwh) {
  return Number(kwh.replace(',', '.')) * WATT_INTERVALS_PER_KWH;
}

// Feed-in and draw are the two signs of one value, so they take an interval each.
Given('these kWh had been measured today', async ({ request }, table) => {
  const [kwh] = table.hashes();
  const start = startOf(await todayDate());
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

Then('{string} will stand below the four figures, as wide as two of them', async ({ page }, name) => {
  const tiles = page.locator('#widget-stats .stats-amounts > div');
  await expect(tiles).toHaveCount(5);
  await expect(tiles.last().locator('dt')).toHaveText(name);
  const [first, second, third, fourth, last] = await Promise.all((await tiles.all()).map((tile) => tile.boundingBox()));
  expect(last.y).toBeGreaterThanOrEqual(Math.max(third.y + third.height, fourth.y + fourth.height));
  expect(last.x).toBeCloseTo(first.x, 0);
  expect(last.x + last.width).toBeCloseTo(second.x + second.width, 0);
});
