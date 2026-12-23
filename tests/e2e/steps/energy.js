import { readFile } from 'node:fs/promises';

import { expect } from '@playwright/test';

import { addDays, germanDate } from '../../../web/public/assets/lib/berlin-time.js';
import { INTERVAL, ingest, iso, startOf, todayDate, WATT_INTERVALS_PER_KWH } from './data.js';
import { Given, Then, When } from './fixtures.js';

const MONTHS = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni',
  'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'];
const HALF_A_DAY = 144;

function widget(page) {
  return page.locator('#widget-energy');
}

function button(page, name) {
  return widget(page).getByRole('button', { name, exact: true });
}

function checkbox(page, name) {
  return widget(page).getByRole('checkbox', { name, exact: true });
}

function sum(page, name) {
  return widget(page).locator('dt').getByText(name, { exact: true });
}

const yesterday = async () => addDays(await todayDate(), -1);
const number = (text) => Number(text.replace(',', '.'));

async function download(page, name) {
  const started = page.waitForEvent('download');
  await button(page, name).click();
  const file = await started;

  return { name: file.suggestedFilename(), content: await readFile(await file.path()) };
}

async function csv(page) {
  const { content } = await download(page, 'CSV');

  return content.toString('utf8').replace('\uFEFF', '').trimEnd().split('\r\n').map((line) => line.split(';'));
}

Given('these kWh had been recorded for yesterday', async ({ request }, table) => {
  const [kwh] = table.hashes();
  const day = {
    date: await yesterday(),
    pv_kwh: Number(kwh.generation),
    feed_in_kwh: Number(kwh['feed-in']),
    consumption_kwh: Number(kwh.consumption),
    grid_draw_kwh: Number(kwh['grid draw']),
  };
  await ingest(request, { days: [day] });
});

Given('{word} kWh had been generated yesterday', async ({ request }, kwh) => {
  await ingest(request, { days: [{ date: await yesterday(), pv_kwh: number(kwh) }] });
});

// Today counts from its intervals, the finished days from their recorded values.
Given('{int} kWh had been generated on each of the last {int} days', async ({ request }, kwh, count) => {
  const today = await todayDate();
  const days = Array.from({ length: count - 1 }, (unused, back) => ({ date: addDays(today, -back - 1), pv_kwh: kwh }));
  const bucket = { time: iso(startOf(today)), pv: kwh * WATT_INTERVALS_PER_KWH };
  await ingest(request, { days, buckets: [bucket] });
});

Given('{int} kWh had been generated in the previous month', async ({ request }, kwh) => {
  const lastDay = addDays(`${(await todayDate()).slice(0, 8)}01`, -1);
  await ingest(request, { days: [{ date: lastDay, pv_kwh: kwh }] });
});

Given('{word} kWh of PV had been generated on each of three days of the previous month', async ({ request }, kwh) => {
  const lastDay = addDays(`${(await todayDate()).slice(0, 8)}01`, -1);
  const days = [0, 1, 2].map((back) => ({ date: addDays(lastDay, -back), pv_kwh: number(kwh) }));
  await ingest(request, { days });
});

Given('only half of yesterday had been measured', async ({ request }) => {
  const start = startOf(await yesterday());
  const measured = { pv: 1000, consumption: 500, grid: -500 };
  const buckets = Array.from({ length: HALF_A_DAY }, (unused, slot) => ({ time: iso(start + slot * INTERVAL), ...measured }));
  await ingest(request, { buckets });
});

Given('she had chosen the energy period {string}', async ({ page }, name) => button(page, name).click());

When('she chooses the energy period {string}', async ({ page }, name) => button(page, name).click());

When('she goes one period back', async ({ page }) => button(page, 'Zurück').click());

When('she unticks the energy value {string}', async ({ page }, name) => checkbox(page, name).uncheck());

When('she shows only the energy value {string}', async ({ page }, shown) => {
  for (const box of await widget(page).getByRole('checkbox').all()) await box.uncheck();
  await checkbox(page, shown).check();
});

When('she saves the energy chart as a picture', async ({ page, account }) => {
  account.picture = await download(page, 'PNG');
});

Then('the energy sum {string} will be {string}', async ({ page }, name, text) => {
  await expect(sum(page, name).locator('xpath=following-sibling::dd[1]')).toHaveText(text);
});

Then('the energy sums will be', async ({ page }, table) => {
  const expected = table.raw().flatMap(([name, text]) => [name, text]);

  await expect(widget(page).locator('dl :is(dt, dd)')).toHaveText(expected);
});

Then('the energy sums will not list {string}', async ({ page }, name) => {
  await expect(sum(page, 'Erzeugung')).toBeVisible();
  await expect(sum(page, name)).toHaveCount(0);
});

Then('the energy chart will have {int} bars', async ({ page }, count) => {
  await expect(widget(page).getByRole('img').locator('canvas')).toBeVisible();

  expect(await csv(page)).toHaveLength(count + 1);
});

Then('the previous month will be shown', async ({ page }) => {
  const [year, month] = addDays(`${(await todayDate()).slice(0, 8)}01`, -1).split('-');

  await expect(widget(page).locator('.report-date')).toHaveText(`${MONTHS[month - 1]} ${year}`);
  // The keyboard stays where it was, although there is no earlier month to go to.
  await expect(button(page, 'Zurück')).toBeFocused();
});

Then('the energy report will note {string}', async ({ page }, text) => {
  await expect(widget(page).locator('.report-note')).toHaveText(text);
  // Paper tells it too.
  await page.emulateMedia({ media: 'print' });
  await expect(widget(page).locator('.report-note')).toBeVisible();
});

Then('the energy report will say {string}', async ({ page }, text) => {
  await expect(widget(page).getByRole('status')).toHaveText(text);
});

Then('the energy export will not be available', async ({ page }) => {
  for (const name of ['CSV', 'PNG', 'Drucken / PDF']) await expect(button(page, name)).toBeDisabled();
});

Then('the energy CSV will list {word} generated for yesterday and no other energy', async ({ page }, kwh) => {
  const date = germanDate(await yesterday());

  expect(await csv(page)).toEqual([['Zeitraum', 'Erzeugung (kWh)', 'Hinweis'], [date, kwh, expect.any(String)]]);
});

Then("a PNG picture of yesterday's energy will be downloaded", async ({ account }) => {
  expect(account.picture.name).toBe(`energie-${await yesterday()}.png`);
  expect(account.picture.content.subarray(1, 4).toString()).toBe('PNG');
});
