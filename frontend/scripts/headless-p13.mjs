// P13 headless gate (§5W2 P13): boot the app in mock mode on /gc/intel, let signals
// hydrate, then verify the card "▸ Decision" section (expand → gates chips + component
// bars + tier badge + net scale) and the #m-gated blocked-attempts module (default
// collapsed + count badge → expand → newest-first rows → expand a row → DecisionPanel).
// Zero console errors / pageerrors is a HARD gate; screenshots in both themes.
/* global document -- page.evaluate callbacks run in the browser context */
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5213);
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

  // ---- card "▸ Decision" section ----
  const decToggles = page.locator('#m-signals .sig-decision-toggle');
  const nToggles = await decToggles.count();
  check('at least one signal card carries a Decision section', nToggles > 0);
  // cards WITHOUT emission_decision must NOT show the section (byte-identical): the toggle
  // count is strictly less than the card count (most mock signals omit the key).
  const nCards = await page.locator('#m-signals .sig-card').count();
  check('some cards omit the Decision section (absent-key → no section)', nToggles < nCards);
  if (nToggles > 0) {
    await decToggles.first().click();
    await page.waitForTimeout(200);
    const panel = page.locator('#m-signals .dec-panel').first();
    check('Decision panel renders on expand', (await panel.count()) >= 1);
    check('gate chips render (H1..B1)', (await page.locator('#m-signals .dec-panel .dec-gate').count()) >= 1);
    check('component bars render', (await page.locator('#m-signals .dec-panel .dec-comp').count()) >= 1);
    check('net-vs-floor scale renders', (await page.locator('#m-signals .dec-panel .dec-scale').count()) >= 1);
    check('final tier badge renders', (await page.locator('#m-signals .dec-panel .dec-tier').count()) >= 1);
  }

  // ---- #m-gated blocked attempts ----
  const gated = page.locator('#m-gated');
  check('gated module present', (await gated.count()) === 1);
  check('gated module DEFAULT COLLAPSED', (await gated.getAttribute('class'))?.includes('collapsed') === true);
  check('gated module body hidden while collapsed', (await page.locator('#m-gated .body').count()) === 0);
  check('gated count badge present', (await page.locator('#m-gated .badge').count()) === 1);

  await page.locator('#m-gated .mbtn').click(); // expand the module
  await page.waitForTimeout(300);
  check('gated body renders on expand', (await page.locator('#m-gated .body').count()) === 1);
  const gatedRows = page.locator('#m-gated .gat-row');
  const nGated = await gatedRows.count();
  const gatedEmpty = await page.locator('#m-gated .empty').count();
  // The mock streams a mix of outcomes incl. GATED → rows expected; but the empty state is
  // also valid (a fresh DB) — one of the two must hold, and never a crash.
  check('gated list renders rows OR the enable-dependency empty state', nGated > 0 || gatedEmpty > 0);
  if (nGated > 0) {
    const head = gatedRows.first().locator('.gat-row-head');
    const headText = await head.innerText();
    check('gated row shows failed_gate + net', headText.includes('net'));
    await head.click(); // expand a row
    await page.waitForTimeout(200);
    check('expanded gated row renders a DecisionPanel', (await gatedRows.first().locator('.dec-panel').count()) >= 1);
  } else {
    const emptyText = await page.locator('#m-gated .body').innerText();
    check(
      'empty state names the enable dependency',
      emptyText.includes('no gated attempts') && emptyText.includes('Plan 1 ships in shadow'),
    );
  }

  // ---- screenshots (both themes) ----
  for (const theme of ['dark', 'light']) {
    await page.evaluate((t) => (document.documentElement.dataset.theme = t), theme);
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(outDir, `p13-intel-${theme}.png`), fullPage: true });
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
console.log('\nP13 HEADLESS OK — card Decision section (gates/bars/scale/tier), #m-gated collapsible list + expand, both themes, zero console errors; screenshots in .artifacts/');
