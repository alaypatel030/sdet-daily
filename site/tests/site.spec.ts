import { expect, test } from '@playwright/test';

// Test runs never count as visitors in Google Analytics.
test.beforeEach(async ({ context }) => {
  await context.route(/googletagmanager\.com|google-analytics\.com/, (route) => route.abort());
});

test.describe('desktop', () => {
  test.skip(({ isMobile }) => isMobile, 'the phone has its own spec');

  test('the home page says what the course is and starts at day 1', async ({ page }) => {
    await page.goto('./');
    await expect(page.getByRole('heading', { level: 1 })).toHaveText(
      'Learn Playwright with TypeScript, one day at a time.',
    );
    await page.getByRole('link', { name: 'Start with day 1' }).first().click();
    await expect(page).toHaveURL(/day\/001\/$/);
  });

  test('search finds a lesson by a word and opens it with Enter', async ({ page }) => {
    await page.goto('./');
    await page.keyboard.press('/');
    const search = page.getByRole('combobox');
    await expect(search).toBeFocused();
    await search.fill('node');
    await expect(page.getByRole('option').first()).toContainText('What you need');
    await search.press('Enter');
    await expect(page).toHaveURL(/day\/002\/$/);
  });

  test('a theme chosen in settings stays on the next page', async ({ page }) => {
    await page.goto('./');
    await page.getByRole('button', { name: 'Settings' }).first().click();
    await page.getByRole('radio', { name: 'Light' }).check();
    await expect(page.locator('html')).toHaveAttribute('data-theme', 'light');
    await page.goto('./day/002/');
    await expect(page.locator('html')).toHaveAttribute('data-theme', 'light');
  });

  test('marking a day done ticks it and the home page continues from the first day not done', async ({
    page,
  }) => {
    await page.goto('./day/002/');
    const done = page.getByRole('button', { name: 'Mark as done' }).first();
    await done.click();
    await expect(page.getByRole('button', { name: 'Done' }).first()).toHaveAttribute(
      'aria-pressed',
      'true',
    );
    await page.goto('./');
    await expect(page.getByRole('link', { name: 'Continue with day 1' })).toBeVisible();
  });

  test('the levels menu opens, lists all five levels and closes with Escape', async ({ page }) => {
    await page.goto('./');
    const levels = page.getByRole('button', { name: 'Levels' });
    await levels.click();
    await expect(levels).toHaveAttribute('aria-expanded', 'true');
    await expect(
      page.getByRole('navigation', { name: 'Main' }).getByRole('link', { name: /Days \d+–\d+/ }),
    ).toHaveCount(5);
    await page.keyboard.press('Escape');
    await expect(levels).toHaveAttribute('aria-expanded', 'false');
  });

  test('all days filters by a word', async ({ page }) => {
    await page.goto('./days/');
    await page.getByRole('searchbox', { name: 'Find a lesson' }).fill('welcome');
    await expect(page.getByRole('status')).toHaveText('1 day');
    await expect(page.getByRole('link', { name: /Welcome to SDET Daily/ })).toBeVisible();
  });

  test('a day page links to the next day and lists its sections', async ({ page }) => {
    await page.goto('./day/001/');
    await expect(
      page.getByRole('navigation', { name: 'On this page' }).getByRole('link'),
    ).not.toHaveCount(0);
    await page.getByRole('link', { name: /Next.*Day 2/ }).click();
    await expect(page.getByRole('heading', { level: 1 })).toHaveText('What you need');
  });
});

test.describe('watch this lesson', () => {
  test.skip(({ isMobile }) => isMobile, 'the phone has its own spec');

  test('day 1 links each short on YouTube Shorts, Instagram and TikTok', async ({ page }) => {
    await page.goto('./day/001/');
    const watch = page.getByRole('region', { name: 'Watch this lesson' });
    await expect(watch.getByRole('link', { name: 'YouTube Shorts' }).first()).toHaveAttribute(
      'href',
      /^https:\/\/www\.youtube\.com\/shorts\/[\w-]{11}$/,
    );
    await expect(watch.getByRole('link', { name: 'Instagram' }).first()).toHaveAttribute(
      'href',
      /^https:\/\/www\.instagram\.com\/reel\//,
    );
    await expect(watch.getByRole('link', { name: 'TikTok' }).first()).toHaveAttribute(
      'href',
      /^https:\/\/www\.tiktok\.com\/@sdet\.daily\/video\/\d+$/,
    );
  });

  test('a short opens on its platform in a new tab and the course stays open', async ({ page }) => {
    await page.goto('./day/001/');
    const tiktok = page
      .getByRole('region', { name: 'Watch this lesson' })
      .getByRole('link', { name: 'TikTok' })
      .first();
    await expect(tiktok).toHaveAttribute('target', '_blank');
    await expect(tiktok).toHaveAttribute('rel', /noopener/);
    await expect(page.getByRole('link', { name: /Next.*Day 2/ })).not.toHaveAttribute(
      'target',
      '_blank',
    );
  });

  test('usage stats can be turned off in settings', async ({ page }) => {
    await page.goto('./');
    await page.getByRole('button', { name: 'Settings' }).first().click();
    const off = page
      .getByRole('group', { name: /Usage stats/ })
      .getByRole('radio', { name: 'Off' });
    await off.check();
    await page.reload();
    await page.getByRole('button', { name: 'Settings' }).first().click();
    await expect(off).toBeChecked();
  });
});
