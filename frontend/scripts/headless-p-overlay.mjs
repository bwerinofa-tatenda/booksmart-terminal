// Overlay historical-hydrate gate (backfill plan Phase B). Boots the app in mock mode
// on /gc/chart with the LIVE stream SUPPRESSED (`?live=0`) and the clock frozen to the
// mock history anchor (so the `get_bars` window — anchored at Date.now() — overlaps the
// `get_history` overlay series), then proves the chart cold-opens FULLY DRESSED from the
// hydrate alone (ZERO live events): large-trade marks, absorption/sweep pins, level
// reactions, key levels, and a seeded volume profile. Both themes; zero console errors
// / pageerrors is a HARD gate.
/* global document, window -- page.evaluate callbacks run in the browser context */
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5201);
const base = `http://localhost:${PORT}`;
const outDir = path.join(root, '.artifacts');
const VIEWPORT = { width: 1440, height: 900 };

// The mock history series is anchored at HISTORY_ANCHOR_S = 1_780_000_000 (services/
// mock/history.ts); freezing Date.now() here anchors the mock `get_bars` series (which
// tracks Date.now(), services/mock/bars.ts) to the same instant, so the overlay fan-out
// window [oldest bar, now] overlaps the history series and the hydrate returns rows.
const ANCHOR_MS = 1_780_000_000 * 1000;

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

  // Freeze Date.now() to the anchor BEFORE any app module evaluates (bars anchor reads
  // it at import). Real timers stay live so request/reply + rAF settle normally.
  await page.clock.setFixedTime(new Date(ANCHOR_MS));

  // Cold open with the live stream OFF — overlays can ONLY come from the hydrate.
  await page.goto(`${base}/gc/chart?live=0`, { waitUntil: 'networkidle' });
  await page.waitForSelector('#cv', { timeout: 15_000 });

  // Wait for the overlay hydrate to populate (no live events will ever arrive).
  await page.waitForFunction(() => (window.__overlayProbe?.()?.largeTrades ?? 0) > 0, { timeout: 15_000 });
  const probe = await page.evaluate(() => window.__overlayProbe?.());

  check('overlay probe available', !!probe);
  if (probe) {
    check('large-trade marks hydrated', probe.largeTrades > 0, `got ${probe.largeTrades}`);
    check('absorption OR sweep pins hydrated', probe.absorption > 0 || probe.sweeps > 0, `abs ${probe.absorption} / swp ${probe.sweeps}`);
    check('liquidity markers hydrated', probe.markers > 0, `got ${probe.markers}`);
    check('level reactions hydrated', probe.reactions > 0, `got ${probe.reactions}`);
    check('key levels hydrated', probe.keyLevels > 0, `got ${probe.keyLevels}`);
    check('volume profile seeded', probe.vp === true, `got ${probe.vp}`);
  }

  // Key levels + VP structural levels render to the DOM gutter (proof they reach the draw).
  check('level gutter chips rendered', (await page.locator('#lvl-gutter .lvl').count()) > 0);

  // Both themes render without error; capture reference shots.
  for (const theme of ['dark', 'light']) {
    await page.evaluate((t) => (document.documentElement.dataset.theme = t), theme);
    await page.waitForTimeout(200);
    await page.screenshot({ path: path.join(outDir, `p-overlay-cold-${theme}.png`) });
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
console.log('\nP-OVERLAY COLD-OPEN OK — marks + pins + reactions + key levels + volume profile hydrated with ZERO live events, both themes; zero console errors.');
