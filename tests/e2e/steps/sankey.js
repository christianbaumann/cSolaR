import { expect } from '@playwright/test';

import { Given, Then, When } from './fixtures.js';
import { picture, send } from './flow.js';

// The node of a band by its name.
const NODES = { Solar: 'solar', Haus: 'house', Auto: 'car', Batterie: 'battery', Netz: 'grid' };

const node = (page, name) => page.getByRole('group', { name, exact: true });

function bandsTo(page, name) {
  return picture(page).locator(`.sankey-band[data-to="${NODES[name]}"]`);
}

Given('the house had also sent these watts {int} minutes ago', async ({ request, account }, minutes, table) => {
  const [{ consumption, battery, grid }] = table.hashes();
  const values = { consumption: Number(consumption), battery: Number(battery), grid: Number(grid) };
  await send(request, account, values, minutes * 60_000);
});

async function expectLeftOf(page, lefts, rights) {
  for (const left of lefts) {
    const one = await node(page, left).boundingBox();
    for (const right of rights) {
      const other = await node(page, right).boundingBox();
      expect(one.x + one.width, `${left} left of ${right}`).toBeLessThanOrEqual(other.x);
    }
  }
}

Then('{string} will stand left of {string}, {string}, {string} and {string}', async ({ page }, left, ...rights) =>
  expectLeftOf(page, [left], rights));

Then('{string} and {string} will stand left of {string}', async ({ page }, one, other, right) =>
  expectLeftOf(page, [one, other], [right]));

// Runs in the browser: how many screen pixels of the band's right end are filled. Finds the band
// itself: a redraw replaces it, so one found in an earlier call may be detached by now.
const thickness = (root, to) => {
  const band = root.querySelector(`.sankey-band[data-to="${to}"]`);
  const box = band.getBBox();
  const { DOMPoint } = band.ownerDocument.defaultView;
  const x = box.x + box.width - 0.1;
  const step = 0.1;
  let filled = 0;
  for (let y = box.y; y <= box.y + box.height; y += step) {
    if (band.isPointInFill(new DOMPoint(x, y))) filled += step;
  }

  return filled * band.getScreenCTM().d;
};

const widthTo = async (page, name) => {
  await expect(bandsTo(page, name)).toHaveCount(1);

  return picture(page).evaluate(thickness, NODES[name]);
};

Then('the bands from widest to narrowest will lead to {string}, {string}, {string}, {string}', async ({ page }, ...names) => {
  await expect(picture(page).locator('.sankey-band')).toHaveCount(names.length);
  const widths = [];
  for (const name of names) widths.push(await widthTo(page, name));
  expect(widths).toEqual([...widths].sort((one, other) => other - one));
  expect(new Set(widths).size).toBe(names.length);
});

Then('the band to {string} will be at least {int} pixels wide', async ({ page }, name, pixels) => {
  expect(await widthTo(page, name)).toBeGreaterThanOrEqual(pixels);
});

Then('{string} will show {string} and {string}', async ({ page }, name, one, other) => {
  await expect(node(page, name)).toContainText(one);
  await expect(node(page, name)).toContainText(other);
});

Then('there will be no band to {string}', async ({ page }, name) => {
  await expect(picture(page).locator('.sankey-band').first()).toBeAttached();
  await expect(bandsTo(page, name)).toHaveCount(0);
});

Then('there will be no bands', async ({ page }) => {
  await expect(picture(page).locator('.sankey-band')).toHaveCount(0);
});

When('she widens the window to {int} pixels', async ({ page }, width) => {
  await page.setViewportSize({ width, height: 800 });
});

// Runs in the browser: the labels that cover another one.
function covering(labels) {
  const boxes = labels.map((label) => [label.dataset.node, label.getBoundingClientRect()]);

  return boxes.filter(([name, one]) => boxes.some(([other, two]) =>
    name !== other && one.left < two.right && two.left < one.right && one.top < two.bottom && two.top < one.bottom))
    .map(([name]) => name);
}

Then('the labels of the flow picture will stand apart', async ({ page }) => {
  await expect(picture(page)).toHaveAttribute('data-layout', 'sankey');
  await expect.poll(() => picture(page).locator('.flow-node').evaluateAll(covering)).toEqual([]);
});
