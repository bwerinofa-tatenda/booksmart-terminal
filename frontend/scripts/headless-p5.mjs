// P5 headless gate (§5 P5): boot the app in mock mode on /gc/flow, let the live
// flow events populate, then verify the strip chips + modules render and update
// live, collapse persists across a reload, and the delta/svi detail RANGE queries
// render (a custom range covering the mock history anchor returns rows). Sweeps
// both themes + all accents + all UI text scales. Zero console errors is a HARD gate.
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
// a custom range across that month returns rows regardless of wall-clock (maxDays 30
// disables the presets that would reach ~46 days back).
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

  // ---- Part A: flow dashboard ----
  await page.goto(`${base}/gc/flow`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.grid .mod', { timeout: 15_000 });
  await page.waitForTimeout(5_000); // MID (1s) delta/svi/regime/cob + SLOW (3s) killzone

  // 6 module cards: Delta · SVI · Regime · COB · SessionCVD + the P14 regime-transitions ribbon.
  check('6 module cards', (await page.locator('.grid .mod').count()) === 6);
  check('delta table has 7 rungs', (await page.locator('#m-delta .dtable tbody tr').count()) === 7);
  check('regime table has 9 rungs', (await page.locator('#m-regime table tbody tr').count()) === 9);

  const chipKeys = await page.locator('.strip .chip .k').allInnerTexts();
  for (const k of ['Δ', 'SVI', 'REGIME', 'BOOK', 'KZ']) {
    check(`strip chip "${k}" present`, chipKeys.includes(k));
  }

  // live: the dashboard text changes as mock events stream in
  const t0 = await page.locator('.dash').innerText();
  await page.waitForTimeout(3_000);
  const t1 = await page.locator('.dash').innerText();
  check('strip/modules update live', t0 !== t1);

  // ---- collapse persists across reload ----
  await page.click('#m-delta header button[title="Collapse"]');
  await page.waitForSelector('#m-delta.collapsed', { timeout: 3_000 });
  await page.reload({ waitUntil: 'networkidle' });
  await page.waitForSelector('.grid .mod', { timeout: 15_000 });
  check('collapse persisted across reload', (await page.locator('#m-delta.collapsed').count()) === 1);
  // restore expanded state (keep localStorage clean for reruns)
  await page.click('#m-delta header button[title="Expand"]');
  await page.waitForTimeout(150);

  // ---- Part B: /flow/delta LIVE + RANGE ----
  await page.goto(`${base}/gc/flow/delta`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.rangepicker', { timeout: 10_000 });
  await page.waitForTimeout(500);
  check('delta detail LIVE shows the two-column live view', (await page.locator('.detail-cols').count()) === 1);

  await page.fill('input[aria-label="Range start"]', RANGE_START);
  await page.fill('input[aria-label="Range end"]', RANGE_END);
  await page.click('.rangepicker button:has-text("APPLY")');
  await page.waitForTimeout(1_500); // paging + mock latency
  const deltaRangeText = await page.locator('.detail-body').innerText();
  check('delta RANGE renders the cumulative-Δ label', deltaRangeText.includes('CUMULATIVE Δ (range)'));
  const deltaRangeRows = await page.locator('.detail-body .dtable tbody tr').count();
  check('delta RANGE query returned rows', deltaRangeRows > 0);

  // ---- Part C: /flow/svi LIVE + RANGE ----
  await page.goto(`${base}/gc/flow/svi`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.rangepicker', { timeout: 10_000 });
  await page.waitForTimeout(500);
  check('svi detail LIVE shows the SVI body gauges', (await page.locator('.gauge').count()) >= 3);

  await page.fill('input[aria-label="Range start"]', RANGE_START);
  await page.fill('input[aria-label="Range end"]', RANGE_END);
  await page.click('.rangepicker button:has-text("APPLY")');
  await page.waitForTimeout(1_500);
  const sviRangeText = await page.locator('.detail-body').innerText();
  check('svi RANGE renders the metrics + alerts sections', sviRangeText.includes('SVI METRICS · RANGE'));

  // ---- Part D: theme + accent + text-scale sweep on the flow dashboard ----
  await page.goto(`${base}/gc/flow`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.grid .mod', { timeout: 15_000 });
  await page.waitForTimeout(2_000);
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
      await page.waitForTimeout(120);
    }
    for (const scale of ['90', '110', '100']) {
      await page.evaluate((s) => (document.documentElement.dataset.uiScale = s), scale);
      await page.waitForTimeout(120);
    }
    await page.evaluate(() => delete document.documentElement.dataset.accent);
    await page.waitForTimeout(150);
    await page.screenshot({ path: path.join(outDir, `p5-flow-${theme}.png`) });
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
console.log('\nP5 HEADLESS OK — flow dashboard live, collapse persists, detail ranges render; zero console errors; screenshots in .artifacts/');
