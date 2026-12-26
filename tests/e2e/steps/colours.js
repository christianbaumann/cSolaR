// The colours of the series: in the charts, under their checkboxes, on the dots and ratio bars.
import { expect } from '@playwright/test';

import { drawn } from './chart.js';
import { Then, When } from './fixtures.js';
import { chooseTheme } from './shell.js';

// Held before a theme change, to compare with.
let before;

function channels(hex) {
  return [1, 3, 5].map((at) => parseInt(hex.slice(at, at + 2), 16));
}

function rgb(hex) {
  const [red, green, blue] = channels(hex);

  return `rgb(${red}, ${green}, ${blue})`;
}

// Enough to tell lighter from darker.
function brightness(hex) {
  const [red, green, blue] = channels(hex);

  return red + green + blue;
}

// Runs in the browser.
const backgroundImage = (element) => element.ownerDocument.defaultView.getComputedStyle(element).backgroundImage;

const power = (page) => page.locator('#widget-power');

// The labels of the power chart add the signs to the name.
async function drawnSeries(widget, name) {
  const { series } = await drawn(widget);

  return series.find((one) => one.name === name || one.name.startsWith(`${name} `));
}

async function expectColour(widget, name, hex) {
  await expect.poll(async () => (await drawnSeries(widget, name)).color).toBe(hex);
  const label = widget.locator('.report-series label').filter({ hasText: new RegExp(`^${name}( |$)`) });
  await expect(label).toHaveCSS('border-bottom-color', rgb(hex));
}

Then('{string} will be drawn and underlined in {word}', async ({ page }, name, hex) => {
  await expectColour(power(page), name, hex);
});

Then('the bar and the underline of {string} will be {word}', async ({ page }, name, hex) => {
  await expectColour(page.locator('#widget-energy'), name, hex);
});

Then('{string} will be an area from zero down to {word} kW', async ({ page }, name, kw) => {
  const { areaStyle, data } = await drawnSeries(power(page), name);

  expect(areaStyle).toBeDefined();
  expect(areaStyle.origin).toBe('auto');
  expect(data).toContain(Number(kw.replace(',', '.')));
});

Then('{string} will be a dashed line without an area', async ({ page }, name) => {
  const { areaStyle, lineStyle } = await drawnSeries(power(page), name);

  expect(lineStyle.type).toBe('dashed');
  expect(areaStyle).toBeUndefined();
});

When('she chooses the theme {string}', async ({ page }, theme) => {
  before = (await drawn(power(page))).series;
  await chooseTheme(page, theme);
});

Then('{string} and {string} will be drawn lighter than before', async ({ page }, first, second) => {
  for (const name of [first, second]) {
    const old = before.find((one) => one.name === name);
    await expect.poll(async () => brightness((await drawnSeries(power(page), name)).color)).toBeGreaterThan(brightness(old.color));
  }
});

Then('{string} will be drawn in {word}', async ({ page }, name, hex) => {
  expect((await drawnSeries(power(page), name)).color).toBe(hex);
});

Then('the dots at {string} will be {word}', async ({ page }, name, hex) => {
  const link = page.locator(`#widget-flow .flow-link[data-of="${name}"]`);

  await expect(link).toBeVisible();
  expect(await link.evaluate(backgroundImage)).toContain(rgb(hex));
});

Then('the bar of {string} will be {word}', async ({ page }, name, hex) => {
  const ratio = page.locator('#widget-stats .stats-ratios div').filter({ has: page.getByText(name, { exact: true }) });

  await expect(ratio.locator('[data-bar]')).toHaveCSS('background-color', rgb(hex));
});
