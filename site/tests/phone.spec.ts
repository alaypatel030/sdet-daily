import { expect, test } from '@playwright/test';

// Test runs never count as visitors in Google Analytics.
test.beforeEach(async ({ context }) => {
  await context.route(/googletagmanager\.com|google-analytics\.com/, (route) => route.abort());
});

test('on a phone the menu opens as a drawer with every main link', async ({ page }) => {
  await page.goto('./');
  await page.getByRole('button', { name: 'Open the menu' }).click();
  const menu = page.getByRole('dialog', { name: 'Menu' });
  await expect(menu.getByRole('link', { name: 'All days' })).toBeVisible();
  await menu.getByRole('link', { name: 'Start here' }).click();
  await expect(page).toHaveURL(/day\/001\/$/);
});

test('on a phone the course outline opens from the day page', async ({ page }) => {
  await page.goto('./day/002/');
  await page.getByRole('button', { name: 'Course outline' }).click();
  await expect(
    page
      .getByRole('dialog', { name: 'Course outline' })
      .getByRole('link', { name: /What you need/ }),
  ).toBeVisible();
});
