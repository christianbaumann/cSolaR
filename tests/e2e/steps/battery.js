import { expect } from '@playwright/test';

import { Given, Then } from './fixtures.js';
import { send } from './flow.js';

// The width of a full battery in viewBox units of the icon.
const FULL_WIDTH = 168;
const MINUTE = 60_000;

const fill = (page) => page.locator('#widget-flow .icon-battery .flow-fill');

// Runs in the browser.
const colour = (element) => element.ownerDocument.defaultView.getComputedStyle(element).color;

Given('the battery had just been at {int} %', async ({ request, account }, soc) =>
  send(request, account, { battery_soc: soc }));

// Runs in the browser: how far the corner of the element farthest from the circle's middle reaches past it.
const pastCircle = (element) => {
  const circle = element.parentElement.querySelector('.flow-circle').getBoundingClientRect();
  const box = element.getBoundingClientRect();
  const [x, y] = [circle.x + circle.width / 2, circle.y + circle.height / 2];
  const reach = Math.hypot(Math.max(x - box.left, box.right - x), Math.max(y - box.top, box.bottom - y));

  return reach - circle.width / 2;
};

Then('the level at {string} will stand under its icon, inside the circle', async ({ page }, name) => {
  const node = page.getByRole('group', { name, exact: true });
  const level = node.locator('.flow-level');
  await expect(level).toContainText('%');
  // The drawn battery: the icon's box is empty at its lower edge.
  const drawn = await node.locator('.flow-circle .icon path').first().boundingBox();
  expect((await level.boundingBox()).y).toBeGreaterThanOrEqual(drawn.y + drawn.height);
  expect(await level.evaluate(pastCircle)).toBeLessThanOrEqual(0);
});

Given('the battery had been at {int} % {int} minutes ago', async ({ request, account }, soc, minutes) => {
  await send(request, account, { battery_soc: soc }, minutes * MINUTE);
});

Then('the battery icon will be filled to {int} %', async ({ page }, soc) => {
  await expect(fill(page)).toHaveCSS('width', `${(FULL_WIDTH * soc) / 100}px`);
});

Then('the battery icon will be empty', async ({ page }) => {
  await expect(fill(page)).toHaveCSS('width', '0px');
});

Then('the battery icon will be grey', async ({ page }) => {
  const level = page.getByRole('group', { name: 'Batterie', exact: true }).locator('.flow-level');
  await expect(fill(page)).toHaveCSS('fill', await level.evaluate(colour));
});
