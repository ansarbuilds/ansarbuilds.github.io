import { test, expect } from '@playwright/test';

/* The opening film: once a visit, always with a way out, never in the way. */
test.use({ storageState: { cookies: [], origins: [] } });
const film = (page) => page.getByRole('region', { name: 'Opening film' });
const title = (page) => page.getByRole('heading', { level: 1 });

test('it can be skipped, and is not played again', async ({ page }) => {
  await page.goto('/');
  // A browser that can't play the film opens the page at once, perhaps under
  // the pointer. One that can runs far longer than this waits.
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

test('a nudge leaves it playing, a refresh starts it over, a scroll ends it', async ({ page, isMobile }) => {
  test.skip(isMobile, 'a wheel is a desktop thing');
  await page.goto('/');
  await expect(film(page)).toBeVisible();
  await page.mouse.move(300, 300);
  await page.mouse.wheel(0, 3);
  await page.waitForTimeout(500);
  await expect(film(page)).toBeVisible();
  await page.reload();
  await expect(film(page)).toBeVisible();
  await page.mouse.move(300, 300);
  await page.mouse.wheel(0, 400);
  await expect(film(page)).toHaveCount(0);
  await page.reload();
  await expect(title(page)).toBeVisible();
  await expect(film(page)).toHaveCount(0);
});

test('it gives way to the page by itself', async ({ page }) => {
  test.setTimeout(130_000);
  await page.goto('/');
  await expect(title(page)).toBeVisible({ timeout: 105_000 });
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

test('the button on the page plays it with sound', async ({ page }) => {
  await page.goto('/');
  await expect(film(page)).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(film(page)).toHaveCount(0);
  await page.getByRole('button', { name: 'Watch the opening, with sound' }).click();
  await expect(film(page)).toBeVisible();
  const video = page.locator('.op video');
  if (await video.evaluate((v) => v.canPlayType('video/mp4; codecs="avc1.640028"')) === '') return;
  await expect.poll(() => video.evaluate((v) => v.currentTime)).toBeGreaterThan(0.5);
  expect(await video.evaluate((v) => v.muted)).toBe(false);
  await page.getByRole('button', { name: 'Sound' }).click();
  expect(await video.evaluate((v) => v.muted)).toBe(true);
  await page.getByRole('button', { name: 'Skip' }).click();
  await expect(film(page)).toHaveCount(0);
  await expect(title(page)).toBeVisible();
});
