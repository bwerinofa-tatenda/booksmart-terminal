// Heatmap gate (POC plan step 3.6). Boots the DEV `/dev/heatmap` route, feeds a
// synthetic BKH2 stream of 2,410 grid slots with a 5-slot gap injected at slot
// 1,200, and reads one row of the drawing buffer back off the GPU:
//   - the ring has wrapped (2,400 columns drawable out of 2,410 delivered)
//   - gl.getError() is zero on both reads
//   - the row is a book and not a blank canvas
//   - every pixel that maps onto the injected gap is the scar colour
//   - no pixel outside the gap is
//   - ZERO console errors / pageerrors
// Any failed assertion exits non-zero.
//
// The stream is INJECTED rather than received. Every headless gate here runs the
// dev server under VITE_USE_MOCK, and that branch of DataSourceProvider builds a
// data source that wires no heat callback at all, so `heatMailboxes` would stay
// empty however long this waited. `window.__heatProbe` is the way in, and the
// page installs it under `import.meta.env.DEV` only.
/* global document, window -- page.evaluate callbacks run in the browser */
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { GROUND, SCAR, frameBytes, toBase64 } from './heatFixture.mjs';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5203);
const base = `http://localhost:${PORT}`;
const outDir = path.join(root, '.artifacts');

// Wider than the 2,400-column ring on purpose. At 1440 the canvas is narrower
// than the ring, several columns share a pixel, and a 5-column gap lands on
// three pixels or two; here every column gets at least one of its own.
const VIEWPORT = { width: 2560, height: 1440 };

/* -- the fixture ----------------------------------------------------------- */

/** 2,410 delivered against a 2,400 ring, so the scar is read after a wrap. */
const SLOTS = 2410;
const GAP_FIRST = 1200;
const GAP_LEN = 5;

// The base tick is left at its default here, so no column ever leaves the band
// and D17 never re-derives. Forcing that is the bench's job, not the gate's.
const frames = [];
for (let slot = 0; slot < SLOTS; slot += 1) {
  if (slot >= GAP_FIRST && slot < GAP_FIRST + GAP_LEN) continue; // the injected gap
  frames.push(toBase64(frameBytes(slot)));
}

/** How far off the shader's own colour a pixel may sit and still match. */
const TOL = 2;

/* -- server ---------------------------------------------------------------- */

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

  await page.goto(`${base}/dev/heatmap?heat=1`, { waitUntil: 'networkidle' });
  await page.waitForFunction(() => window.__heatProbe !== undefined, { timeout: 15_000 });
  await page.waitForSelector('[data-testid="heatmap-dev"] canvas', { timeout: 15_000 });

  // Chunked because the whole stream is about 1.8 MB of base64 and one argument
  // that size is a slow round trip rather than a failure.
  const CHUNK = 200;
  for (let i = 0; i < frames.length; i += CHUNK) {
    await page.evaluate((b64s) => {
      const bufs = b64s.map((s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0)).buffer);
      window.__heatProbe?.feed(bufs);
    }, frames.slice(i, i + CHUNK));
  }
  await page.waitForTimeout(300); // let the page's own frame clock write the readout

  const readout = await page.evaluate(
    () => document.querySelector('[data-testid="heatmap-dev"]')?.textContent ?? '',
  );
  const shown = Number(/(\d+) columns/.exec(readout)?.[1] ?? -1);
  // Premise for every pixel assertion below: the ring wrapped, so the oldest
  // drawable slot is the newest minus 2,399 and the gap sits where this says.
  check('the ring wrapped: 2400 columns drawable', shown === 2400, `readout said "${readout}"`);

  const sample = await page.evaluate(() => {
    const probe = window.__heatProbe;
    if (probe === undefined) return null;
    const bottom = probe.sample(0);
    if (bottom === null) return null;
    return { bottomError: bottom.error, mid: probe.sample(Math.floor(bottom.height / 2)) };
  });
  check('the probe returned a sample', sample !== null && sample.mid !== null);
  await page.screenshot({ path: path.join(outDir, 'p3-heatmap-dev.png') });

  if (sample?.mid) {
    const { width, height, error, pixels } = sample.mid;
    check(
      'gl.getError() is zero on both reads',
      error === 0 && sample.bottomError === 0,
      `mid ${error}, bottom ${sample.bottomError}`,
    );

    const near = (i, rgb) =>
      Math.abs(pixels[i * 4] - rgb[0]) <= TOL &&
      Math.abs(pixels[i * 4 + 1] - rgb[1]) <= TOL &&
      Math.abs(pixels[i * 4 + 2] - rgb[2]) <= TOL;

    const colours = new Set();
    for (let i = 0; i < width; i += 1) {
      colours.add(`${pixels[i * 4]},${pixels[i * 4 + 1]},${pixels[i * 4 + 2]}`);
    }
    check(
      'the canvas is a book, not a blank field',
      colours.size >= 8,
      `${colours.size} distinct colours across ${width}px at y=${Math.floor(height / 2)}`,
    );

    // The shader's own column mapping, mirrored: `x = int(gl_FragCoord.x /
    // uResolution.x * uVisibleColumns)`, newest at the right edge. Deriving it
    // rather than assuming a pixels-per-column ratio, since the shell chrome
    // decides the width.
    const colAt = (i) => Math.floor(((i + 0.5) / width) * shown);
    const oldest = SLOTS - 1 - (shown - 1); // slot index of the leftmost column
    const gapFrom = GAP_FIRST - oldest;
    const gapTo = gapFrom + GAP_LEN - 1;

    const inGap = [];
    const away = [];
    for (let i = 0; i < width; i += 1) {
      const col = colAt(i);
      if (col >= gapFrom && col <= gapTo) inGap.push(i);
      else if (Math.abs(col - gapFrom) > 5 && Math.abs(col - gapTo) > 5) away.push(i);
    }

    // Premise. A gap that maps onto no pixel would satisfy `every` vacuously,
    // which is the whole assertion passing on a canvas nobody looked at.
    check('the injected gap maps onto at least one pixel', inGap.length > 0, `${width}px / ${shown} columns`);
    check(
      `the 5-column gap is a scar (${inGap.length}px)`,
      inGap.length > 0 && inGap.every((i) => near(i, SCAR)),
      inGap
        .slice(0, 8)
        .map((i) => `${i}:${pixels[i * 4]},${pixels[i * 4 + 1]},${pixels[i * 4 + 2]}`)
        .join(' '),
    );
    check(
      'nothing outside the gap is a scar',
      away.every((i) => !near(i, SCAR)),
      `${away.filter((i) => near(i, SCAR)).length} of ${away.length}px`,
    );
    check(
      'the delivered columns drew their book rather than ground',
      away.filter((i) => near(i, GROUND)).length === 0,
      `${away.filter((i) => near(i, GROUND)).length} ground pixels outside the gap`,
    );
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
console.log(
  '\nHEATMAP GATE OK — ring wrapped, getError zero, book drawn, the injected gap is a scar and nothing else is; zero console errors. Shot in .artifacts/p3-heatmap-dev.png',
);
