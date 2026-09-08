// P6 headless gate (§5 P6): boot the app in mock mode on /gc/orderflow, let live
// events populate the tape, then verify the SummaryStrip chips + 3 stat tiles +
// sticky filter row + virtualized rows render; filters apply; Locate navigates to
// the chart (which loads); RANGE mode renders get_history rows; and the /dev/tape-perf
// harness virtualizes 5000 rows (only a small window in the DOM) with smooth scroll.
// Zero console errors is a HARD gate.
/* global document, getComputedStyle -- page.evaluate callbacks run in the browser context */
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

  // ---- Part A: live tape ----
  await page.goto(`${base}/gc/orderflow`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.tp-filter', { timeout: 15_000 });
  await page.waitForSelector('.tp-row', { timeout: 15_000 }); // SLOW events (3s) stream in
  await page.waitForTimeout(4_000);

  const rowCount = await page.locator('.tp-row').count();
  check('tape has virtualized rows', rowCount > 0 && rowCount < 200);

  // The column split rests entirely on one CSS rule serving both .tp-head and
  // .tp-row, and vitest runs with `css: false`, so this is the only place in the
  // repo where that rule can be observed at all.
  const grid = await page.evaluate(() => {
    const head = document.querySelector('.tp-head');
    const row = document.querySelector('.tp-row');
    if (!head || !row) return null;
    const lefts = (el) => [...el.children].map((c) => Math.round(c.getBoundingClientRect().left));
    return {
      headTpl: getComputedStyle(head).gridTemplateColumns,
      rowTpl: getComputedStyle(row).gridTemplateColumns,
      headLefts: lefts(head),
      rowLefts: lefts(row),
    };
  });
  check('header and row resolve the SAME grid template', grid !== null && grid.headTpl === grid.rowTpl);
  check(
    'every header label sits at its column left edge',
    grid !== null && JSON.stringify(grid.headLefts) === JSON.stringify(grid.rowLefts),
  );

  const chipKeys = await page.locator('.strip .chip .k').allInnerTexts();
  for (const k of ['EV/HR', 'FT RATE', 'HELD', 'LAST LT', 'KZ']) {
    check(`strip chip "${k}" present`, chipKeys.includes(k));
  }
  const tilesText = await page.locator('.tp-tiles').innerText();
  for (const label of ['HELD / BROKEN', 'FT FIRE RATE', 'EVENTS / SESSION']) {
    check(`stat tile "${label}"`, tilesText.includes(label));
  }
  check('strip title ORDERFLOW', (await page.locator('.strip .title').innerText()).includes('ORDERFLOW'));

  // live: rows keep updating
  const c0 = await page.locator('.tp-list').innerText();
  await page.waitForTimeout(3_500);
  const c1 = await page.locator('.tp-list').innerText();
  check('tape updates live', c0 !== c1);

  // ---- Part B: filter — toggle all six types off → empty ----
  const typeChips = page.locator('.tp-types .chip');
  const nTypes = await typeChips.count();
  for (let i = 0; i < nTypes; i++) await typeChips.nth(i).click();
  await page.waitForTimeout(800);
  check('all types off → no rows', (await page.locator('.tp-row').count()) === 0);

  // ---- Part C: Locate → chart ----
  // A reload stopped resetting the filter on 2026-07-27, when it began persisting
  // to localStorage, so Parts C, D and E had been unreachable ever since. Clear
  // the whole store rather than one key, so a version bump cannot break it again.
  await page.evaluate(() => localStorage.clear());
  await page.goto(`${base}/gc/orderflow`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.tp-row', { timeout: 15_000 });
  await page.locator('.tp-locate').first().click();
  await page.waitForTimeout(1_500);
  check('Locate navigated to the chart', /\/gc\/chart\?t=\d+/.test(page.url()));
  check('chart mounted after Locate', (await page.locator('#chartwrap').count()) === 1);

  // ---- Part D: RANGE mode renders get_history rows ----
  await page.goto(`${base}/gc/orderflow`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.rangepicker', { timeout: 10_000 });
  await page.fill('input[aria-label="Range start"]', RANGE_START);
  await page.fill('input[aria-label="Range end"]', RANGE_END);
  await page.click('.rangepicker button:has-text("APPLY")');
  await page.waitForTimeout(2_000); // paging + mock latency
  check('RANGE mode renders history rows', (await page.locator('.tp-row').count()) > 0);

  // ---- Part E: 5k-row virtualization perf ----
  await page.goto(`${base}/dev/tape-perf`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.tp-row', { timeout: 10_000 });
  const totalH = await page.locator('.tp-rows').evaluate((el) => el.style.height);
  check('5k rows reserve full scroll height', totalH === `${5000 * 28}px`);
  const perfRows0 = await page.locator('.tp-row').count();
  check('5k rows virtualized (small DOM window)', perfRows0 > 0 && perfRows0 < 200);
  // scroll through the list; the DOM window must stay bounded
  for (const top of [20_000, 70_000, 139_000, 0]) {
    await page.locator('.tp-list').evaluate((el, y) => (el.scrollTop = y), top);
    await page.waitForTimeout(120);
  }
  const perfRows1 = await page.locator('.tp-row').count();
  check('DOM window stays bounded after scrolling', perfRows1 > 0 && perfRows1 < 200);
  await page.screenshot({ path: path.join(outDir, 'p6-tape-perf.png') });

  // dashboard screenshots (both themes)
  await page.goto(`${base}/gc/orderflow`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.tp-row', { timeout: 15_000 });
  for (const theme of ['dark', 'light']) {
    await page.evaluate((t) => (document.documentElement.dataset.theme = t), theme);
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(outDir, `p6-orderflow-${theme}.png`) });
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
console.log('\nP6 HEADLESS OK — live tape, filters, Locate→chart, RANGE history, 5k virtualization; zero console errors; screenshots in .artifacts/');
