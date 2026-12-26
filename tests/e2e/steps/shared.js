import { execFileSync } from 'node:child_process';

import { expect } from '@playwright/test';

import { Given, Then, When } from './fixtures.js';

const DEVICES = { phone: { width: 360, height: 740 }, computer: { width: 1280, height: 800 } };
const PAGES = { Übersicht: './', Berichte: 'reports.php', Einstellungen: 'settings.php' };

export const link = (page, name) => page.getByRole('navigation').getByRole('link', { name });

Given('the account {string} had been created with password {string}', async ({ account }, name, password) => {
  execFileSync('uv', ['run', '--locked', 'python', '-m', 'tests.e2e.account', name, password], { timeout: 20_000 });
  Object.assign(account, { name, password });
});

export async function logIn(page, account) {
  await page.goto('login.php');
  await page.getByLabel('Benutzername').fill(account.name);
  await page.getByLabel('Passwort').fill(account.password);
  await page.getByRole('button', { name: 'Anmelden' }).click();
  await expect(page.getByRole('navigation')).toBeVisible();
}

Given('Anna had logged in', async ({ page, account }) => logIn(page, account));

Given('Anna had opened {string} on a {word}', async ({ page }, name, device) => {
  await page.setViewportSize(DEVICES[device]);
  await page.goto(PAGES[name]);
});

When('Anna opens {string} on a {word}', async ({ page }, name, device) => {
  await page.setViewportSize(DEVICES[device]);
  await page.goto(PAGES[name]);
});

Given('Anna had opened {string}', async ({ page }, name) => {
  await page.goto(PAGES[name]);
});

Given('Anna had used a phone {int} pixels wide', async ({ page }, width) => {
  await page.setViewportSize({ ...DEVICES.phone, width });
});

Given('she had logged out with {string}', async ({ page }, button) => {
  await page.getByRole('button', { name: button }).click();
  await expect(page).toHaveURL(/login\.php$/);
});

When('she selects {string}', async ({ page }, name) => {
  await link(page, name).click();
});

When('she opens {string}', async ({ page }, name) => {
  await page.goto(PAGES[name]);
});

When('she reloads the page', async ({ page }) => {
  await page.reload();
});

When('she goes back in the browser', async ({ page }) => {
  await page.goBack();
});

Then('the login page will be shown', async ({ page }) => {
  await expect(page).toHaveURL(/login\.php$/);
  await expect(page.getByLabel('Passwort')).toBeVisible();
  await expect(page.getByRole('navigation')).toHaveCount(0);
});
