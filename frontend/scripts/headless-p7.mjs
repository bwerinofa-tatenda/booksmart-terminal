// P7 headless gate (§5 P7): boot the app in mock mode on /gc/structure, let live +
// hydrate data populate, then verify the 4 module cards + strip chips render; the
// KeyLevels table hydrates from get_history (ISO `timestamp`) with a working external
// sort control; the VolumeProfile histogram renders from an ISO-mock snapshot; live
// LevelReactions show terminal badges; SessionRanges shows the 4 sessions; the profile
// day-browser + the reactions RANGE matrix (ISO rows) render. Zero console errors HARD.
/* global document -- page.evaluate callbacks run in the browser context */
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5199);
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

  // ---- Part A: structure dashboard ----
  await page.goto(`${base}/gc/structure`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.grid .mod', { timeout: 15_000 });
  await page.waitForTimeout(5_000); // hydrates + MID/SLOW live events

  check('4 module cards', (await page.locator('.grid .mod').count()) === 4);
  check('strip title STRUCTURE', (await page.locator('.strip .title').innerText()).includes('STRUCTURE'));
  const chipKeys = await page.locator('.strip .chip .k').allInnerTexts();
  for (const k of ['POC', 'VA', 'NEAREST LVL', 'RANGE', 'KZ']) {
    check(`strip chip "${k}" present`, chipKeys.includes(k));
  }

  // KeyLevels table hydrated from get_history (ISO timestamp → AGE) + external sort
  check('key-levels table hydrated rows', (await page.locator('#m-levels .dtable tbody tr').count()) > 0);
  check('key-levels external sort control (Seg) present', (await page.locator('#m-levels .kl-sort .seg').count()) === 1);
  check('DataTable headers noninteractive (no header buttons)', (await page.locator('#m-levels .dtable thead button').count()) === 0);
  // toggle sort direction — must not error / must keep rows
  await page.locator('#m-levels .kl-sort .chip').click();
  await page.waitForTimeout(300);
  check('sort toggle keeps rows', (await page.locator('#m-levels .dtable tbody tr').count()) > 0);

  // VolumeProfile histogram from an ISO-mock snapshot + VA badge
  check('volume-profile histogram canvas', (await page.locator('#m-profile canvas.micro').count()) === 1);
  check('volume-profile VA badge', (await page.locator('#m-profile header .badge').innerText()).includes('VA'));

  // LevelReactions terminal badges (SLOW LEVEL_REACTION stream incl. S1/S2 terminals)
  check('level-reaction rows present', (await page.locator('#m-reactions .lr-row').count()) > 0);
  const reactionsText = await page.locator('#m-reactions').innerText();
  check(
    'level-reaction terminal/state badge visible',
    /HELD|BROKEN|TRAP|BALANCE|WATCH|PHANTOM|TRACKING|APPROACH|TEST/.test(reactionsText),
  );

  // SessionRanges — the 4 sessions of the current trading day
  check('session-ranges 4 rows', (await page.locator('#m-ranges .dtable tbody tr').count()) === 4);
  const rangesText = await page.locator('#m-ranges').innerText();
  check('session-ranges shows a status', /LIVE|CLOSED|UPCOMING/.test(rangesText));

  // live: the dashboard text changes as mock events stream in
  const t0 = await page.locator('.dash').innerText();
  await page.waitForTimeout(3_000);
  const t1 = await page.locator('.dash').innerText();
  check('dashboard updates live', t0 !== t1);

  // ---- Part B: /structure/profile day browser ----
  await page.goto(`${base}/gc/structure/profile`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.st-daybrowse', { timeout: 10_000 });
  await page.waitForTimeout(1_000);
  check('profile day loads a snapshot', (await page.locator('.st-detail-body .mod .t').innerText()).includes('VOLUME PROFILE'));
  check('profile histogram canvas', (await page.locator('.st-detail-body canvas.micro').count()) === 1);
  // step older, then newer — must not error
  await page.locator('.st-daybrowse .chip', { hasText: 'OLDER' }).click();
  await page.waitForTimeout(600);
  await page.locator('.st-daybrowse .chip', { hasText: 'NEWER' }).click();
  await page.waitForTimeout(400);
  check('profile day browser still renders after stepping', (await page.locator('.st-detail-body canvas.micro').count()) === 1);

  // ---- Part C: /structure/reactions RANGE matrix (ISO rows) ----
  await page.goto(`${base}/gc/structure/reactions`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.rangepicker', { timeout: 10_000 });
  await page.fill('input[aria-label="Range start"]', RANGE_START);
  await page.fill('input[aria-label="Range end"]', RANGE_END);
  await page.click('.rangepicker button:has-text("APPLY")');
  await page.waitForTimeout(2_000); // paging + mock latency
  const matrixText = await page.locator('.st-detail-body').innerText();
  check('reactions RANGE renders the outcome × tier matrix', matrixText.includes('OUTCOME'));
  check('reactions matrix has rows', (await page.locator('.st-detail-body .dtable tbody tr').count()) > 0);

  // ---- Part D: dashboard screenshots (both themes) ----
  await page.goto(`${base}/gc/structure`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.grid .mod', { timeout: 15_000 });
  await page.waitForTimeout(2_000);
  for (const theme of ['dark', 'light']) {
    await page.evaluate((t) => (document.documentElement.dataset.theme = t), theme);
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(outDir, `p7-structure-${theme}.png`) });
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
console.log('\nP7 HEADLESS OK — structure dashboard, ISO key-levels hydrate + sort, ISO profile histogram, live reactions, session ranges, profile day-browser, reactions RANGE matrix; zero console errors; screenshots in .artifacts/');
