import { expect } from '@playwright/test';

import { Given, Then } from './fixtures.js';
import { link } from './shared.js';

const themeButton = (page) => page.getByRole('button', { name: /^Farbschema/ });

export async function chooseTheme(page, theme) {
  const button = themeButton(page);
  for (const next of ['Hell', 'Dunkel', 'Auto']) {
    await button.click();
    if (next === theme) break;
  }
  await expect(button).toHaveAccessibleName(`Farbschema: ${theme}`);
}

Given('Anna had chosen the theme {string}', async ({ page }, theme) => chooseTheme(page, theme));

Then('{string} will be marked as the current page', async ({ page }, name) => {
  await expect(link(page, name)).toHaveAttribute('aria-current', 'page');
  await expect(page.locator('[aria-current]')).toHaveCount(1);
});

Then('the navigation will be at the {word} of the screen', async ({ page }, position) => {
  const box = await page.getByRole('navigation').boundingBox();
  const middle = box.y + box.height / 2;

  expect(middle > page.viewportSize().height / 2 ? 'bottom' : 'top').toBe(position);
});

Then('the reports {string} and {string} will be shown', async ({ page }, first, second) => {
  await expect(page.getByRole('heading', { level: 2 })).toHaveText([first, second]);
});

Then('the portal will be shown dark', async ({ page }) => {
  // The device itself prefers light, so only the stored choice can make the page dark.
  await expect(page.locator('body')).toHaveCSS('background-color', 'rgb(0, 0, 0)');
  // The bar of an installed app takes its colour from these.
  for (const meta of await page.locator('meta[name="theme-color"]').all()) {
    await expect(meta).toHaveAttribute('content', '#000');
  }
});

Then('the theme button will read {string}', async ({ page }, theme) => {
  await expect(themeButton(page)).toHaveAccessibleName(`Farbschema: ${theme}`);
});

Then('the page will not scroll sideways', async ({ page }) => {
  // Runs in the browser.
  // eslint-disable-next-line no-undef
  const overflow = () => document.documentElement.scrollWidth - document.documentElement.clientWidth;

  expect(await page.evaluate(overflow)).toBe(0);
});
