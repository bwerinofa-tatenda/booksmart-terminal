// BENCH 4, forced-re-derive arm (POC plan step 3.7). Measures the frame D17's
// re-derive produces, which the live arm structurally cannot reach: the trigger
// fires when the newest `base_tick` leaves the 3072 rows of walking room, which
// on NQ at 0.25 is 768 points, so ten minutes of tape will never see it.
// Without this, S4's "no frame over 33 ms" is certified without ever running the
// frame most likely to break it.
//
// Each trial fills the 2,400-column ring with a WALKING base tick, times a
// population of ordinary single-column arrivals against that full ring, then
// feeds one column far out of band and times that. The walk is what makes
// the trial the real worst case: a re-derive re-places every column in the ring
// against the new base, and columns that have drifted out of band cost only a
// clear and an upload, while columns still inside it cost the copy as well.
//
// This REPORTS, it does not gate. A wall-clock threshold that fails on a slower
// host teaches you to reach for a bypass, and the gate list in step 3.8 names
// `headless:heatmap` rather than this. It does exit non-zero on its premises:
// the probe answering, the ring having wrapped, a clean `getError`, and the
// re-derive being visible in the pixels rather than merely assumed.
/* global document, window -- page.evaluate callbacks run in the browser */
import { spawn } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { BASE_TICK, GROUND, frameBytes, toBase64 } from './heatFixture.mjs';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5204);
const base = `http://localhost:${PORT}`;

const VIEWPORT = { width: 2560, height: 1440 };

// Playwright's headless chromium rasterises in SOFTWARE by default, and a
// software full-screen fragment pass over 3.7M pixels costs tens of ms whatever
// the upload did, which buries the thing this bench exists to measure. Measured
// on this host: the default answers `SwiftShader`, and these two flags answer
// `Intel Iris Xe ... D3D11`. The gate next door deliberately does NOT take them:
// it asserts colours, and the software rasteriser is the more deterministic
// reference to assert them against.
const GPU_ARGS = ['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu-rasterization'];

/* -- the run ---------------------------------------------------------------- */

const RING = 2400;

// 21 rather than 20: `at(0.95)` on 20 samples indexes the LAST one, so p95 and
// worst print the same number and a warming driver cannot be told from a real
// tail. At 21 the p95 is the 20th, which is what the column is for (F1 review).
const TRIALS = 21;

/** Ordinary arrivals timed per trial, against an already-full ring. */
const STEADY = 40;

/** Ticks the walk covers over one ring, well inside D17's 3072-row band. */
const WALK = 300;

/** The re-centring now follows the union of the bands the ring holds, and the
 *  base it returns is at most the newest column's own, so any jump past the
 *  3072-row budget trips the trigger whatever the walk left behind. */
const JUMP = 3200;

/** D17's texture height, and so the height of one column's upload strip. */
const TEX_ROWS = 4096;

/** RG16UI is 4 bytes a texel: the book is 2400 by 4096, the metadata 2400 by 1. */
const BOOK_BYTES = 2400 * 4096 * 4;
const META_BYTES = 2400 * 1 * 4;

let slot = 0;
let columnBase = BASE_TICK;

/** One ring's worth of columns whose base tick walks WALK ticks, as price does. */
function refillFrames() {
  const out = [];
  for (let i = 0; i < RING; i += 1) {
    out.push(toBase64(frameBytes(slot, columnBase + Math.floor((i * WALK) / RING))));
    slot += 1;
  }
  columnBase += WALK - 1;
  return out;
}

/** STEADY arrivals at the base the refill ended on, so none of them re-derives. */
function steadyFrames() {
  const out = [];
  for (let i = 0; i < STEADY; i += 1) {
    out.push(toBase64(frameBytes(slot, columnBase)));
    slot += 1;
  }
  return out;
}

/** The one column that leaves the band. */
function jumpFrame() {
  columnBase += JUMP;
  const out = toBase64(frameBytes(slot, columnBase));
  slot += 1;
  return out;
}

/* -- server ----------------------------------------------------------------- */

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

/* -- statistics ------------------------------------------------------------- */

function stats(xs) {
  const s = [...xs].sort((a, b) => a - b);
  const at = (p) => s[Math.min(s.length - 1, Math.floor(p * s.length))];
  return { n: s.length, median: at(0.5), p95: at(0.95), worst: s[s.length - 1] };
}

const ms = (x) => (x === undefined ? 'n/a' : `${x.toFixed(2)} ms`);

/* -- the page-side helpers -------------------------------------------------- */

/** Push frames with no timing, for the refills. */
const FEED = (b64s) => {
  const bufs = b64s.map((s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0)).buffer);
  window.__heatProbe?.feed(bufs);
};

/**
 * The control for the re-derive's cost, and the reason it is a control rather
 * than a second opinion: it tests a falsifiable cause. The engine USED to upload
 * one column per call as a 1-wide by TEX_ROWS-tall strip, the worst shape a
 * driver can be handed, and a re-derive issued 2,400 of them. If the bill is the
 * CALL COUNT then moving the identical bytes in one full-width call is
 * dramatically cheaper; if the bill is the BYTES then both arms cost the same
 * and the diagnosis is refuted.
 *
 * D440 settled it and moved the upload out to `uploadRange.ts`, one call for the
 * whole range, which is the arm the product now runs. The slow arm is kept
 * because it is what the effective rate this run prints is measured against: on
 * its own, one figure in MB/s cannot say whether the shape or the volume is the
 * constraint.
 *
 * Runs on its own scratch texture, so the product's path is measured, not
 * changed, and that scratch keeps the OLD orientation on purpose: reproducing
 * the slow arm is the whole point, so it is not a drift from the product's.
 * Both arms are fenced with a 1x1 readPixels, because texSubImage2D returns
 * before the driver has done the work.
 */
const UPLOAD_CONTROL = ({ cols, rows, reps }) => {
  const gl = document.createElement('canvas').getContext('webgl2');
  if (gl === null) return null;
  const tex = gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D, tex);
  gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RG16UI, cols, rows);

  const fb = gl.createFramebuffer();
  gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
  const drain = new Uint16Array(2);
  const fence = () => gl.readPixels(0, 0, 1, 1, gl.RG_INTEGER, gl.UNSIGNED_SHORT, drain);

  const strip = new Uint16Array(rows * 2);
  const whole = new Uint16Array(cols * rows * 2);
  for (let i = 0; i < whole.length; i += 1) whole[i] = i & 0xffff;

  const perColumn = [];
  const oneCall = [];
  // The two ways of filling the staging buffer a single call needs, because the
  // upload arm alone does not decide the remedy. A full-width call wants ROW
  // major bytes while `mapColumnIntoScratch` writes a column, so batching on
  // today's texture pays a transpose; turning the texture on its side instead
  // makes a column contiguous and the fill a plain append. Nothing here touches
  // the product: it is two loops over two scratch buffers.
  const transposeFill = [];
  const appendFill = [];
  for (let rep = 0; rep < reps; rep += 1) {
    let t0 = performance.now();
    for (let c = 0; c < cols; c += 1) {
      gl.texSubImage2D(gl.TEXTURE_2D, 0, c, 0, 1, rows, gl.RG_INTEGER, gl.UNSIGNED_SHORT, strip);
    }
    fence();
    perColumn.push(performance.now() - t0);

    t0 = performance.now();
    gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, cols, rows, gl.RG_INTEGER, gl.UNSIGNED_SHORT, whole);
    fence();
    oneCall.push(performance.now() - t0);

    t0 = performance.now();
    for (let c = 0; c < cols; c += 1) {
      for (let r = 0; r < rows; r += 1) {
        const d = (r * cols + c) * 2;
        whole[d] = strip[r * 2];
        whole[d + 1] = strip[r * 2 + 1];
      }
    }
    transposeFill.push(performance.now() - t0);

    t0 = performance.now();
    for (let c = 0; c < cols; c += 1) whole.set(strip, c * rows * 2);
    appendFill.push(performance.now() - t0);
  }
  return { perColumn, oneCall, transposeFill, appendFill, error: gl.getError() };
};

/**
 * Time each frame on its own: the arrival, then a forced GPU sync.
 *
 * `sample` draws and reads a row back, and a readback blocks until the queued
 * work has finished, so the second number is what the upload actually cost
 * rather than what it cost to hand to the driver. It is an UPPER bound on a
 * real frame: a real frame never pays that stall in that place.
 */
const FEED_TIMED = (b64s) => {
  const probe = window.__heatProbe;
  const bufs = b64s.map((s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0)).buffer);
  const out = [];
  for (const buf of bufs) {
    const t0 = performance.now();
    probe.feed([buf]);
    const t1 = performance.now();
    const sample = probe.sample(0);
    const t2 = performance.now();
    out.push({ ingest: t1 - t0, sync: t2 - t1, error: sample === null ? -1 : sample.error });
  }
  return out;
};

/* -- run -------------------------------------------------------------------- */

const errors = [];
const failures = [];
function check(name, cond, detail) {
  if (cond) console.log(`  ok  ${name}`);
  else failures.push(detail ? `${name} — ${detail}` : name);
}

const steadyIngest = [];
const steadySync = [];
const steadyRows = [];
const rederive = [];
let control = null;
let syncFloor = 0;
let wrapped = -1;
let midRow = null;
let renderer = 'not read';

let browser;
try {
  await waitForServer(`${base}/`);
  browser = await chromium.launch({ args: GPU_ARGS });
  const page = await browser.newPage({ viewport: VIEWPORT, colorScheme: 'dark' });
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(`[console.error] ${m.text()}`);
  });
  page.on('pageerror', (e) => errors.push(`[pageerror] ${e.message}`));

  await page.goto(`${base}/dev/heatmap?heat=1`, { waitUntil: 'networkidle' });
  await page.waitForFunction(() => window.__heatProbe !== undefined, { timeout: 15_000 });
  await page.waitForSelector('[data-testid="heatmap-dev"] canvas', { timeout: 15_000 });

  // Read before anything is timed, because it decides what the timings mean.
  // Headless chromium falls back to a software rasteriser unless the host lets
  // it reach a GPU, and a full-screen fragment pass over 3.7M pixels costs tens
  // of milliseconds there whatever the upload did.
  renderer = await page.evaluate(() => {
    const gl = document.createElement('canvas').getContext('webgl2');
    if (gl === null) return 'no webgl2';
    const info = gl.getExtension('WEBGL_debug_renderer_info');
    return info === null
      ? String(gl.getParameter(gl.RENDERER))
      : `${gl.getParameter(info.UNMASKED_VENDOR_WEBGL)} / ${gl.getParameter(info.UNMASKED_RENDERER_WEBGL)}`;
  });
  console.log(`  renderer: ${renderer}\n`);

  for (let trial = 0; trial < TRIALS; trial += 1) {
    const fill = refillFrames();
    for (let i = 0; i < fill.length; i += 200) {
      await page.evaluate(FEED, fill.slice(i, i + 200));
    }
    if (trial === 0) {
      await page.waitForTimeout(200); // the readout is written by the page's own frame clock
      wrapped = await page.evaluate(() => {
        const text = document.querySelector('[data-testid="heatmap-dev"]')?.textContent ?? '';
        return Number(/(\d+) columns/.exec(text)?.[1] ?? -1);
      });
      // The cost of the draw and the readback with nothing queued behind them,
      // which is what has to come off the sync column before it says anything
      // about the upload. Twenty samples because one is noise, and the first is
      // discarded as a warm-up.
      syncFloor = await page.evaluate(() => {
        const probe = window.__heatProbe;
        const xs = [];
        for (let i = 0; i < 21; i += 1) {
          const t0 = performance.now();
          probe.sample(0);
          if (i > 0) xs.push(performance.now() - t0);
        }
        xs.sort((a, b) => a - b);
        return xs[Math.floor(xs.length / 2)];
      });
    }

    for (const row of await page.evaluate(FEED_TIMED, steadyFrames())) {
      steadyIngest.push(row.ingest);
      steadySync.push(row.sync);
      steadyRows.push(row);
      if (row.error !== 0) failures.push(`gl.getError() was ${row.error} on a steady arrival`);
    }

    const [jump] = await page.evaluate(FEED_TIMED, [jumpFrame()]);
    rederive.push(jump);
    if (jump.error !== 0) failures.push(`gl.getError() was ${jump.error} on the re-derive`);
    console.log(
      `  trial ${trial + 1}: re-derive ingest ${ms(jump.ingest)}, sync ${ms(jump.sync)}`,
    );

    if (trial === 0) {
      // The premise, and it is decisive rather than circular. Re-derived
      // 2026-08-31 against the union-aware base, which moved every figure the
      // earlier form of this comment carried, starting with the jump: 3,200
      // ticks, not 600. The ring holds bases 20,005 to 20,299 against a
      // texture base of 18,476, and the arriving 23,499 widens the union to
      // 4,518 rows, past the texture, so the rebuild lands at 21,195. Every
      // band already held then drops off the BOTTOM, 896 to 1,190 rows below
      // the texture, and the arriving column's own levels sit at rows 2,752
      // to 2,879. Mid height is row 2,048, and it measures ground for all
      // 2,504 px. What makes that a discriminator rather than a tautology is
      // the arithmetic on the other branch: a one-column upload leaves the
      // other 2,399 at 18,476, where bases 20,005 to 20,076 lay their level
      // strip across row 2,048. That is 576 columns, so the row comes back
      // 76% ground and this check fails.
      midRow = await page.evaluate(() => {
        const probe = window.__heatProbe;
        const first = probe.sample(0);
        return probe.sample(Math.floor(first.height / 2));
      });
    }
  }

  control = await page.evaluate(UPLOAD_CONTROL, { cols: RING, rows: TEX_ROWS, reps: 8 });
} catch (e) {
  failures.push(`[fatal] ${e instanceof Error ? e.message : String(e)}`);
} finally {
  await browser?.close();
  server.kill();
}

/* -- report ----------------------------------------------------------------- */

check('the ring wrapped before the first trial', wrapped === RING, `readout said ${wrapped}`);
check('the probe answered', rederive.length === TRIALS, `${rederive.length} of ${TRIALS} trials`);

if (midRow !== null) {
  const { width, pixels } = midRow;
  const near = (i, rgb) =>
    Math.abs(pixels[i * 4] - rgb[0]) <= 2 &&
    Math.abs(pixels[i * 4 + 1] - rgb[1]) <= 2 &&
    Math.abs(pixels[i * 4 + 2] - rgb[2]) <= 2;
  let ground = 0;
  for (let i = 0; i < width; i += 1) if (near(i, GROUND)) ground += 1;
  check(
    'the re-derive re-placed the whole ring, not one column',
    ground > width * 0.9,
    `${ground} of ${width}px at mid height came back ground`,
  );
}

// The ONLY figure that is answerable for the whole cost, and the reason it is
// not `ingest`: measured on D3D11, two trials in twenty ran ingest at 41.20 and
// 42.70 ms with sync at 39.50 and 34.40 against a typical 14 and 57. The driver
// flushed the same work at a different point, so either column alone moves by
// 27 ms while the sum barely moves. Summing them and taking the no-work floor
// off is what survives that.
const totalOf = (r) => r.ingest + r.sync - syncFloor;

const steady = stats(steadyIngest);
const steadyS = stats(steadySync);
const jumps = stats(rederive.map((r) => r.ingest));
const jumpsS = stats(rederive.map((r) => r.sync));

console.log('\nBENCH 4, forced-re-derive arm');
console.log(`  viewport ${VIEWPORT.width}x${VIEWPORT.height}, ring ${RING}, ${TRIALS} trials`);
console.log(`  ${JUMP}-tick jump against a ${WALK}-tick walk over each ring`);
console.log(`  renderer ${renderer}\n`);
console.log('  population          n   median      p95      worst');
console.log(
  `  steady ingest    ${String(steady.n).padStart(4)}  ${ms(steady.median).padStart(8)}  ` +
    `${ms(steady.p95).padStart(8)}  ${ms(steady.worst).padStart(8)}`,
);
console.log(
  `  steady sync      ${String(steadyS.n).padStart(4)}  ${ms(steadyS.median).padStart(8)}  ` +
    `${ms(steadyS.p95).padStart(8)}  ${ms(steadyS.worst).padStart(8)}`,
);
console.log(
  `  re-derive ingest ${String(jumps.n).padStart(4)}  ${ms(jumps.median).padStart(8)}  ` +
    `${ms(jumps.p95).padStart(8)}  ${ms(jumps.worst).padStart(8)}`,
);
console.log(
  `  re-derive sync   ${String(jumpsS.n).padStart(4)}  ${ms(jumpsS.median).padStart(8)}  ` +
    `${ms(jumpsS.p95).padStart(8)}  ${ms(jumpsS.worst).padStart(8)}`,
);

// The sync column with the floor taken off, which is the only part of it the
// upload is answerable for. Reported as a derivation rather than as a column,
// because it is a subtraction of two medians and not a measured population.
// A steady figure at or below zero is not an error: it says an ordinary
// arrival's upload is lost in the floor's own noise, which is the finding.
console.log(
  `\n  above the readback floor, at the median: steady ` +
    `${ms((steadyS.median ?? 0) - syncFloor)}, re-derive ` +
    `${ms((jumpsS.median ?? 0) - syncFloor)}` +
    ((steadyS.median ?? 0) - syncFloor <= 0 ? ' (steady is inside the floor noise)' : ''),
);
// The warm-up discriminator. If the first re-derive is the worst by a margin
// the rest never approach, the tail is a cold driver rather than the product,
// and S4 is answered off the settled population instead.
const warm = stats(rederive.slice(1).map((r) => r.ingest));
console.log(
  `\n  first re-derive ${ms(rederive[0]?.ingest ?? Number.NaN)} against a ` +
    `${ms(warm.median)} median and ${ms(warm.worst)} worst over the settled ${warm.n}`,
);
console.log(`\n  every re-derive: ${rederive.map((r) => r.ingest.toFixed(2)).join(', ')} ms`);
console.log(`  readback floor with nothing queued: ${ms(syncFloor)}`);
console.log(
  `  texture footprint, computed not measured: book ${(BOOK_BYTES / 1e6).toFixed(1)} MB ` +
    `+ metadata ${(META_BYTES / 1e3).toFixed(1)} kB, re-uploaded whole per re-derive`,
);

// The headline. Main thread PLUS queued GPU work, floor removed, because a
// frame is not finished when `feed` returns: the driver may drain the upload at
// either point and the split moves by tens of ms while the sum does not.
const total = stats(rederive.map(totalOf));
const steadyT = stats(steadyRows.map(totalOf));
console.log(
  `\n  TOTAL cost of one re-derive, main thread plus queued GPU work:` +
    ` ${ms(total.median)} at the median, ${ms(total.p95)} at p95,` +
    ` ${ms(total.worst)} at the worst of ${TRIALS}`,
);
console.log(
  `  The same figure for an ordinary arrival: ${ms(steadyT.median)} median,` +
    ` ${ms(steadyT.worst)} worst of ${steadyT.n}`,
);
// p95 bounds the count of steady spikes at 39, not 1, so their POSITION is what
// separates a harness artifact from a real periodic stall (D442, F1). An index
// that is a multiple of the per-trial count is the untimed refill still draining.
const perTrial = steadyRows.length / TRIALS;
const spikes = steadyRows.map((r, i) => [i, totalOf(r)]).filter(([, t]) => t > 50);
console.log(
  `  ordinary arrivals over 50 ms: ${spikes.length} of ${steadyRows.length}, at indices ` +
    `${spikes.length === 0 ? 'none' : spikes.map(([i]) => i).join(', ')}` +
    ` (${perTrial} samples per trial, so a multiple of ${perTrial} is a trial's first)`,
);
console.log(
  `  Against S4's 33 ms budget the re-derive is ${(total.median ?? Number.NaN) <= 33 ? 'WITHIN' : 'OVER'}` +
    ` at the median and ${(total.worst ?? Number.NaN) <= 33 ? 'WITHIN' : 'OVER'} at the worst.`,
);
// Whether the absolute half of S4 can be read off this run at all. A software
// rasteriser pays tens of ms for the draw whatever the upload did, so on one the
// difference above is the only number worth quoting.
const SOFTWARE = /swiftshader|llvmpipe|software|microsoft basic/i.test(renderer);
if (SOFTWARE) {
  console.log(
    '  SOFTWARE RASTERISER, so the absolute frame time above is NOT the' +
      " product's: the steady sync column is mostly the draw. Only the" +
      ' difference line is meaningful here.',
  );
} else {
  // What the cost is made OF. Since D440 the re-derive is ONE texSubImage2D
  // for the whole ring, so the figure to read is the effective rate rather
  // than a per-call one, and the control below is what it is measured against.
  const bandwidth = BOOK_BYTES / 1e6 / ((total.median ?? Number.NaN) / 1000);
  console.log(
    `  Made of 1 texSubImage2D call since D440: an effective` +
      ` ${bandwidth.toFixed(0)} MB/s against ${(BOOK_BYTES / 1e6).toFixed(1)} MB.`,
  );
}

// The control. Identical bytes, identical texture, one call against RING calls.
if (control !== null) {
  const many = stats(control.perColumn);
  const one = stats(control.oneCall);
  const ratio = (many.median ?? Number.NaN) / (one.median ?? Number.NaN);
  console.log(
    `\n  CONTROL, same ${(BOOK_BYTES / 1e6).toFixed(1)} MB onto a scratch RG16UI texture,` +
      ` ${many.n} reps, getError ${control.error}:`,
  );
  console.log(
    `    ${RING} calls of 1 x ${TEX_ROWS}: ${ms(many.median)} median, ${ms(many.worst)} worst`,
  );
  console.log(
    `    1 call of ${RING} x ${TEX_ROWS}:  ${ms(one.median)} median, ${ms(one.worst)} worst`,
  );
  console.log(
    `    ratio ${ratio.toFixed(1)}x. ${
      ratio >= 3
        ? 'The bill is the CALL COUNT, not the bytes, which is why D440 batched the' +
          ' re-derive into one full-texture upload. The control still runs because it' +
          ' is what says the shipped path is on the right side of the ratio.'
        : 'REFUTED: the bytes cost the same either way, so batching was not the remedy.'
    }`,
  );

  // Which batched layout, which is a different question from whether to batch.
  const tf = stats(control.transposeFill);
  const af = stats(control.appendFill);
  console.log(
    `    staging fill for that one call: transpose ${ms(tf.median)} median` +
      ` ${ms(tf.worst)} worst, append ${ms(af.median)} median ${ms(af.worst)} worst`,
  );
  console.log(
    `    ${
      (tf.median ?? 0) - (af.median ?? 0) > 5
        ? 'The transpose is expensive enough to matter, so batching in place would have' +
          ' handed back most of the ratio. D440 turned the texture on its side instead,' +
          ' which makes a column contiguous and the fill the cheap append measured here.'
        : 'The transpose is cheap, so batching in place would have been enough and the' +
          ' shader need not have moved.'
    }`,
  );
}
console.log(
  '  Reported, not gated. See steps 3.7 and D440 in tasks/heatmap-phase-3-2026-08-27.md',
);

let failed = false;
if (errors.length > 0) {
  failed = true;
  console.error(`\nCONSOLE ERRORS (${errors.length}):`);
  for (const e of errors) console.error(`  ${e}`);
}
if (failures.length > 0) {
  failed = true;
  console.error(`\nFAILED PREMISES (${failures.length}):`);
  for (const f of failures) console.error(`  ${f}`);
}
if (failed) process.exit(1);
