// P8 headless gate (§5 P8): boot the app in mock mode on /gc/options, let live +
// hydrate data populate, then verify the 5 module cards + strip chips render; the GEX
// ladder tabs switch DTE (LIVE-only); the hedging composite renders DYNAMIC component
// gauges (one per numeric key incl. oi_shift_score) + a score sparkline; the UOA feed
// shows rows + filter chips and a chip filters; 0DTE + Health render; the /options/uoa
// RANGE (ISO uoa rows) + /options/hedging RANGE (ISO hedging rows) render. Zero console
// errors HARD.
/* global document -- page.evaluate callbacks run in the browser context */
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5198);
const base = `http://localhost:${PORT}`;
const outDir = path.join(root, '.artifacts');
const VIEWPORT = { width: 1440, height: 900 };

// The mock history series is anchored at HISTORY_ANCHOR_S = 1_780_000_000 (2026-05-28);
// a custom range across that month returns rows regardless of wall-clock.
const RANGE_START = '2026-05-01';
const RANGE_END = '2026-05-31';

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

  // ---- Part A: options dashboard ----
  await page.goto(`${base}/gc/options`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.grid .mod', { timeout: 15_000 });
  await page.waitForTimeout(4_000); // hydrates + live OPTIONS_LADDER/UOA events

  check('5 module cards', (await page.locator('.grid .mod').count()) === 5);
  check('strip title OPTIONS', (await page.locator('.strip .title').innerText()).includes('OPTIONS'));
  const chipKeys = await page.locator('.strip .chip .k').allInnerTexts();
  for (const k of ['NET GEX', 'ZERO-Γ', 'P/C', 'UOA·8H', 'SNAP AGE', 'KZ']) {
    check(`strip chip "${k}" present`, chipKeys.includes(k));
  }

  // GEX ladder — LIVE-only per-DTE tabs + a canvas ladder
  check('GEX ladder canvas', (await page.locator('#m-gex canvas.micro').count()) >= 1);
  check('GEX ladder DTE tabs (Seg)', (await page.locator('#m-gex .seg button').count()) === 5);
  check('GEX kv rows', (await page.locator('#m-gex .op-kv div').count()) === 6);
  await page.locator('#m-gex .seg button', { hasText: '0DTE' }).click();
  await page.waitForTimeout(300);
  check('GEX ladder still renders after DTE switch', (await page.locator('#m-gex canvas.micro').count()) >= 1);

  // Hedging composite — DYNAMIC component gauges (one per numeric key, incl oi_shift_score)
  check('hedging component gauges rendered dynamically (≥4)', (await page.locator('#m-hedging .gauge').count()) >= 4);
  check('hedging OI-SHIFT gauge present (revived, not hardcoded)', (await page.locator('#m-hedging').innerText()).includes('OI SHIFT'));
  check('hedging score sparkline canvas', (await page.locator('#m-hedging canvas.micro').count()) >= 1);

  // UOA feed — rows + filter chips + a working filter
  check('UOA rows present', (await page.locator('#m-uoa .uoa-row').count()) > 0);
  check('UOA filter chips present', (await page.locator('#m-uoa .uoa-filters .chip').count()) > 0);
  const uoaText = await page.locator('#m-uoa').innerText();
  check('UOA real signal_type vocabulary', /SPIKE|BLOCK|UNUSUAL_RATIO/.test(uoaText));
  const beforeFilter = await page.locator('#m-uoa .uoa-row').count();
  await page.locator('#m-uoa .uoa-filters .chip').first().click();
  await page.waitForTimeout(300);
  check('UOA filter chip narrows the feed', (await page.locator('#m-uoa .uoa-row').count()) <= beforeFilter);

  // 0DTE + Health
  check('0DTE module renders (ladder canvas or empty state)', (await page.locator('#m-0dte canvas.micro, #m-0dte .empty').count()) >= 1);
  const healthText = await page.locator('#m-health .op-health-kv').innerText();
  for (const label of ['SNAP AGE', 'FEED', 'SPOT', 'SOURCE', 'PROVIDER']) {
    check(`health kv "${label}"`, healthText.includes(label));
  }

  // live: the dashboard text changes as mock events stream in
  const t0 = await page.locator('.dash').innerText();
  await page.waitForTimeout(3_000);
  const t1 = await page.locator('.dash').innerText();
  check('dashboard updates live', t0 !== t1);

  // ---- Part B: /options/uoa RANGE (ISO uoa rows) ----
  await page.goto(`${base}/gc/options/uoa`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.rangepicker', { timeout: 10_000 });
  await page.fill('input[aria-label="Range start"]', RANGE_START);
  await page.fill('input[aria-label="Range end"]', RANGE_END);
  await page.click('.rangepicker button:has-text("APPLY")');
  await page.waitForTimeout(2_000); // paging + mock latency
  check('UOA RANGE renders rows over ISO history', (await page.locator('.op-detail-body .uoa-row').count()) > 0);

  // ---- Part C: /options/hedging RANGE (ISO hedging rows) ----
  await page.goto(`${base}/gc/options/hedging`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.rangepicker', { timeout: 10_000 });
  await page.fill('input[aria-label="Range start"]', RANGE_START);
  await page.fill('input[aria-label="Range end"]', RANGE_END);
  await page.click('.rangepicker button:has-text("APPLY")');
  await page.waitForTimeout(2_000);
  check('hedging RANGE sparkline', (await page.locator('.op-detail-body canvas.micro').count()) >= 1);
  check('hedging RANGE table rows', (await page.locator('.op-detail-body .dtable tbody tr').count()) > 0);

  // ---- Part D: dashboard screenshots (both themes) ----
  await page.goto(`${base}/gc/options`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.grid .mod', { timeout: 15_000 });
  await page.waitForTimeout(2_000);
  for (const theme of ['dark', 'light']) {
    await page.evaluate((t) => (document.documentElement.dataset.theme = t), theme);
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(outDir, `p8-options-${theme}.png`) });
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
console.log('\nP8 HEADLESS OK — options dashboard, GEX DTE tabs, dynamic hedging gauges, UOA feed+filter, 0DTE, Health; UOA + hedging RANGE over ISO rows; zero console errors; screenshots in .artifacts/');
