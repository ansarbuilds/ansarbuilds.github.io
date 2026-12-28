import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests/browser',
  webServer: { command: 'npm run dev -- --host 127.0.0.1', url: 'http://127.0.0.1:5173', reuseExistingServer: !process.env.CI },
  // The opening film is skipped, as for a visitor who has skipped it before;
  // opening.spec.js clears that.
  use: { baseURL: 'http://127.0.0.1:5173', storageState: { cookies: [], origins: [{ origin: 'http://127.0.0.1:5173', localStorage: [{ name: 'ab-opening-journey', value: 'skip' }] }] } },
  // Real Google Chrome, not Playwright's own Chromium, so WebGL and the
  // fonts render as visitors see them. (GitHub's runners have it.)
  projects: [
    { name: 'desktop', use: { ...devices['Desktop Chrome'], channel: 'chrome' } },
    { name: 'mobile', use: { ...devices['iPhone 13'], defaultBrowserType: 'chromium', channel: 'chrome' } },
  ],
});
