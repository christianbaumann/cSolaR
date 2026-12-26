import { expect } from '@playwright/test';

import { drawn, expectOrder } from './chart.js';
import { Given, Then, When } from './fixtures.js';

// The token tests/e2e/serve.py configures.
const TOKEN = 'unused';

function widget(page) {
  return page.locator('#widget-power');
}

function button(page, name) {
  return widget(page).getByRole('button', { name, exact: true });
}

function iso(german) {
  return german.split('.').reverse().join('-');
}

async function open(page) {
  await page.goto('reports.php');
  await expect(widget(page).locator('[data-state]')).not.toHaveAttribute('data-state', 'loading');
}

// Typed digit by digit: every digit of the year already makes a valid date.
async function choose(page, german) {
  const field = widget(page).getByLabel('Tag', { exact: true });
  const [day, month, year] = german.split('.');
  // The browser of the tests takes month, day, year.
  await field.focus();
  await page.keyboard.type(month + day + year);
  await expect(field).toHaveValue(iso(german));
}

// What the chart holds at the interval; its category names the day only if it spans several.
async function held(page, date, time) {
  const { labels, series } = await drawn(widget(page));
  const inDays = `${date.slice(0, 6)} ${time}`;
  const index = labels.findIndex((label) => label.startsWith(inDays) || label.startsWith(time));

  return series.find((one) => one.name === 'Erzeugung').data[index];
}

Given('it had been {word} {word}', async ({ page }, date, time) => {
  // All dates of these scenarios are in summer time.
  await page.clock.install({ time: new Date(`${iso(date)}T${time}:00+02:00`) });
});

async function sendBucket(request, date, time, values) {
  const at = new Date(`${iso(date)}T${time}:00+02:00`).toISOString().replace('.000', '');
  const data = { buckets: [{ time: at, ...values }] };
  const response = await request.post('api/ingest.php', { headers: { 'X-Api-Token': TOKEN }, data });
  expect(response.status()).toBe(200);
}

Given('the house had generated {int} W on {word} at {word}', async ({ request }, pv, date, time) =>
  sendBucket(request, date, time, { pv }));

// Feed-in is negative grid power.
Given('the house had fed {int} W into the grid on {word} at {word}', async ({ request }, watts, date, time) =>
  sendBucket(request, date, time, { grid: -watts }));

Given('the website had stopped delivering power values', async ({ page }) => {
  await page.route('**/api/power.php*', (route) => route.abort());
});

Given('Anna had opened the reports', async ({ page }) => open(page));

When('Anna opens the reports', async ({ page }) => open(page));

Given('she had chosen the day {word}', async ({ page }, date) => choose(page, date));

When('she chooses the day {word}', async ({ page }, date) => choose(page, date));

When('she chooses {string}', async ({ page }, name) => button(page, name).click());

When('she hides {string}', async ({ page }, series) => {
  await widget(page).getByRole('checkbox', { name: series }).uncheck();
});

Then('the chart will hold {int} W of generation for {word} {word}', async ({ page }, watts, date, time) => {
  await expect.poll(() => held(page, date, time)).toBe(watts / 1000);
});

Then('the chart will not show {string}', async ({ page }, series) => {
  const { selected } = await drawn(widget(page));
  const hidden = Object.keys(selected).filter((name) => !selected[name]);

  expect(hidden).toEqual([expect.stringContaining(series)]);
});

Then('the chart will have a gap at {word} {word}', async ({ page }, date, time) => {
  expect(await held(page, date, time)).toBeNull();
});

Then('the chart will show {word}', async ({ page }, date) => {
  await expect(widget(page).locator('.report-date')).toHaveText(date);
  await expect(widget(page).getByRole('img', { name: `Leistung ${date}` }).locator('canvas')).toBeVisible();
});

Then('the reports will say {string}', async ({ page }, text) => {
  await expect(widget(page).getByRole('status')).toHaveText(text);
});

Then('the reports will not say {string}', async ({ page }, text) => {
  await expect(widget(page).getByText(text)).toHaveCount(0);
});

Then('the reports will offer no export', async ({ page }) => {
  await expect(widget(page).locator('canvas').first()).toBeVisible();
  await expect(page.getByRole('button', { name: /CSV|PNG|PDF/ })).toHaveCount(0);
});

Then('the power report will show its chart, then its series', async ({ page }) => {
  await expectOrder(widget(page), '.report-chart', '.report-series');
});

Then('only the underline of {string} will be dashed', async ({ page }, series) => {
  const underlines = await widget(page).locator('.report-series label').evaluateAll((labels) =>
    labels.map((label) => [label.textContent, label.ownerDocument.defaultView.getComputedStyle(label).borderBottomStyle]));

  expect(underlines.length).toBeGreaterThan(1);
  for (const [name, style] of underlines) expect([name, style]).toEqual([name, name === series ? 'dashed' : 'solid']);
});

Then('every series will be {int} to {int} pixels high', async ({ page }, least, most) => {
  const labels = page.locator('.report-series label');
  await expect(labels.first()).toBeVisible();
  for (const label of await labels.all()) {
    const { height } = await label.boundingBox();
    expect(height).toBeGreaterThanOrEqual(least);
    expect(height).toBeLessThanOrEqual(most);
  }
});
