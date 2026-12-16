import { defineConfig, devices } from '@playwright/test';

// The website itself: header, search, settings, progress and the day pages, tested on the built _site in all
// three engines. Build first: python3 build.py
export default defineConfig({
  testDir: './site/tests',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: 0,
  reporter: process.env.CI ? [['list'], ['html', { open: 'never' }]] : 'list',
  use: { baseURL: 'http://127.0.0.1:4173/' },
  webServer: {
    command: 'python3 -m http.server 4173 --bind 127.0.0.1 -d _site',
    url: 'http://127.0.0.1:4173/',
    reuseExistingServer: !process.env.CI,
    stdout: 'ignore',
  },
  projects: [
    { name: 'chromium', testIgnore: /phone\.spec\.ts/, use: { ...devices['Desktop Chrome'] } },
    { name: 'firefox', testIgnore: /phone\.spec\.ts/, use: { ...devices['Desktop Firefox'] } },
    { name: 'webkit', testIgnore: /phone\.spec\.ts/, use: { ...devices['Desktop Safari'] } },
    { name: 'phone', use: { ...devices['Pixel 7'] }, testMatch: /phone\.spec\.ts/ },
  ],
});
