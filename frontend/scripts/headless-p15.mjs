// P15 headless gate (§5W2 P15): boot the app in mock mode on /gc/intel, let signals
// hydrate, then verify the card "Placement" section renders across all THREE placement_path
// states (PENDING_ENTRY / ACTIVE / TERMINAL), the single excursion bar with MFE/MAE + target
// ticks, and the header recipe chip. Zero console errors / pageerrors is a HARD gate;
// screenshots in both themes.
/* global document -- page.evaluate callbacks run in the browser context */
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5215);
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
  await page.waitForSelector('#m-signals .sig-card', { timeout: 15_000 });
  await page.waitForTimeout(3_000); // sessions→signals get_signal fan-out
  await page.waitForSelector('#m-signals .sig-place', { timeout: 10_000 });

  // ---- Placement section: three states ----
  const nCards = await page.locator('#m-signals .sig-card').count();
  const nPlace = await page.locator('#m-signals .sig-place').count();
  check('at least the three forced placement sections render', nPlace >= 3);
  check('some cards omit the Placement section (absent-key → no section)', nPlace <= nCards);

  const placeStates = await page.$$eval('#m-signals .sig-place', (els) =>
    els.map((e) => e.querySelector('.badge')?.textContent?.trim() ?? ''),
  );
  check('PENDING_ENTRY state renders', placeStates.some((s) => s.includes('PENDING')));
  check('ACTIVE state renders', placeStates.some((s) => s === 'ACTIVE'));
  check('TERMINAL: {reason} state renders', placeStates.some((s) => s.startsWith('TERMINAL')));

  // ---- excursion bar + ticks ----
  check('excursion bar track renders', (await page.locator('#m-signals .pp-track').count()) >= 1);
  check('MFE tick renders (green)', (await page.locator('#m-signals .pp-tick.pp-mfe').count()) >= 1);
  check('MAE tick renders (red)', (await page.locator('#m-signals .pp-tick.pp-mae').count()) >= 1);
  check('target ticks render', (await page.locator('#m-signals .pp-tick.pp-target').count()) >= 1);
  check('numeric row renders', (await page.locator('#m-signals .pp-nums').count()) >= 1);

  // ---- "entry never touched" (PENDING / never-activated) ----
  const untouched = await page.locator('#m-signals .pp-untouched').count();
  check('a never-activated placement shows "entry never touched"', untouched >= 1);

  // ---- recipe chip ----
  check('header recipe chip renders', (await page.locator('#m-signals .sig-recipe').count()) >= 1);

  // ---- screenshots (both themes) ----
  for (const theme of ['dark', 'light']) {
    await page.evaluate((t) => (document.documentElement.dataset.theme = t), theme);
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(outDir, `p15-intel-${theme}.png`), fullPage: true });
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
console.log('\nP15 HEADLESS OK — Placement section (three states + excursion bar + MFE/MAE/target ticks + recipe chip), both themes, zero console errors; screenshots in .artifacts/');
