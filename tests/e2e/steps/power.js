import { readFile } from 'node:fs/promises';

import { expect } from '@playwright/test';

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

async function download(page, name) {
  const started = page.waitForEvent('download');
  await button(page, name).click();
  const file = await started;

  return { name: file.suggestedFilename(), content: await readFile(await file.path()) };
}

async function csv(page) {
  const { content } = await download(page, 'CSV');
  const [header, ...rows] = content.toString('utf8').replace('\uFEFF', '').trimEnd().split('\r\n');

  return { header: header.split(';'), rows: rows.map((row) => row.split(';')) };
}

Given('it had been {word} {word}', async ({ page }, date, time) => {
  // All dates of these scenarios are in summer time.
  await page.clock.install({ time: new Date(`${iso(date)}T${time}:00+02:00`) });
});

Given('the house had generated {int} W on {word} at {word}', async ({ request }, pv, date, time) => {
  const data = { buckets: [{ time: new Date(`${iso(date)}T${time}:00+02:00`).toISOString().replace('.000', ''), pv }] };
  const response = await request.post('api/ingest.php', { headers: { 'X-Api-Token': TOKEN }, data });
  expect(response.status()).toBe(200);
});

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

When('she saves the chart as a picture', async ({ page, account }) => {
  account.picture = await download(page, 'PNG');
});

Then('the CSV export will hold {int} W of generation for {word} {word}', async ({ page }, watts, date, time) => {
  const { header, rows } = await csv(page);
  const row = rows.find(([when]) => when === `${date} ${time}`);

  expect(row?.[header.indexOf('Erzeugung (W)')]).toBe(String(watts));
});

Then('the CSV export will have no column for {string}', async ({ page }, series) => {
  const { header } = await csv(page);

  expect(header).toContain('Erzeugung (W)');
  expect(header.filter((name) => name.startsWith(series))).toEqual([]);
});

Then('the CSV export will have no values for {word} {word}', async ({ page }, date, time) => {
  const { rows } = await csv(page);

  expect(rows.map(([when]) => when)).toHaveLength(2);
  expect(rows.map(([when]) => when)).not.toContain(`${date} ${time}`);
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

Then('the export will not be available', async ({ page }) => {
  for (const name of ['CSV', 'PNG', 'Drucken / PDF']) await expect(button(page, name)).toBeDisabled();
});

Then('a PNG picture for {word} will be downloaded', async ({ account }, date) => {
  expect(account.picture.name).toBe(`leistung-${iso(date)}.png`);
  expect(account.picture.content.subarray(1, 4).toString()).toBe('PNG');
});
