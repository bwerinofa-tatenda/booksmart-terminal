// P14 headless gate (§5W2 P14): boot the app in mock mode on /gc/flow, let the
// #m-regime-transitions ribbon hydrate, then verify the span-12 module + RangePicker, a
// marker per confirmed transition covering ALL SIX kinds and every grade color + the ✉
// advisory tick, and the hover tooltip (full story + the C1/C3/C4 triplet for ONSET/REVERSAL).
// Zero console errors / pageerrors is a HARD gate; screenshots in both themes.
/* global document -- page.evaluate callbacks run in the browser context */
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5214);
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

const ALL_KINDS = ['ONSET', 'REVERSAL', 'ESCALATION', 'FADE', 'FLAP_RESOLVE', 'VOL_SHIFT'];
const ALL_GRADE_CLASSES = ['rt-aligned', 'rt-watch', 'rt-mute', 'rt-neut'];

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

  await page.goto(`${base}/gc/flow`, { waitUntil: 'networkidle' });
  await page.waitForSelector('#m-regime-transitions', { timeout: 15_000 });
  await page.waitForSelector('#m-regime-transitions .rt-mark', { timeout: 15_000 });

  // ---- module shell + RangePicker ----
  const mod = page.locator('#m-regime-transitions');
  check('regime-transitions module present', (await mod.count()) === 1);
  check(
    'module is span-12',
    (await mod.evaluate((el) => el.style.gridColumn)) === 'span 12',
  );
  check('RangePicker present (RANGE reuse)', (await mod.locator('.rangepicker').count()) === 1);

  // ---- markers: coverage of every kind + grade + the ✉ tick ----
  const marks = page.locator('#m-regime-transitions .rt-mark');
  const nMarks = await marks.count();
  check('ribbon renders markers', nMarks > 0);

  const kinds = new Set(
    await marks.evaluateAll((els) => els.map((e) => e.getAttribute('data-kind'))),
  );
  for (const k of ALL_KINDS) check(`ribbon renders a ${k} marker`, kinds.has(k));

  const classSets = await marks.evaluateAll((els) => els.map((e) => [...e.classList]));
  for (const g of ALL_GRADE_CLASSES) {
    check(`a marker carries the ${g} grade color`, classSets.some((c) => c.includes(g)));
  }
  check(
    'ONSET markers are ▲ or ▼ per direction',
    (await page.locator('#m-regime-transitions [data-kind="ONSET"] .rt-glyph').allInnerTexts())
      .every((g) => g === '▲' || g === '▼'),
  );
  check('at least one ✉ advisory tick renders', (await page.locator('#m-regime-transitions .rt-adv').count()) > 0);

  // ---- hover tooltip: full story + the ONSET conjunction triplet ----
  await page.locator('#m-regime-transitions [data-kind="ONSET"]').first().hover();
  await page.waitForSelector('#m-regime-transitions .rt-tip', { timeout: 5_000 });
  const story = await page.locator('#m-regime-transitions .rt-tip .rt-tip-story').first().innerText();
  check('tooltip story reads {prev} → {new} (window) · pts · vol · held', /→.*\(.*\).*pts.*vol.*held/.test(story));
  check('ONSET tooltip carries the C1/C3/C4 triplet', (await page.locator('#m-regime-transitions .rt-tip .rt-tip-conj').count()) >= 1);
  const triplet = await page.locator('#m-regime-transitions .rt-tip .rt-tip-conj').first().innerText();
  check('triplet lists C1 vol / C3 flow / C4 brief', triplet.includes('C1 vol') && triplet.includes('C3 flow') && triplet.includes('C4 brief'));

  // ---- screenshots (both themes) ----
  for (const theme of ['dark', 'light']) {
    await page.evaluate((t) => (document.documentElement.dataset.theme = t), theme);
    await page.waitForTimeout(300);
    await page.locator('#m-regime-transitions').scrollIntoViewIfNeeded();
    await page.screenshot({ path: path.join(outDir, `p14-flow-${theme}.png`), fullPage: true });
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
console.log('\nP14 HEADLESS OK — regime-transitions ribbon: every kind/grade marker + ✉, hover story + C1/C3/C4 triplet, both themes, zero console errors; screenshots in .artifacts/');
