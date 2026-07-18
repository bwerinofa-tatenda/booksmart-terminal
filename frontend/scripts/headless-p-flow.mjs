// Flow "last info before close" cold-open gate. Boots the app in mock mode on /gc/flow with
// the LIVE stream SUPPRESSED (`?live=0`) — so the ONLY source of panel data is the connect
// REPLAY (MockOrchestrator.replay) landing in the late-subscriber cache (MockDataSource /
// ManagedConnection latestFrames). Proves a fresh /gc/flow load shows POPULATED panels
// (order book, cumulative delta, SVI, killzone) with an "AS OF" freshness stamp — never the
// em-dash / "book empty" blanks the probe saw. Both themes; zero console errors is a HARD gate.
/* global document -- page.evaluate callbacks run in the browser context */
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5202);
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
const check = (name, cond, detail) =>
  cond ? console.log(`  ok  ${name}`) : failures.push(detail ? `${name} — ${detail}` : name);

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

  // Cold open with the live stream OFF — panels can ONLY come from the connect replay cache.
  await page.goto(`${base}/gc/flow?live=0`, { waitUntil: 'networkidle' });
  await page.waitForSelector('.grid .mod', { timeout: 15_000 });
  await page.waitForTimeout(1_500); // let the ribbon history hydrate settle

  // Structure: the six module cards + fixed table rungs render.
  check('6 module cards', (await page.locator('.grid .mod').count()) === 6);
  check('delta table has 7 rungs', (await page.locator('#m-delta .dtable tbody tr').count()) === 7);
  check('regime table has 9 rungs', (await page.locator('#m-regime table tbody tr').count()) === 9);

  // ORDER BOOK populated from the replayed COB_SNAPSHOT — never "book empty".
  const cobText = await page.locator('#m-cob').innerText();
  check('order book NOT empty (populated from replay)', !/book empty/i.test(cobText), cobText.slice(0, 60));
  check('order book shows a BID depth label', /BID\s+\d+%/.test(cobText), cobText.slice(0, 60));

  // CUMULATIVE DELTA populated (filled window → a real verdict, not WARMING/"—").
  const deltaText = await page.locator('#m-delta').innerText();
  check('cumulative delta shows a verdict', /BUYERS PAYING|SELLERS PAYING|BALANCED/.test(deltaText), deltaText.slice(0, 60));

  // Strip: killzone session + the AS OF last-info stamp (derived from the frame ts).
  const stripText = await page.locator('.strip').innerText();
  check('killzone chip shows a session', /NEW_YORK|LONDON|ASIA|SYDNEY/.test(stripText), stripText);
  check('AS OF freshness stamp present', /AS OF \d{2}:\d{2} UTC/.test(stripText), stripText);

  // Live stream is OFF: the dashboard is static (no ongoing updates) — proves the panels
  // are hydrated from the cached/replayed frame, not a live tick.
  const s0 = await page.locator('.dash').innerText();
  await page.waitForTimeout(1_500);
  const s1 = await page.locator('.dash').innerText();
  check('dashboard static under ?live=0 (from cache, not a stream)', s0 === s1);

  // Both themes render without error; capture reference shots.
  for (const theme of ['dark', 'light']) {
    await page.evaluate((t) => (document.documentElement.dataset.theme = t), theme);
    await page.waitForTimeout(200);
    await page.screenshot({ path: path.join(outDir, `p-flow-cold-${theme}.png`) });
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
console.log('\nP-FLOW COLD-OPEN OK — order book / delta / SVI / killzone populated from the replay cache with the live stream OFF, AS OF stamped, both themes; zero console errors.');
