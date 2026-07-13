// P4b headless gate (§5 P4b): boot the app in mock mode on /gc/chart, let the live
// overlay data populate, then drive EVERY overlay on/off, open+back each per-overlay
// gear, sweep chart text sizes + both wheel modes, both themes + all accents, and
// zoom/pan the canvas. Zero console errors / pageerrors is a HARD gate; overlay
// screenshots (dark/light) are captured for the vs-mockup comparison.
/* global document -- page.evaluate callbacks run in the browser context */
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5197);
const base = `http://localhost:${PORT}`;
const outDir = path.join(root, '.artifacts');
const VIEWPORT = { width: 1440, height: 900 };

const viteBin = path.join(root, 'node_modules', 'vite', 'bin', 'vite.js');
const server = spawn(process.execPath, [viteBin, '--port', String(PORT), '--strictPort'], {
  cwd: root,
  stdio: ['ignore', 'pipe', 'pipe'],
  env: { ...process.env, VITE_USE_MOCK: 'true' },
});
let serverLog = '';
server.stdout.on('data', (d) => (serverLog += String(d)));
server.stderr.on('data', (d) => (serverLog += String(d)));

async function waitForServer(url, timeoutMs = 60_000) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeoutMs) {
    try {
      const res = await fetch(url);
      if (res.ok) return;
    } catch {
      /* not up yet */
    }
    await new Promise((r) => setTimeout(r, 300));
  }
  throw new Error(`dev server did not start on ${url}\n--- server log ---\n${serverLog}`);
}

const errors = [];
const failures = [];
const check = (name, cond) => (cond ? console.log(`  ok  ${name}`) : failures.push(name));

let browser;
try {
  await waitForServer(`${base}/`);
  await mkdir(outDir, { recursive: true });
  browser = await chromium.launch();
  const page = await browser.newPage({ viewport: VIEWPORT, colorScheme: 'dark' });
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(`[console.error] ${m.text()}`);
  });
  page.on('pageerror', (e) => errors.push(`[pageerror] ${e.message}`));

  await page.goto(`${base}/gc/chart`, { waitUntil: 'networkidle' });
  await page.waitForSelector('#cv', { timeout: 15_000 });
  await page.waitForTimeout(5_000); // let MID (1s) + SLOW (3s) overlay events populate

  check('chart canvas present', (await page.locator('#cv').count()) === 1);

  // ---- open the OVERLAYS popover ----
  await page.click('button:has-text("OVERLAYS")');
  await page.waitForSelector('.pop', { timeout: 5_000 });
  const rowCount = await page.locator('.pop .ov-pop > .row').count();
  check('overlay popover shows 7 master rows', rowCount === 7);
  const hasChartText = await page.evaluate(
    () => document.querySelector('.pop')?.textContent?.includes('CHART TEXT') ?? false,
  );
  const hasScrollWheel = await page.evaluate(
    () => document.querySelector('.pop')?.textContent?.includes('SCROLL WHEEL') ?? false,
  );
  check('popover has CHART TEXT seg', hasChartText);
  check('popover has SCROLL WHEEL seg', hasScrollWheel);

  // ---- toggle EVERY master overlay off then on ----
  const checkboxes = page.locator('.pop .ov-pop > .row input[type="checkbox"]');
  const n = await checkboxes.count();
  check('7 master toggles', n === 7);
  for (let i = 0; i < n; i++) {
    await checkboxes.nth(i).click(); // off (or on for pins)
    await page.waitForTimeout(120);
    await checkboxes.nth(i).click(); // back
    await page.waitForTimeout(120);
  }

  // ---- open + back each per-overlay gear ----
  const gears = page.locator('.pop .gear');
  const gearCount = await gears.count();
  check('7 per-overlay gears', gearCount === 7);
  for (let i = 0; i < gearCount; i++) {
    await page.locator('.pop .gear').nth(i).click();
    await page.waitForSelector('.pop .ov-back', { timeout: 3_000 });
    await page.waitForTimeout(80);
    await page.click('.pop .ov-back'); // back to master list
    await page.waitForSelector('.pop .ov-pop > .row', { timeout: 3_000 });
    await page.waitForTimeout(60);
  }

  // ---- sweep chart text sizes (xs..xl) ----
  for (const label of ['XS', 'S', 'M', 'L', 'XL', 'M']) {
    await page.locator('.pop [aria-label="Chart text size"] button', { hasText: new RegExp(`^${label}$`) }).click();
    await page.waitForTimeout(120);
  }
  // ---- both wheel modes ----
  for (const label of ['PAN TIME', 'ZOOM']) {
    await page.locator('.pop [aria-label="Scroll wheel mode"] button', { hasText: label }).click();
    await page.waitForTimeout(100);
  }

  // close the popover
  await page.keyboard.press('Escape');
  await page.waitForTimeout(150);

  // ---- zoom + pan the canvas via wheel (both modes exercised above) ----
  const box = await page.locator('#cv').boundingBox();
  const cx = box.x + box.width / 2;
  const cy = box.y + box.height / 2;
  for (const dy of [-120, -120, 120, 120]) {
    await page.mouse.move(cx, cy);
    await page.mouse.wheel(0, dy);
    await page.waitForTimeout(80);
  }

  // ---- theme + accent sweep with overlays live; screenshots dark/light ----
  const ACCENTS = ['gold', 'ice', 'violet', 'slate'];
  for (const theme of ['dark', 'light']) {
    for (const accent of ACCENTS) {
      await page.evaluate(
        ({ theme, accent }) => {
          document.documentElement.dataset.theme = theme;
          if (accent === 'gold') delete document.documentElement.dataset.accent;
          else document.documentElement.dataset.accent = accent;
        },
        { theme, accent },
      );
      await page.waitForTimeout(150);
    }
    // reset to gold for the reference shot
    await page.evaluate(() => delete document.documentElement.dataset.accent);
    await page.waitForTimeout(200);
    await page.screenshot({ path: path.join(outDir, `p4b-chart-overlays-${theme}.png`) });
  }
} catch (e) {
  failures.push(`[fatal] ${e instanceof Error ? e.message : String(e)}`);
} finally {
  await browser?.close();
  server.kill();
}

let failed = false;
if (errors.length > 0) {
  failed = true;
  console.error(`\nCONSOLE ERRORS (${errors.length}):`);
  for (const e of errors) console.error(`  ${e}`);
}
if (failures.length > 0) {
  failed = true;
  console.error(`\nFAILED ASSERTIONS (${failures.length}):`);
  for (const f of failures) console.error(`  ${f}`);
}
if (failed) process.exit(1);
console.log('\nP4b HEADLESS OK — overlays toggled/geared/themed; zero console errors; screenshots in .artifacts/');
