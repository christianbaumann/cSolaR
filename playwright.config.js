import { defineConfig } from '@playwright/test';
import { defineBddConfig } from 'playwright-bdd';

const port = Number(process.env.CSOLAR_WEB_PORT ?? 8765);

// Browser scenarios are tagged @web; untagged feature files belong to pytest-bdd.
const testDir = defineBddConfig({
  features: 'features/**/*.feature',
  steps: 'tests/e2e/steps/**/*.js',
  tags: '@web',
});

export default defineConfig({
  testDir,
  retries: 0,
  timeout: 30_000,
  globalTimeout: 600_000,
  expect: { timeout: 5_000 },
  use: { baseURL: `http://127.0.0.1:${port}`, actionTimeout: 10_000, navigationTimeout: 15_000 },
  webServer: { command: `php -S 127.0.0.1:${port} -t web/public`, port, timeout: 10_000 },
});
