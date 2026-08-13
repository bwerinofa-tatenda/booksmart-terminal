// UI-scale headless gate for the chart page.
//
// `uiScale.cssContract.test.ts` proves the STYLESHEET is in rem. It cannot prove the page
// renders correctly, because jsdom does not do layout and every unit test runs at 100%,
// where rem and px agree by construction. The operator's actual objection was about geometry
// at the other two steps: converting one declaration would scale the timeframe buttons while
// their neighbours in the same bar stayed put, and at 90% or 110% the control bar would
// misalign. That is a claim about numbers in a real layout engine, so it is measured here.
//
// Four quantities per scale step, all resolved from the running page:
//
//   root          the `html` font-size the whole rem system hangs off.
//   chrome        the four converted declarations, which MUST move with the scale.
//   exempt        `.lvl .p` and `#lastpx`, which MUST NOT, because they are pinned to canvas
//                 text drawn from FS_MAP and to a px exclusion band the engine computes.
//   bar text      every text-bearing element inside `#chartbar`, which must all move by the
//                 SAME ratio. This is the operator's objection stated as a measurement: a bar
//                 whose members scale by different ratios is a bar that misaligns.
//
// The control arm at the end re-pins `.tf button` to px, which is exactly the half-fix that
// was rejected, and requires the bar-ratio assertion to fail. Without it that assertion would
// have no demonstrated failing mode, which is how a green check once reported a misalignment
// the operator could see on screen.
/* global document, getComputedStyle -- page.evaluate callbacks run in the browser */
import { spawn } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5231);
const base = `http://localhost:${PORT}`;
const VIEWPORT = { width: 1440, height: 900 };

// The scale steps and the root px each must produce (theme/uiScale.ts UI_SCALE_ROOT_PX).
const STEPS = [
  { pct: 90, rootPx: 14.4 },
  { pct: 100, rootPx: 16 },
  { pct: 110, rootPx: 17.6 },
];

// The four converted declarations, with the px each carried before conversion. At 100% the
// page must still render exactly these numbers, or the conversion changed the design.
// `jumplive` was 10 until the U1 bar was rebuilt as five individual buttons and enlarged on
// the operator's instruction; it moved to 0.875rem in the same change. The number is updated
// here rather than left to fail, because this gate pins the REM RELATIONSHIP (does the size
// track the root at 90/100/110%), not any particular design value. Freezing 10px forever
// would make every deliberate resize look like a regression.
const CHROME = { tf: 10, ohlc: 10.5, histpill: 9.5, jumplive: 14 };

// Sub-pixel rounding only. Font sizes resolve to fractional px, so this can be tight.
const EPS = 0.02;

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

// One page-context function so every number comes from a single layout pass.
function measureInPage(pct) {
  document.documentElement.dataset.uiScale = String(pct);
  const size = (sel) => {
    const el = document.querySelector(sel);
    return el === null ? null : parseFloat(getComputedStyle(el).fontSize);
  };
  const bar = document.querySelector('#chartbar');
  const barText =
    bar === null
      ? []
      : [...bar.querySelectorAll('*')]
          .filter((el) =>
            [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim() !== ''),
          )
          .map((el) => ({
            id: `${el.tagName.toLowerCase()}${el.id === '' ? '' : `#${el.id}`}.${String(el.className)}`.trim(),
            size: parseFloat(getComputedStyle(el).fontSize),
          }));
  return {
    root: parseFloat(getComputedStyle(document.documentElement).fontSize),
    tf: size('.tf button'),
    ohlc: size('#ohlc'),
    histpill: size('#histpill'),
    jumplive: size('#jumplive'),
    lvl: size('.lvl .p'),
    lastpx: size('#lastpx'),
    barText,
  };
}

/** Largest spread between per-element scale ratios across two steps. 0 means they move together. */
function ratioSpread(lo, hi) {
  const n = Math.min(lo.barText.length, hi.barText.length);
  const ratios = [];
  for (let i = 0; i < n; i += 1) ratios.push(hi.barText[i].size / lo.barText[i].size);
  if (ratios.length === 0) return { spread: Number.NaN, ratios };
  return { spread: Math.max(...ratios) - Math.min(...ratios), ratios };
}

let browser;
const byPct = new Map();
let control = null;
try {
  await waitForServer(`${base}/`);
  browser = await chromium.launch();
  const page = await browser.newPage({ viewport: VIEWPORT, colorScheme: 'dark' });
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(`[console.error] ${m.text()}`);
  });
  page.on('pageerror', (e) => errors.push(`[pageerror] ${e.message}`));

  await page.goto(`${base}/gc/chart`, { waitUntil: 'networkidle' });
  await page.waitForSelector('#chartbar .tf button', { timeout: 15_000 });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(600);

  for (const { pct } of STEPS) {
    byPct.set(pct, await page.evaluate(measureInPage, pct));
    await page.waitForTimeout(120);
  }

  // CONTROL: the half-fix the operator rejected, applied on top of the real one. `.tf button`
  // goes back to a hard px while its neighbours keep scaling, which is precisely the state
  // that misaligns the bar. The bar-ratio assertion MUST fail here.
  await page.addStyleTag({ content: '#chartbar .tf button{font-size:10px !important}' });
  await page.waitForTimeout(200);
  const cLo = await page.evaluate(measureInPage, 90);
  await page.waitForTimeout(120);
  const cHi = await page.evaluate(measureInPage, 110);
  control = ratioSpread(cLo, cHi);

  const at = (pct) => byPct.get(pct);
  const m100 = at(100);

  console.log('\n  scale   root    .tf    #ohlc  #histpill  #jumplive   .lvl .p   #lastpx');
  for (const { pct } of STEPS) {
    const r = at(pct);
    const f = (v) => (v === null ? '   n/a' : v.toFixed(3).padStart(6));
    console.log(
      `   ${String(pct).padEnd(5)} ${f(r.root)} ${f(r.tf)} ${f(r.ohlc)}    ${f(r.histpill)}     ${f(r.jumplive)}    ${f(r.lvl)}   ${f(r.lastpx)}`,
    );
  }
  console.log(`\n  #chartbar text elements measured: ${m100.barText.length}`);
  for (const b of m100.barText) console.log(`    ${b.size.toFixed(3).padStart(7)}  ${b.id}`);

  // Premise: the scale really is being applied, so every number below means something.
  const wrongRoot = STEPS.filter(({ pct, rootPx }) => Math.abs(at(pct).root - rootPx) > EPS);
  check(
    'each scale step drives the documented root font-size (14.4 / 16 / 17.6)' +
      (wrongRoot.length > 0
        ? `, wrong: ${wrongRoot.map(({ pct }) => `${pct}=${at(pct).root}`).join(', ')}`
        : ''),
    wrongRoot.length === 0,
  );

  const missing = Object.keys(CHROME).filter((k) => m100[k] === null);
  check(
    `all four converted chrome elements are present on the page${missing.length > 0 ? `, missing: ${missing.join(', ')}` : ''}`,
    missing.length === 0,
  );

  // Appearance-identical at 100%, measured in a browser rather than asserted from the file.
  const wrong100 = Object.entries(CHROME).filter(
    ([k, px]) => m100[k] === null || Math.abs(m100[k] - px) > EPS,
  );
  check(
    'at 100% the converted chrome renders at exactly its original px' +
      (wrong100.length > 0
        ? `, wrong: ${wrong100.map(([k, px]) => `${k}=${m100[k]} want ${px}`).join(', ')}`
        : ''),
    wrong100.length === 0,
  );

  // The fix itself: the chrome now moves with the setting.
  const notScaling = [];
  for (const { pct } of STEPS) {
    for (const k of Object.keys(CHROME)) {
      const want = (CHROME[k] * pct) / 100;
      if (at(pct)[k] === null || Math.abs(at(pct)[k] - want) > EPS)
        notScaling.push(`${k}@${pct}=${at(pct)[k]} want ${want.toFixed(3)}`);
    }
  }
  check(
    `the converted chrome scales with the setting at every step${notScaling.length > 0 ? `, wrong: ${notScaling.join(', ')}` : ''}`,
    notScaling.length === 0,
  );

  // The exemptions: pinned to canvas geometry, so they must NOT move.
  const exemptPresent = m100.lvl !== null && m100.lastpx !== null;
  check(
    `the exempt gutter elements rendered, so the check below is not vacuous (.lvl .p=${m100.lvl}, #lastpx=${m100.lastpx})`,
    exemptPresent,
  );
  const moved = [];
  for (const key of ['lvl', 'lastpx']) {
    const vals = STEPS.map(({ pct }) => at(pct)[key]);
    if (vals.some((v) => v === null)) continue;
    if (Math.max(...vals) - Math.min(...vals) > EPS) moved.push(`${key}=${vals.join('/')}`);
  }
  check(
    `the exempt gutter elements hold one size across all three steps${moved.length > 0 ? `, moved: ${moved.join(', ')}` : ''}`,
    moved.length === 0 && exemptPresent,
  );

  // The operator's objection, as a number: nothing in the control bar scales differently
  // from anything else in it.
  const { spread, ratios } = ratioSpread(at(90), at(110));
  console.log(`\n  #chartbar 90->110 ratios: ${ratios.map((r) => r.toFixed(4)).join(' ')}`);
  check(
    `every text element in #chartbar scales by the same ratio (spread ${spread.toFixed(5)} <= ${EPS}), so the bar cannot misalign`,
    Number.isFinite(spread) && spread <= EPS && ratios.length > 1,
  );

  console.log(`  control (.tf button re-pinned to px) spread: ${control.spread.toFixed(5)}`);
  check(
    `WITH the rejected half-fix the bar DOES split (control spread ${control.spread.toFixed(5)} > ${EPS}), so the assertion above can fail`,
    Number.isFinite(control.spread) && control.spread > EPS,
  );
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
console.log('\nUI-SCALE HEADLESS OK: chart chrome scales, the gutter stays pinned, the bar holds together');
