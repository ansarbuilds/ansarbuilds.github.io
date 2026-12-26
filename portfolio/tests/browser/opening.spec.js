import { test, expect } from '@playwright/test';

/* The opening film: once a visit, always with a way out, never in the way. */
test.use({ storageState: { cookies: [], origins: [] } });
const film = (page) => page.getByRole('region', { name: 'Opening film' });
const title = (page) => page.getByRole('heading', { level: 1 });

test('it can be skipped, and is not played again', async ({ page }) => {
  await page.goto('/');
  // Without a graphics chip (GitHub's runners) the film ends by itself at once,
  // perhaps under the pointer. With one it runs far longer than this waits.
  await page.getByRole('button', { name: 'Skip' }).click({ timeout: 5000 }).catch(() => expect(film(page)).toHaveCount(0, { timeout: 1000 }));
  await expect(film(page)).toHaveCount(0);
  await expect(title(page)).toBeVisible();
  await page.reload();
  await expect(title(page)).toBeVisible();
  await expect(film(page)).toHaveCount(0);
});

test('the Escape key ends it', async ({ page }) => {
  await page.goto('/');
  await expect(film(page)).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(title(page)).toBeVisible();
});

test('it gives way to the page by itself', async ({ page }) => {
  test.setTimeout(60_000);
  await page.goto('/');
  await expect(title(page)).toBeVisible({ timeout: 40_000 });
  await expect(film(page)).toHaveCount(0);
});

test('it stays out of the way of a section link and of reduced motion', async ({ page }) => {
  await page.goto('/#contact');
  await expect(page.locator('#contact')).toBeInViewport();
  await expect(film(page)).toHaveCount(0);
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/work/');
  await page.goto('/');
  await expect(title(page)).toBeVisible();
  await expect(film(page)).toHaveCount(0);
});
