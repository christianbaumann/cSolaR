// The steps of the flow layout "Sammelschiene".
import { expect } from '@playwright/test';

import { Then } from './fixtures.js';
import { heading, linkOf, node, picture } from './flow.js';

const middleY = (box) => box.y + box.height / 2;

// 1 for below the bus, -1 for above it.
async function sideOfBus(page, name) {
  const bus = await picture(page).locator('.flow-bus').boundingBox();
  const circle = await node(page, name).locator('.flow-circle').boundingBox();

  return Math.sign(middleY(circle) - middleY(bus));
}

async function expectSide(page, names, side) {
  for (const name of names) expect([name, await sideOfBus(page, name)]).toEqual([name, side]);
}

Then('{string} and {string} will stand above the bus', async ({ page }, ...names) => expectSide(page, names, -1));

Then('{string}, {string} and {string} will stand below the bus', async ({ page }, ...names) =>
  expectSide(page, names, 1));

Then('the dots at {string} will move {} the bus', async ({ page }, name, way) => {
  const link = linkOf(page, name);
  await expect(link).toBeVisible();
  // A link without a colour would run unseen.
  await expect(link).not.toHaveCSS('background-image', 'none');
  // From above, towards the bus is down; from below it is up.
  const down = (way === 'towards' ? -1 : 1) * (await sideOfBus(page, name));
  expect(await link.evaluate(heading)).toEqual([0, down]);
});

Then('the dots at {string} will stand still', async ({ page }, name) => {
  const link = linkOf(page, name);
  await expect(link).toBeVisible();
  expect(await link.evaluate((element) => element.getAnimations().length)).toBe(0);
});
