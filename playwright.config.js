import { defineConfig } from '@playwright/test';
import { defineBddConfig } from 'playwright-bdd';

import { webPort } from './tests/e2e/checkout.js';

// serve.py, account.py and change.py inherit it and use the database of the browser tests.
process.env.CSOLAR_SUITE = 'e2e';
const port = Number(process.env.CSOLAR_WEB_PORT || webPort(import.meta.dirname));

// Browser scenarios are tagged @web; untagged feature files belong to pytest-bdd.
const testDir = defineBddConfig({
  features: 'features/**/*.feature',
  steps: 'tests/e2e/steps/**/*.js',
  tags: '@web',
});

export default defineConfig({
  testDir,
  retries: 0,
  // All scenarios share one database.
  workers: 1,
  timeout: 30_000,
  globalTimeout: 600_000,
  expect: { timeout: 5_000 },
  use: { baseURL: `http://127.0.0.1:${port}`, actionTimeout: 10_000, navigationTimeout: 15_000 },
  // A copy of web/ with the test database: the developer's config.php is never used.
  webServer: {
    command: `uv run --locked python -m tests.e2e.serve ${port}`,
    port,
    timeout: 30_000,
    gracefulShutdown: { signal: 'SIGTERM', timeout: 5_000 },
  },
});
