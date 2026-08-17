// Golden-frame gate (§5 P4a golden gate, steps 3-4). Boots the DEV `/dev/golden`
// route (fixture injected, no WS), takes dark+light 1440×900 shots, and asserts
// the engine's actual DOM gutter + probe geometry matches the mockup-derived
// expected values in src/test/fixtures/mockup-golden.json:
//   - visible candle count identical
//   - y-axis price labels identical
//   - the row step and every right-hand band boundary identical (G10 step 4)
//   - gutter level-chip stack order identical + each y within ±2px
//   - last-price chip y within ±2px
//   - session bands present (count matches)
//   - ZERO console errors / pageerrors
// Pixel-diff is advisory only (fonts differ). Any failed assertion exits non-zero.
/* global document, window -- page.evaluate callbacks run in the browser */
import { spawn } from 'node:child_process';
import { mkdir, readFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5199);
const base = `http://localhost:${PORT}`;
const outDir = path.join(root, '.artifacts');
const VIEWPORT = { width: 1440, height: 900 };
const TOL = 2; // ±2px per the gate

const expected = JSON.parse(
  await readFile(path.join(root, 'src', 'test', 'fixtures', 'mockup-golden.json'), 'utf8'),
).expected;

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
/** Key order is not part of the band contract, so compare the entries and not the literal. */
const canon = (o) =>
  JSON.stringify(Object.fromEntries(Object.entries(o ?? {}).sort(([a], [b]) => (a < b ? -1 : 1))));
function check(name, cond, detail) {
  if (cond) console.log(`  ok  ${name}`);
  else failures.push(detail ? `${name} — ${detail}` : name);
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

  await page.goto(`${base}/dev/golden`, { waitUntil: 'networkidle' });
  await page.waitForFunction(() => window.__goldenReady === true, { timeout: 15_000 });
  await page.waitForSelector('#lvl-gutter .lvl', { timeout: 15_000 });
  await page.waitForTimeout(300); // let a frame settle

  // dark + light screenshots (advisory)
  for (const theme of ['dark', 'light']) {
    await page.evaluate((t) => (document.documentElement.dataset.theme = t), theme);
    await page.waitForTimeout(150);
    await page.screenshot({ path: path.join(outDir, `p4a-golden-${theme}.png`) });
  }
  await page.evaluate(() => (document.documentElement.dataset.theme = 'dark'));
  await page.waitForTimeout(120);

  // probe geometry
  const probe = await page.evaluate(() => window.__goldenProbe?.());
  check('probe available', !!probe);
  if (probe) {
    check(
      `candle count === ${expected.candleCount}`,
      probe.candleCount === expected.candleCount,
      `got ${probe.candleCount}`,
    );
    check(
      'y-axis labels identical',
      JSON.stringify(probe.yLabels) === JSON.stringify(expected.yLabels),
      `got ${JSON.stringify(probe.yLabels)} vs ${JSON.stringify(expected.yLabels)}`,
    );
    check(
      `session bands present (=== ${expected.sessionBandCount})`,
      probe.sessionBandCount >= 1 && probe.sessionBandCount === expected.sessionBandCount,
      `got ${probe.sessionBandCount}`,
    );
    // G10 step 4. Worth more here than in jsdom: the unit gate sets the canvas width by
    // hand, so it only proves `bands()` was called with 1384. Here the width comes from
    // the route's own layout in a real browser, so this is the check that the golden frame
    // is actually the 1384-wide narrow arm the fixture's table describes.
    check(
      `row step === ${expected.rowStep}`,
      probe.rowStep === expected.rowStep,
      `got ${probe.rowStep}`,
    );
    check(
      'band boundaries identical',
      canon(probe.bands) === canon(expected.bands),
      `got ${canon(probe.bands)} vs ${canon(expected.bands)}`,
    );
  }

  // DOM gutter chips. The last price is NOT among them since G5b: it is drawn on the
  // canvas inside the price-axis band, so the only thing the DOM can still say about it
  // is that it left, which is what the `#lastpx` check below asserts.
  const dom = await page.evaluate(() => {
    const chips = [...document.querySelectorAll('#lvl-gutter .lvl')].map((el) => ({
      cls: el.className.replace('lvl', '').trim(),
      d: el.querySelector('.d')?.textContent ?? '',
      top: parseFloat(el.style.top),
    }));
    return { chips, hasLastPx: document.querySelector('#lastpx') !== null };
  });

  check(
    `gutter chip count === ${expected.gutter.length}`,
    dom.chips.length === expected.gutter.length,
    `got ${dom.chips.length}`,
  );
  const orderActual = dom.chips.map((c) => `${c.cls}:${c.d}`);
  const orderExpected = expected.gutter.map((c) => `${c.cls}:${c.d}`);
  check(
    'gutter stack order + labels identical',
    JSON.stringify(orderActual) === JSON.stringify(orderExpected),
    `\n    actual:   ${JSON.stringify(orderActual)}\n    expected: ${JSON.stringify(orderExpected)}`,
  );
  if (dom.chips.length === expected.gutter.length) {
    let maxDelta = 0;
    for (let i = 0; i < dom.chips.length; i++) {
      maxDelta = Math.max(maxDelta, Math.abs(dom.chips[i].top - expected.gutter[i].top));
    }
    check(`gutter chip y within ±${TOL}px`, maxDelta <= TOL, `max Δ ${maxDelta.toFixed(2)}px`);
  }
  check(
    'no DOM last-price chip (G5b moved it onto the canvas)',
    dom.hasLastPx === false,
    'found #lastpx in the gutter',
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
console.log(
  '\nP4a GOLDEN-FRAME OK — candle count, y-labels, row step, band boundaries, gutter stack + positions, session bands match; zero console errors.',
);
