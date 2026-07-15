// P9 headless gate (§5 P9): boot the app in mock mode on /gc/intel, let briefs +
// signals hydrate + stream, then verify the BriefsReader (list + parsed sections +
// lazy-load + raw-markdown fallback), the SignalBoard (3 lifecycle columns + cards +
// reasoning toggle + timeline), the INTEL strip chips, and live lifecycle updates.
// Zero console errors / pageerrors is a HARD gate.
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

  await page.goto(`${base}/gc/intel`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.grid .mod', { timeout: 15_000 });
  await page.waitForTimeout(4_000); // briefs list + sessions→signals load + live events

  // ---- strip ----
  check('strip title INTEL', (await page.locator('.strip .title').innerText()).includes('INTEL'));
  const chipKeys = await page.locator('.strip .chip .k').allInnerTexts();
  for (const k of ['LATEST BRIEF', 'ACTIVE', 'LAST OUTCOME', 'KZ']) {
    check(`strip chip "${k}" present`, chipKeys.includes(k));
  }

  // ---- BriefsReader (#m-briefs) ----
  check('briefs module present', (await page.locator('#m-briefs').count()) === 1);
  const itemCount = await page.locator('#m-briefs .br-item').count();
  check('brief list renders items', itemCount > 0);
  check('reader renders content for the auto-selected newest', (await page.locator('#m-briefs .br-reader .md').count()) >= 1);

  // Click through items → observe BOTH a parsed 5-section render AND a raw-markdown
  // fallback (get_brief returns weekly recaps for id % 3 === 0). Also proves lazy-load.
  let sawSections = false;
  let sawRawFallback = false;
  const toScan = Math.min(itemCount, 14);
  for (let i = 0; i < toScan; i++) {
    await page.locator('#m-briefs .br-item').nth(i).click();
    await page.waitForTimeout(220); // lazy get_brief
    const sections = await page.locator('#m-briefs .br-section').count();
    const md = await page.locator('#m-briefs .br-reader .md').count();
    if (sections > 0) sawSections = true;
    if (sections === 0 && md > 0) sawRawFallback = true;
    if (sawSections && sawRawFallback) break;
  }
  check('a brief parses into canonical section cards (parseBrief happy path)', sawSections);
  check('a header-less brief falls back to raw markdown (parseBrief fallback)', sawRawFallback);

  // ---- SignalBoard (#m-signals) ----
  check('signals module present', (await page.locator('#m-signals').count()) === 1);
  check('board has 3 lifecycle columns', (await page.locator('#m-signals .sig-col').count()) === 3);
  const cardCount = await page.locator('#m-signals .sig-card').count();
  check('signal cards render', cardCount > 0);
  const boardText = await page.locator('#m-signals').innerText();
  check('column labels present', /ACTIVE|WAITING/.test(boardText) && boardText.includes('HIT') && boardText.includes('INVALIDATED'));
  check('cards show entry/conviction fields', boardText.includes('ENTRY'));

  // reasoning toggle expands (when a card carries bias_reasoning)
  const toggles = page.locator('#m-signals .sig-reason-toggle');
  if ((await toggles.count()) > 0) {
    await toggles.first().click();
    await page.waitForTimeout(150);
    check('reasoning expands on toggle', (await page.locator('#m-signals .sig-reason').count()) >= 1);
  } else {
    check('reasoning toggle present on at least one card', false);
  }
  // per-signal timeline present on at least one card
  check('per-signal timeline rows render', (await page.locator('#m-signals .sig-tl-row').count()) > 0);

  // ---- live lifecycle updates (mock streams SIGNAL_CREATED/UPDATED/MARKET_BRIEF) ----
  const t0 = await page.locator('.dash').innerText();
  await page.waitForTimeout(4_000);
  const t1 = await page.locator('.dash').innerText();
  check('dashboard updates live', t0 !== t1);

  // ---- screenshots (both themes) ----
  for (const theme of ['dark', 'light']) {
    await page.evaluate((t) => (document.documentElement.dataset.theme = t), theme);
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(outDir, `p9-intel-${theme}.png`) });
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
console.log('\nP9 HEADLESS OK — briefs list+parse+lazy-load+fallback, signal board 3 columns+cards+reasoning+timeline, INTEL strip, live updates; zero console errors; screenshots in .artifacts/');
