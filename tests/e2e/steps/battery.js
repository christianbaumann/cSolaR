import { expect } from '@playwright/test';

import { Given, Then } from './fixtures.js';
import { send } from './flow.js';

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
