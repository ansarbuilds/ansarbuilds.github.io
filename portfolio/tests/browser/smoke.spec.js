import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
import { LISTED_SLUGS } from '../../src/data/site.js';

test('the home page tells the story in order, with every section in it', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByRole('link', { name: 'Skip to main content' })).toBeAttached();
  await expect(page.getByRole('heading', { level: 1 })).toContainText('Software that runs');
  const order = await page.evaluate(() => [...document.querySelectorAll('main section[id]')].map((s) => s.id));
  expect(order).toEqual(['top', 'offline', 'shipped', 'results', 'models', 'get', 'about', 'how', 'contact']);
  const scenes = await page.locator('#shipped article').evaluateAll((nodes) => nodes.map((n) => n.id));
  expect(scenes).toEqual(['shipped-hermione', 'shipped-saywhen', 'shipped-haloscript', 'now', 'hedwig']);
  // The headline number is the profile README's, not a hand-typed one.
  await expect(page.locator('.ab-telemetry-value').first()).toHaveText(/^\d{3},\d{3}$/);
});

test('scrolling launches each app in its own world, and Replay runs it again', async ({ page }) => {
  await page.goto('/');
  for (const [id, slug] of [['shipped-hermione', 'hermione'], ['shipped-saywhen', 'saywhen'], ['shipped-haloscript', 'haloscript'], ['now', 'sirius'], ['hedwig', 'hedwig']]) {
    await page.evaluate((target) => document.getElementById(target).scrollIntoView({ block: 'end', behavior: 'instant' }), id);
    await expect(page.locator('.mx-win.is-open')).toHaveClass(new RegExp(`is-${slug}`));
    await expect(page.locator('html')).toHaveAttribute('data-scene', slug);
  }
  await page.evaluate(() => document.getElementById('shipped-hermione').scrollIntoView({ block: 'end', behavior: 'instant' }));
  await expect(page.locator('.mx-card.is-done')).toHaveCount(1, { timeout: 8000 });
  await page.getByRole('button', { name: /Replay/ }).click();
  await expect(page.locator('.mx-card.is-done')).toHaveCount(0);
  await expect(page.locator('.mx-card.is-done')).toHaveCount(1, { timeout: 8000 });
  // The end of the page is back at the first world.
  await page.evaluate(() => document.getElementById('contact').scrollIntoView({ behavior: 'instant' }));
  await expect(page.locator('html')).toHaveAttribute('data-scene', 'home');
});

test('the film behind the page can be paused, and stays paused', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'Pause background' }).click();
  await expect(page.getByRole('button', { name: 'Play background' })).toBeVisible();
  await page.reload();
  await expect(page.getByRole('button', { name: 'Play background' })).toBeVisible();
});

test('the footer stays on top of the film', async ({ page }) => {
  for (const path of ['/', '/models/', '/work/hedwig/']) {
    await page.goto(path);
    await expect(page.locator('.uv-film')).toBeAttached();
    const link = page.locator('.ab-foot a').first();
    await link.scrollIntoViewIfNeeded();
    expect(await link.evaluate((el) => { const r = el.getBoundingClientRect(); const over = document.elementsFromPoint(r.x + r.width / 2, r.y + r.height / 2)[0]; return el.contains(over) && getComputedStyle(el.closest('.ab-foot')).position; }), path).toBe('relative');
  }
});

test('sound is off until asked for, and can be turned off again', async ({ page }) => {
  const asked = [];
  page.on('request', (request) => { if (/sound/.test(request.url())) asked.push(request.url()); });
  await page.goto('/');
  const on = page.getByRole('button', { name: 'Turn sound on' });
  await expect(on).toBeVisible();
  expect(asked).toEqual([]);
  await on.click();
  await page.getByRole('button', { name: 'Turn sound off' }).click();
  await expect(on).toBeVisible();
  expect(asked.length).toBeGreaterThan(0);
});

test('with reduced motion each demo shows its last frame at once', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/');
  await page.evaluate(() => document.getElementById('shipped-hermione').scrollIntoView({ block: 'end', behavior: 'instant' }));
  await expect(page.locator('.mx-card.is-done')).toHaveCount(1, { timeout: 1000 });
});

test('a section link opens the home page at that section', async ({ page }) => {
  await page.goto('/#contact');
  await expect(page.locator('#contact')).toBeInViewport();
});

test('the theme switch flips light and dark and is remembered', async ({ page }) => {
  await page.emulateMedia({ colorScheme: 'light' });
  await page.goto('/work/hermione/');
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'light');
  await page.getByRole('button', { name: 'Switch to dark mode' }).click();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark');
  await page.reload();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark');
});

test('the work index lists only the curated projects, in order', async ({ page }) => {
  await page.goto('/work/');
  await expect(page.locator('.ab-index-list a').first()).toBeVisible();
  const hrefs = await page.locator('.ab-index-list a').evaluateAll((nodes) => nodes.map((n) => n.getAttribute('href')));
  expect(hrefs).toEqual(LISTED_SLUGS.map((slug) => `/work/${slug}/`));
});

test('a spotlight opens its case study without a page load, and Back returns home', async ({ page }) => {
  await page.goto('/');
  await page.evaluate(() => { window.__sameDocument = true; });
  await page.locator('#shipped-saywhen a[href="/work/saywhen/"]').first().click();
  await expect(page).toHaveURL(/\/work\/saywhen\/$/);
  await expect(page.getByRole('heading', { name: 'saywhen', level: 1 })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'The short version' })).toBeVisible();
  expect(await page.evaluate(() => window.__sameDocument)).toBe(true);
  await page.goBack();
  await expect(page).toHaveURL(/\/$/);
  await expect(page.locator('#shipped')).toBeAttached();
  expect(await page.evaluate(() => window.__sameDocument)).toBe(true);
});

test('older write-ups stay reachable but are kept out of search', async ({ page }) => {
  await page.goto('/work/storyera/');
  await expect(page.getByRole('heading', { name: 'StoryEra', level: 1 })).toBeVisible();
  await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', /noindex/);
  await page.goto('/work/hermione/');
  await expect(page.locator('meta[name="robots"][content*="noindex"]')).toHaveCount(0);
});

test('old hash links still open their page, at its new URL', async ({ page }) => {
  await page.goto('/#project/saywhen');
  await expect(page.getByRole('heading', { name: 'saywhen', level: 1 })).toBeVisible();
  await expect(page).toHaveURL(/\/work\/saywhen\/$/);
  await page.goto('/#lineage-demo');
  await expect(page).toHaveURL(/\/playground\/lineage-demo\/$/);
});

test('no link on a case study points at a private repository', async ({ page }) => {
  for (const slug of LISTED_SLUGS) {
    await page.goto(`/work/${slug}/`);
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
    const hrefs = await page.locator('main a[href*="github.com/ansarbuilds/"]').evaluateAll((nodes) => nodes.map((n) => n.href));
    for (const href of hrefs) expect(href, slug).not.toMatch(/github\.com\/ansarbuilds\/(Hermione|sirius|haloscript|decision-models)(\/|$)/i);
  }
});

test('share pages open their matching case studies', async ({ page }) => {
  const projects = [
    ['agent-flight-recorder', 'Agent Flight Recorder'],
    ['storyera', 'StoryEra'],
    ['reptrack', 'RepTrack'],
    ['saywhen', 'saywhen'],
  ];
  for (const [slug, title] of projects) {
    // Vite serves the explicit file; GitHub Pages also serves the folder URL.
    const response = await page.goto(`/p/${slug}/index.html`);
    expect(response.status()).toBe(200);
    await page.getByRole('link', { name: 'Read the full case study' }).click();
    await expect(page).toHaveURL(new RegExp(`/work/${slug}/$`));
    await expect(page.getByRole('heading', { name: title, level: 1 })).toBeVisible();
  }
});

// Pages that stand for the rest: home, the index, three case studies, one
// older write-up, the lineage demo and a standalone explainer.
const A11Y_PAGES = ['/', '/work/', '/models/', '/work/hermione/', '/work/saywhen/', '/work/sirius/', '/work/hedwig/', '/playground/lineage-demo/', '/p/prh-jepa/explainer.html'];

for (const path of A11Y_PAGES) {
  test(`${path} has no critical or serious automated accessibility violations`, async ({ page }) => {
    await page.goto(path);
    // The heading, not just the frame: project pages load their content after it.
    await expect(page.locator('main h1').first()).toBeVisible();
    // Scroll through once so everything that waits to be seen is drawn.
    await page.evaluate(async () => {
      for (let y = 0; y < document.documentElement.scrollHeight; y += 600) {
        window.scrollTo(0, y);
        await new Promise((resolve) => setTimeout(resolve, 50));
      }
      window.scrollTo(0, 0);
    });
    // Judge the settled page: text caught half faded in reads as low contrast.
    // CSS motion stops at once; the scripted entrances (the stat tiles' stagger
    // ends at 0.81 s) get time to land.
    await page.addStyleTag({ content: '*, *::before, *::after { animation-duration: 0s !important; animation-delay: 0s !important; transition: none !important; }' });
    await page.waitForTimeout(1200);
    const result = await new AxeBuilder({ page }).analyze();
    const bad = result.violations.filter((violation) => ['critical', 'serious'].includes(violation.impact));
    expect(bad.map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(' ')).join(', ')}`)).toEqual([]);
  });
}

test('Jarvis project page renders and links its sample-data demo', async ({ page }) => {
  await page.goto('/work/jarvis/');
  await expect(page.getByRole('heading', { name: 'Jarvis', level: 1 })).toBeVisible();
  const demo = page.getByRole('link', { name: /Try the demo/ });
  await expect(demo).toHaveAttribute('href', '/p/jarvis/demo/');
  // The dev server doesn't map folder URLs in public/ to index.html; GitHub Pages does.
  await page.goto('/p/jarvis/demo/index.html');
  await expect(page.getByText('Portfolio demo with made-up sample data.')).toBeVisible();
});

test('the command palette lists every project, works by keyboard and gives focus back', async ({ page, isMobile }) => {
  test.skip(isMobile, 'the palette button lives in the desktop nav');
  await page.goto('/');
  const opener = page.getByRole('button', { name: /open the command palette/ });
  await opener.focus();
  await page.keyboard.press('Enter');
  const dialog = page.getByRole('dialog', { name: 'Command palette' });
  await expect(dialog).toBeVisible();
  const box = dialog.getByRole('combobox');
  await expect(box).toBeFocused();
  // Every listed project is there.
  for (const name of ['Hermione', 'saywhen', 'Haloscript', 'Sirius']) await expect(dialog.getByRole('option', { name: new RegExp(`^${name}`) }).first()).toBeVisible();
  // The highlighted result is announced through aria-activedescendant.
  await page.keyboard.press('ArrowDown');
  const active = await box.getAttribute('aria-activedescendant');
  await expect(dialog.locator(`#${active}`)).toHaveAttribute('aria-selected', 'true');
  // Tab stays inside the dialog.
  await page.keyboard.press('Tab');
  await page.keyboard.press('Tab');
  expect(await dialog.evaluate((node) => node.contains(document.activeElement))).toBe(true);
  // Escape closes it and gives focus back to the button that opened it.
  await page.keyboard.press('Escape');
  await expect(dialog).toHaveCount(0);
  await expect(opener).toBeFocused();
  // Typing filters, and Enter opens the highlighted project.
  await page.keyboard.press('Enter');
  await expect(box).toBeFocused();
  await page.keyboard.type('saywhen');
  await expect(dialog.getByRole('option').first()).toContainText('saywhen');
  await page.keyboard.press('Enter');
  await expect(page).toHaveURL(/\/work\/saywhen\/$/);
});

test('the models spotlight opens from home, switches Hermione and Hedwig, and works under reduced motion', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/');
  await expect(page.locator('#models').getByRole('button', { name: /Play film/i })).toBeVisible();
  await page.evaluate(() => { window.__sameDocument = true; });
  await page.locator('#models a[href="/models/"]').click();
  await expect(page).toHaveURL(/\/models\/$/);
  expect(await page.evaluate(() => window.__sameDocument)).toBe(true);
  await expect(page.getByRole('heading', { level: 1 })).toContainText('Two Models');

  // Switch unified inspector to Hedwig and check its 26x speed race chart.
  await page.getByRole('button', { name: /Hedwig \(13\.8M/ }).click();
  const hedwigCard = page.locator('#deep-hedwig');
  await hedwigCard.getByRole('button', { name: 'M4 Air vs RunPod 26x Speed Race' }).click();
  await expect(hedwigCard.getByText('RunPod RTX A5000 ($0.10 · $0.28/hr)')).toBeVisible();

  // Filter checkpoint matrix to Hedwig (3 checkpoints).
  await page.getByRole('button', { name: /Hedwig \(3\)/ }).click();
  await expect(page.locator('#comparison-matrix tbody tr')).toHaveCount(3);

  // No link on the spotlight points to a private GitHub repository.
  const hrefs = await page.locator('main a[href*="github.com/ansarbuilds/"]').evaluateAll((nodes) => nodes.map((n) => n.href));
  for (const href of hrefs) {
    expect(href).not.toMatch(/github\.com\/ansarbuilds\/(Hermione|sirius|haloscript|decision-models)(\/|$)/i);
  }
});
