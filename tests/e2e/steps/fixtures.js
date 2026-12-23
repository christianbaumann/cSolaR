import { test as base, createBdd } from 'playwright-bdd';

export const test = base.extend({
  // The account the running scenario created.
  // Playwright reads the dependencies of a fixture from this pattern.
  // eslint-disable-next-line no-empty-pattern
  account: async ({}, use) => use({}),
  // Scenarios tagged @abroad run in a browser outside Germany.
  timezoneId: async ({ $tags }, use) => use($tags.includes('@abroad') ? 'America/New_York' : undefined),
});

export const { Given, When, Then } = createBdd(test);
