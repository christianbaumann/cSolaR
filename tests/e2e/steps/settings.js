import { expect } from '@playwright/test';

import { Given, Then, When } from './fixtures.js';
import { change, picture } from './flow.js';
import { logIn } from './shared.js';

// The layout's id by its name.
const LAYOUTS = { Ring: 'ring', Stern: 'star' };
const COMPUTER = { width: 1280, height: 800 };

async function save(page, phone, desktop) {
  await page.getByLabel('Telefon').selectOption({ label: phone });
  await page.getByLabel('Computer').selectOption({ label: desktop });
  await page.getByRole('button', { name: 'Speichern' }).click();
  await page.waitForLoadState();
}

async function choose(page, phone, desktop) {
  await page.goto('settings.php');
  await save(page, phone, desktop);
}

function selected(page, label) {
  return page.getByLabel(label).locator('option:checked');
}

const centre = async (page, name) => {
  const box = await page.getByRole('group', { name, exact: true }).locator('.flow-circle').boundingBox();

  return { x: box.x + box.width / 2, y: box.y + box.height / 2 };
};

Given('Anna had chosen the layout {string}', async ({ page }, name) => choose(page, name, name));

Given('Anna had chosen {string} for the phone and {string} for the computer', async ({ page }, phone, desktop) =>
  choose(page, phone, desktop));

// Playwright reads the dependencies of a step from this pattern.
// eslint-disable-next-line no-empty-pattern
Given('Ben had chosen {string} for the phone and {string} for the computer', async ({}, phone, desktop) => {
  change('choice', 'ben', LAYOUTS[phone], LAYOUTS[desktop]);
});

Given('Anna had used a screen {int} pixels wide', async ({ page }, width) => {
  await page.setViewportSize({ width, height: 800 });
});

When('she saves {string} for the phone and {string} for the computer', async ({ page }, phone, desktop) =>
  save(page, phone, desktop));

// Without cookies and at another size, the browser knows nothing of the first one.
When('she logs in on another computer', async ({ page, account }) => {
  await page.context().clearCookies();
  await page.setViewportSize(COMPUTER);
  await logIn(page, account);
});

Then('the flow picture will be {string}', async ({ page }, name) => {
  await expect(picture(page)).toHaveCount(1);
  await expect(picture(page)).toHaveAttribute('data-layout', LAYOUTS[name]);
});

Then('{string} will be selected for the phone', async ({ page }, name) => {
  await expect(selected(page, 'Telefon')).toHaveText(name);
});

Then('{string} will be selected for the computer', async ({ page }, name) => {
  await expect(selected(page, 'Computer')).toHaveText(name);
});

// The four names stand above, left, right and below, in the order of the step.
const SIDES = [[0, -1], [-1, 0], [1, 0], [0, 1]];

Then('around {string} there will be {string} above, {string} left, {string} right and {string} below',
  async ({ page }, ...names) => {
    const [middle, ...around] = names;
    const house = await centre(page, middle);
    for (const [index, name] of around.entries()) {
      const at = await centre(page, name);
      const side = [Math.sign(Math.round(at.x - house.x)), Math.sign(Math.round(at.y - house.y))];
      expect([name, ...side]).toEqual([name, ...SIDES[index]]);
    }
  });

Then('the picture {} a ring', async ({ page }, ring) => {
  await expect(picture(page).locator('.flow-ring')).toHaveCount(ring === 'will have' ? 1 : 0);
});
