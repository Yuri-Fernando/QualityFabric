import { defineConfig, devices } from '@playwright/test';

const externalBaseURL = process.env.BASE_URL;
const baseURL = externalBaseURL ?? 'http://127.0.0.1:8000';
const python = process.platform === 'win32' ? 'py -3.10' : 'python';
export default defineConfig({
  testDir: './tests',
  testMatch: '**/*.spec.ts',
  fullyParallel: true,
  timeout: 60_000,
  expect: { timeout: 7_000 },
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 2 : undefined,
  reporter: [ ['list'], ['html', { open: 'never' }], ['junit', { outputFile: 'reports/junit-playwright.xml' }], ['json', { outputFile: 'reports/playwright-results.json' }] ],
  use: {
    baseURL,
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    extraHTTPHeaders: { 'X-API-Key': process.env.DEMO_API_KEY ?? 'demo-local-key' },
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'firefox', use: { ...devices['Desktop Firefox'] } },
    { name: 'webkit', use: { ...devices['Desktop Safari'] } },
  ],
  webServer: externalBaseURL ? undefined : {
    command: python + ' -m uvicorn apps.demo_crm.main:app --port 8000 --host 127.0.0.1',
    url: baseURL + '/api/v1/health',
    reuseExistingServer: !process.env.CI,
    timeout: 120_000,
    env: {
      DEMO_API_KEY: process.env.DEMO_API_KEY ?? 'demo-local-key',
      TEST_MODE: '1',
      DATABASE_URL: process.env.DATABASE_URL ?? 'sqlite:///./qualityfabric-e2e.db',
    },
  },
  outputDir: 'test-results',
});
