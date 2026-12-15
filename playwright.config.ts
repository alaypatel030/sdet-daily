import { defineConfig, devices } from '@playwright/test';

// Every lesson's code lives in days/NNN/*.spec.ts and runs here, on every pull request and before every publish.
export default defineConfig({
  testDir: './days',
  testMatch: '**/*.spec.ts',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: 0,
  reporter: process.env.CI ? [['list'], ['html', { open: 'never' }]] : 'list',
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
});
