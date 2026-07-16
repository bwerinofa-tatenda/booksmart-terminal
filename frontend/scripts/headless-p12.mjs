// P12 headless gate (§5W2 P12): boot the app in mock mode on /gc/intel/specialists,
// let the three specialist domains hydrate, then verify Panel Now (flow super-card +
// dimension cards), the Fusion strip (dominant/pips/directive), the Cycle timeline
// (heatmap columns + time-travel), the Health tiles, the INTEL|SPECIALISTS tab strip
// (+ nav both ways), RANGE paging older, and the empty state. Zero console errors /
// pageerrors is a HARD gate. Screenshots in both themes.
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
// The mock specialist series is anchored ~2026-05-19..05-29 (hourly); this window
// straddles it (the P5/P6/P7 RANGE convention). A far-past window returns zero rows.
const RANGE_START = '2026-05-01';
const RANGE_END = '2026-05-31';
const EMPTY_START = '2019-01-01';
const EMPTY_END = '2019-01-02';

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

async function setRange(page, start, end) {
  await page.fill('input[aria-label="Range start"]', start);
  await page.fill('input[aria-label="Range end"]', end);
  await page.locator('.rangepicker .chip', { hasText: 'APPLY' }).click();
  await page.waitForTimeout(700);
}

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

  await page.goto(`${base}/gc/intel/specialists`, { waitUntil: 'networkidle' });
  await page.waitForSelector('#m-panel-now', { timeout: 15_000 });
  await page.waitForTimeout(1_500); // three-domain hydrate

  // ---- strip + tabs ----
  check('strip title carries INTEL', (await page.locator('.strip .title').innerText()).includes('INTEL'));
  check('INTEL|SPECIALISTS tab strip present', (await page.locator('.spc-tabs .spc-tab').count()) === 2);
  check('SPECIALISTS tab is active', (await page.locator('.spc-tab.on').innerText()).includes('SPECIALISTS'));

  // ---- Panel Now (#m-panel-now) ----
  check('panel-now module present', (await page.locator('#m-panel-now').count()) === 1);
  check('flow super-card present', (await page.locator('#m-panel-now .spc-flowcard').count()) === 1);
  check('flow fold has SVI + CUM-DELTA sub-cells', (await page.locator('#m-panel-now .spc-subcell').count()) === 2);
  check('four dimension cards present', (await page.locator('#m-panel-now .spc-card').count()) === 4);
  check('a confidence bar renders', (await page.locator('#m-panel-now .spc-conf').count()) > 0);
  check('panel-now default title is PANEL NOW', (await page.locator('#m-panel-now .t').innerText()) === 'PANEL NOW');

  // ---- Fusion strip (#m-fusion) ----
  check('fusion module present', (await page.locator('#m-fusion').count()) === 1);
  check('fusion 6 pips render', (await page.locator('#m-fusion .spc-pip').count()) === 6);
  check('fusion dominant badge renders', (await page.locator('#m-fusion .spc-dominant').count()) === 1);
  check('fusion directive badge renders', (await page.locator('#m-fusion .spc-directive').count()) === 1);
  check('fusion alignment bar renders', (await page.locator('#m-fusion .spc-align-bar').count()) === 1);

  // ---- Cycle timeline (#m-panel-history) ----
  check('timeline module present', (await page.locator('#m-panel-history').count()) === 1);
  const colCount = await page.locator('#m-panel-history .spc-tl-col').count();
  check('timeline renders cycle columns', colCount > 0);
  check('timeline renders heat cells', (await page.locator('#m-panel-history .spc-cell').count()) > 0);
  check('timeline row labels incl FUSION + DIRECTIVE', /FUSION[\s\S]*DIRECTIVE/.test(await page.locator('#m-panel-history .spc-tl-labels').innerText()));
  // P12-1: the MECH row renders under DIRECTIVE (Plan 3 mech_directives), with a small
  // ✕ on match_bias-false cells (mech directive disagreed with the brain it was diffed against).
  check('timeline MECH row renders under DIRECTIVE (Plan 3 mech_directives)', /FUSION[\s\S]*DIRECTIVE[\s\S]*MECH/.test(await page.locator('#m-panel-history .spc-tl-labels').innerText()));
  check('timeline MECH row shows ✕ disagreement markers (match_bias false)', (await page.locator('#m-panel-history .spc-cell.spc-x').count()) > 0);

  // ---- Health tiles (#m-spec-health) ----
  check('health module present', (await page.locator('#m-spec-health').count()) === 1);
  check('health tiles render', (await page.locator('#m-spec-health .spc-htile').count()) > 0);

  // ---- time-travel: click the oldest column → TIME-TRAVEL, then RETURN ----
  await page.locator('#m-panel-history .spc-tl-col').first().click();
  await page.waitForTimeout(250);
  check('clicking a column time-travels Panel Now', (await page.locator('#m-panel-now .t').innerText()) === 'PANEL · TIME-TRAVEL');
  await page.locator('#m-panel-history .spc-live-dot').click();
  await page.waitForTimeout(250);
  check('the live-dot returns to newest (PANEL NOW)', (await page.locator('#m-panel-now .t').innerText()) === 'PANEL NOW');

  // ---- tab nav: INTEL → back to SPECIALISTS ----
  await page.locator('.spc-tab', { hasText: 'INTEL' }).first().click();
  await page.waitForTimeout(600);
  check('INTEL tab navigates to the intel dashboard (#m-briefs)', (await page.locator('#m-briefs').count()) === 1);
  await page.locator('.spc-tab', { hasText: 'SPECIALISTS' }).first().click();
  await page.waitForSelector('#m-panel-now', { timeout: 10_000 });
  check('SPECIALISTS tab returns to the specialists dashboard', (await page.locator('#m-panel-now').count()) === 1);
  await page.waitForTimeout(1_000);

  // ---- RANGE pages older ----
  await setRange(page, RANGE_START, RANGE_END);
  check('RANGE renders timeline columns (paged older via before)', (await page.locator('#m-panel-history .spc-tl-col').count()) > 0);
  check('RANGE renders Panel Now for the window', (await page.locator('#m-panel-now .spc-flowcard').count()) === 1);

  // ---- screenshots (both themes) ----
  for (const theme of ['dark', 'light']) {
    await page.evaluate((t) => (document.documentElement.dataset.theme = t), theme);
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(outDir, `p12-specialists-${theme}.png`) });
  }
  await page.evaluate(() => (document.documentElement.dataset.theme = 'dark'));

  // ---- empty state (a window with no cycles) ----
  await setRange(page, EMPTY_START, EMPTY_END);
  const emptyText = await page.locator('#m-panel-now').innerText();
  check('empty state names the real write-trigger (hourly cycle, market open)', emptyText.includes('hourly cycle'));
  check('empty state does NOT name a phantom env flag', !emptyText.includes('AI_SPECIALIST_ENABLED'));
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
console.log('\nP12 HEADLESS OK — panel now (flow super-card + dims), fusion strip (pips/dominant/directive), cycle timeline + time-travel + MECH row (✕ on match_bias-false), health tiles, tab strip + nav, RANGE paging, empty state; zero console errors; screenshots in .artifacts/');
