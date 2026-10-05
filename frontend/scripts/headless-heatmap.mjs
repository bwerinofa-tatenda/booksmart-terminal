// Heatmap gate (POC plan step 3.6). Boots the DEV `/dev/heatmap` route, feeds a
// synthetic BKH2 stream of 2,410 grid slots with a 5-slot gap injected at slot
// 1,200 and a 120-slot run of UNCONFIRMED columns at slot 1,700, and reads one row
// of the drawing buffer back off the GPU:
//   - the ring has wrapped (2,400 columns drawable out of 2,410 delivered)
//   - gl.getError() is zero on both reads
//   - the row is a book and not a blank canvas
//   - every pixel that maps onto the injected gap is the scar colour
//   - no pixel outside the gap is
//   - the distrusted run draws its book DIMMED rather than scarring, measured
//     as its distance from GROUND against an equally wide clean run
//   - ZERO console errors / pageerrors
// Then a second phase for step 1.1, with a window twice the ring's held span:
//   - the half of the pane the window puts before the data is unseeded
//   - the other half still draws the book, which is the control
//   - the scar moved with the window and sits in that half
// A third runs the window PAST the newest column, which is the shader's other
// bound. Straight after it, one phase reads the same window with a hold (D629),
// through `sampleRegions` as the chart does:
//   - a hold the newest column reaches repeats it over every pixel of the gap
//   - the book before the gap still draws, which is the control
//   - a hold it does not reach leaves the gap unseeded, as the third found it
// A fourth is step 1.2's price window, sampling a ladder of rows:
//   - the rows the pane puts on the book draw it and the rest do not
//   - the canvas middle drew the book before the window and stops after it
//   - a pane off either end of the texture is unseeded, not a fetched texel
// A fifth is step 1.5.2's bar runs, two regions with a window each:
//   - each region draws its own window, in its own slice of the canvas
//   - the canvas between them is left at the clear, alpha and all
//   - the second region's unseeded half sits where ITS window puts it, which
//     is what a missing origin uniform gets wrong
// A sixth builds and disposes 32 engines, twice what a renderer holds:
//   - the same row draws the same pixel count afterwards, so no context was
//     held back long enough for this page's own to be evicted for it
// A seventh clears the engine and reads the same row again, which is the fetch
// loop's own first move on every reply:
//   - the row carried a book going in
//   - not one pixel carries an alpha coming out
// An eighth feeds a book of ONE hot level and reads the rows either side of it,
// which is the only assertion here on the shader's binning loop:
//   - at a bin of two the PARTNER row draws the book, because the bin is a MAX
//   - which of the two neighbours is the partner follows `binPhase`, so the
//     same book on an odd texture base lights the other one
//   - at a bin of one neither neighbour draws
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

import {
  BAND_FIRST_ROW,
  BAND_LAST_ROW,
  BASE_TICK,
  FLAG_UNCONFIRMED,
  GROUND,
  SCAR,
  UNCONFIRMED_MIX,
  UNSEEDED,
  VIEWPORT_BASE_OFFSET,
  VIEWPORT_BASE_TICK,
  frameBytes,
  frameBytesFor,
  toBase64,
} from './heatFixture.mjs';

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

// A run of distrusted columns, wide enough that a row samples many pixels of it
// and far enough from the gap that no pixel is near both. Before fix 1 these
// rendered as an opaque full-height scar, which is the "red vertical lines" the
// live look failed on; they now have to draw their book, dimmed.
const DIV_FIRST = 1700;
const DIV_LEN = 120;

// The base tick is left at its default here, so no column ever leaves the band
// and D17 never re-derives. Forcing that is the bench's job, not the gate's.
const frames = [];
for (let slot = 0; slot < SLOTS; slot += 1) {
  if (slot >= GAP_FIRST && slot < GAP_FIRST + GAP_LEN) continue; // the injected gap
  const distrusted = slot >= DIV_FIRST && slot < DIV_FIRST + DIV_LEN;
  frames.push(toBase64(frameBytes(slot, undefined, distrusted ? FLAG_UNCONFIRMED : 0)));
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

    // The shader's own column mapping, mirrored: `w = int(gl_FragCoord.x /
    // uResolution.x * uWindowColumns)`, with no window set, so `uFirstOffset` is
    // zero and the oldest drawable column sits at x=0. Deriving it rather than
    // assuming a pixels-per-column ratio, since the shell chrome decides width.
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

    // Fix 1. The checks above already say a distrusted column is neither scar
    // nor ground, and the flagged run is what gives them teeth: until it existed
    // the gate had none to look at. Neither can say the book is DIMMED, because
    // a dimmed column and a full one both pass "not scar, not ground". The dim
    // is a ratio, so read it as one: the shader mixes 45% of the way up from
    // GROUND, and the fixture varies size by column, so distances from GROUND
    // compare where colours cannot. The band absorbs the two runs sweeping
    // different sizes, measured at 0.966 with the dim mutated out, which is why
    // a correct shader reads 0.435 rather than 0.45.
    const divFrom = DIV_FIRST - oldest;
    const divTo = divFrom + DIV_LEN - 1;
    const dist = (i) =>
      Math.hypot(
        pixels[i * 4] - GROUND[0],
        pixels[i * 4 + 1] - GROUND[1],
        pixels[i * 4 + 2] - GROUND[2],
      );
    const inDiv = [];
    const control = [];
    for (let i = 0; i < width; i += 1) {
      const col = colAt(i);
      if (col >= divFrom && col <= divTo) inDiv.push(i);
      // An equally wide clean run just past it. Same width and adjacent, so the
      // two sweep the same size distribution and their means are comparable.
      else if (col > divTo + 5 && col <= divTo + 5 + DIV_LEN) control.push(i);
    }
    const meanDist = (xs) => xs.reduce((a, i) => a + dist(i), 0) / Math.max(1, xs.length);
    const dimmed = meanDist(inDiv);
    const full = meanDist(control);
    const ratio = dimmed / Math.max(1e-9, full);

    // Premise, the same one the gap check makes: a run that maps onto no pixel
    // would satisfy the ratio vacuously.
    check(
      'the distrusted run and its clean control both map onto pixels',
      inDiv.length > 0 && control.length > 0,
      `${inDiv.length}px distrusted, ${control.length}px clean`,
    );
    check(
      `a distrusted column draws a dimmed book, not a full one (${ratio.toFixed(3)})`,
      inDiv.length > 0 && control.length > 0 && Math.abs(ratio - UNCONFIRMED_MIX) < 0.12,
      `mean distance from ground ${dimmed.toFixed(1)} distrusted against ${full.toFixed(1)} clean,`
        + ` ratio ${ratio.toFixed(3)} against the shader's ${UNCONFIRMED_MIX}`,
    );
  }

  /* -- phase 2: the window (step 1.1) -------------------------------------- */

  // Everything above runs with no window set, which is the mapping the engine
  // had before step 1.1 and is the only case the unit suite could ever reach a
  // pixel for. The mount's real case is a chart showing far more time than the
  // ring holds, and the property that decides whether the mount is worth having
  // is that those columns sit where the window puts them instead of being
  // stretched over the pane. jsdom has no WebGL2, so this is the one instrument
  // that can see it.
  const windowed = await page.evaluate(() => {
    const probe = window.__heatProbe;
    if (probe === undefined) return null;
    const held = probe.view();
    // Twice the held span, with the held columns in the RIGHT half: the window
    // opens one full span before the oldest column and closes just past the
    // newest. Derived from the engine rather than from the fixture, so the
    // arithmetic under test is not restated here in a second place.
    const PERIOD = 50;
    const fromMs = (held.firstAbsIdx - held.count) * PERIOD;
    const toMs = (held.firstAbsIdx + held.count) * PERIOD;
    probe.setWindow({ fromMs, toMs });
    return { held, view: probe.view() };
  });
  check('the probe reported a windowed view', windowed !== null);

  if (windowed !== null) {
    const { held, view } = windowed;
    check(
      'the window doubles the columns and offsets the held ones by a full span',
      view.windowColumns === held.count * 2 &&
        view.firstOffset === held.count &&
        view.count === held.count,
      `windowColumns ${view.windowColumns}, firstOffset ${view.firstOffset}, count ${view.count}, held ${held.count}`,
    );

    await page.waitForTimeout(300); // the page's own frame clock redraws it
    const mid = await page.evaluate(() => {
      const probe = window.__heatProbe;
      const bottom = probe?.sample(0);
      return bottom == null ? null : (probe?.sample(Math.floor(bottom.height / 2)) ?? null);
    });
    check('the windowed sample came back', mid !== null);

    if (mid !== null) {
      const { width, pixels, error } = mid;
      const near2 = (i, rgb) =>
        Math.abs(pixels[i * 4] - rgb[0]) <= TOL &&
        Math.abs(pixels[i * 4 + 1] - rgb[1]) <= TOL &&
        Math.abs(pixels[i * 4 + 2] - rgb[2]) <= TOL;
      check('gl.getError() is zero on the windowed read', error === 0, `${error}`);

      // The boundary is at half the width. Staying two pixels clear of it on
      // both sides, because a column straddling the middle pixel is a rounding
      // question and not the property under test.
      const half = Math.floor(width / 2);
      const leftPx = [];
      const rightPx = [];
      for (let i = 0; i < width; i += 1) {
        if (i < half - 2) leftPx.push(i);
        else if (i > half + 2) rightPx.push(i);
      }
      const litLeft = leftPx.filter((i) => !near2(i, UNSEEDED));
      check(
        `the left half is unseeded, not stretched book (${leftPx.length}px)`,
        leftPx.length > 0 && litLeft.length === 0,
        litLeft
          .slice(0, 8)
          .map((i) => `${i}:${pixels[i * 4]},${pixels[i * 4 + 1]},${pixels[i * 4 + 2]}`)
          .join(' '),
      );

      // The control, and the half that makes the assertion above mean anything:
      // a shader drawing UNSEEDED everywhere would satisfy it perfectly.
      const colours = new Set();
      for (const i of rightPx) {
        colours.add(`${pixels[i * 4]},${pixels[i * 4 + 1]},${pixels[i * 4 + 2]}`);
      }
      check(
        'the right half still draws the book',
        colours.size >= 8,
        `${colours.size} distinct colours across ${rightPx.length}px`,
      );

      // And the scar, which pins WHERE in the right half rather than merely
      // that something is drawn there. Under the window the held columns start
      // at `firstOffset`, so the gap's pixel run moves with it.
      const oldest = SLOTS - 1 - (view.count - 1);
      const colAt2 = (i) => Math.floor(((i + 0.5) / width) * view.windowColumns) - view.firstOffset;
      const scarCols = [GAP_FIRST - oldest, GAP_FIRST - oldest + GAP_LEN - 1];
      const inGap2 = [];
      for (let i = 0; i < width; i += 1) {
        const col = colAt2(i);
        if (col >= scarCols[0] && col <= scarCols[1]) inGap2.push(i);
      }
      check('the windowed gap maps onto at least one pixel', inGap2.length > 0);
      check(
        `the gap moved with the window and is still a scar (${inGap2.length}px)`,
        inGap2.length > 0 && inGap2.every((i) => near2(i, SCAR)),
        inGap2
          .slice(0, 8)
          .map((i) => `${i}:${pixels[i * 4]},${pixels[i * 4 + 1]},${pixels[i * 4 + 2]}`)
          .join(' '),
      );
      check(
        'the scar sits in the right half, where the window puts it',
        inGap2.length > 0 && inGap2.every((i) => i > half),
        `first ${inGap2[0]}, half ${half}`,
      );
      await page.screenshot({ path: path.join(outDir, 'p3-heatmap-windowed.png') });
    }

    /* -- phase 3: the window running PAST the newest column ---------------- */

    // Phase 2 puts the empty space before the data, which pins the shader's
    // left bound and leaves the right one unreached: its window ends exactly at
    // the newest column, so `k` never reaches `uCount`. The mount hits the other
    // side constantly, because a chart's right edge is wherever the user left it
    // and the newest column is always a moment behind live. Unbounded there, the
    // shader reads slots past the newest, which in a wrapped ring are the OLDEST
    // ones: two-minute-old book painted into the future gutter as if it were now.
    const ahead = await page.evaluate((count) => {
      const probe = window.__heatProbe;
      if (probe === undefined) return null;
      const held = probe.view();
      const PERIOD = 50;
      probe.setWindow({
        fromMs: held.firstAbsIdx * PERIOD,
        toMs: (held.firstAbsIdx + count * 2) * PERIOD,
      });
      return probe.view();
    }, windowed.held.count);
    check(
      'the window opens on the data and runs a full span past it',
      ahead !== null && ahead.firstOffset === 0 && ahead.windowColumns === held.count * 2,
      ahead === null ? 'no view' : `firstOffset ${ahead.firstOffset}, windowColumns ${ahead.windowColumns}`,
    );

    await page.waitForTimeout(300);
    const tail = await page.evaluate(() => {
      const probe = window.__heatProbe;
      const bottom = probe?.sample(0);
      return bottom == null ? null : (probe?.sample(Math.floor(bottom.height / 2)) ?? null);
    });
    check('the past-the-end sample came back', tail !== null);

    if (tail !== null) {
      const { width, pixels } = tail;
      const nearTail = (i, rgb) =>
        Math.abs(pixels[i * 4] - rgb[0]) <= TOL &&
        Math.abs(pixels[i * 4 + 1] - rgb[1]) <= TOL &&
        Math.abs(pixels[i * 4 + 2] - rgb[2]) <= TOL;
      const half = Math.floor(width / 2);
      const future = [];
      const past = [];
      for (let i = 0; i < width; i += 1) {
        if (i > half + 2) future.push(i);
        else if (i < half - 2) past.push(i);
      }
      const lit = future.filter((i) => !nearTail(i, UNSEEDED));
      check(
        `nothing is drawn past the newest column (${future.length}px)`,
        future.length > 0 && lit.length === 0,
        lit
          .slice(0, 8)
          .map((i) => `${i}:${pixels[i * 4]},${pixels[i * 4 + 1]},${pixels[i * 4 + 2]}`)
          .join(' '),
      );
      // The control again: the data has to still be there, on the other side.
      const colours = new Set();
      for (const i of past) {
        colours.add(`${pixels[i * 4]},${pixels[i * 4 + 1]},${pixels[i * 4 + 2]}`);
      }
      check(
        'the held columns still draw, in the half the window gave them',
        colours.size >= 8,
        `${colours.size} distinct colours across ${past.length}px`,
      );
    }

    /* -- phase 3b: the held column runs to the plot's right edge (D629) ----- */

    // Phase 3 draws no hold, so it is right that nothing is past the newest column.
    // The chart's last run carries `holdFromMs` and the shader repeats the newest
    // column over the gap while that column is still live. This goes through
    // `sampleRegions`, the path the chart takes: `draw(regions)` builds each window
    // from the region, and a whole-canvas `setWindow` would not exercise that.
    if (ahead !== null) {
      const PERIOD = 50;
      const winFrom = ahead.firstAbsIdx * PERIOD;
      const winTo = (ahead.firstAbsIdx + ahead.windowColumns) * PERIOD;
      const newestAbs = ahead.firstAbsIdx + ahead.firstOffset + ahead.count - 1;

      // One region over the whole canvas width. `holdFromMs` is undefined for the
      // reference, which is the newest column alone across the pane: the colour the
      // hold has to repeat, read where no mapping from pixel to column can skip it.
      const holdRead = (win, holdFromMs) =>
        page.evaluate(
          ({ win: w, holdFromMs: hold }) => {
            const probe = window.__heatProbe;
            const canvas = document.querySelector('[data-testid="heatmap-dev"] canvas');
            if (probe === undefined || canvas === null) return null;
            const regions = [{ x0: 0, x1: canvas.clientWidth, fromMs: w.fromMs, toMs: w.toMs, holdFromMs: hold }];
            const bottom = probe.sample(0);
            if (bottom === null) return null;
            const before = probe.view();
            const sample = probe.sampleRegions(Math.floor(bottom.height / 2), regions);
            return { sample, before, after: probe.view() };
          },
          { win, holdFromMs },
        );
      const reference = await holdRead(
        { fromMs: newestAbs * PERIOD, toMs: (newestAbs + 1) * PERIOD },
        undefined,
      );
      const held1 = await holdRead({ fromMs: winFrom, toMs: winTo }, winFrom);
      const unreached = await holdRead({ fromMs: winFrom, toMs: winTo }, winTo);
      check(
        'the held-column samples came back',
        reference?.sample != null && held1?.sample != null && unreached?.sample != null,
      );

      if (reference?.sample && held1?.sample && unreached?.sample) {
        const px = (s, i) => [s.pixels[i * 4], s.pixels[i * 4 + 1], s.pixels[i * 4 + 2]];
        const same = (a, b) => a.every((v, j) => Math.abs(v - b[j]) <= TOL);
        const { width } = held1.sample;
        const half = Math.floor(width / 2);
        const futureH = [];
        const pastH = [];
        for (let i = 0; i < width; i += 1) {
          if (i > half + 2) futureH.push(i);
          else if (i < half - 2) pastH.push(i);
        }
        const newestColour = px(reference.sample, 0);
        check('gl.getError() is zero on the held reads', held1.sample.error === 0 && unreached.sample.error === 0);

        // Arm 1: every pixel past the newest column carries the newest column.
        const unlike = futureH.filter(
          (i) => same(px(held1.sample, i), UNSEEDED) || !same(px(held1.sample, i), newestColour),
        );
        check(
          `a held window repeats the newest column over the gap (${futureH.length}px)`,
          futureH.length > 0 && unlike.length === 0,
          unlike
            .slice(0, 8)
            .map((i) => `${i}:${px(held1.sample, i)}`)
            .join(' '),
        );

        // Arm 2: the hold adds to the drawn columns and does not replace them.
        const seen = new Set(pastH.map((i) => px(held1.sample, i).join(',')));
        check(
          'the held window still draws the book before the gap',
          seen.size >= 8,
          `${seen.size} distinct colours across ${pastH.length}px`,
        );

        // Arm 3, the control: a hold from the window's end is not reached by the
        // newest column, so the gap is unseeded again, as phase 3 found it.
        const lit = futureH.filter((i) => !same(px(unreached.sample, i), UNSEEDED));
        check(
          `a hold the newest column does not reach leaves the gap unseeded (${futureH.length}px)`,
          futureH.length > 0 && lit.length === 0,
          lit
            .slice(0, 8)
            .map((i) => `${i}:${px(unreached.sample, i)}`)
            .join(' '),
        );

        // `sampleRegions` sets a window per region and puts the held one back, so
        // the phases below read the state they read before this one existed.
        check(
          'the held draws leave the held window alone',
          JSON.stringify(held1.after) === JSON.stringify(held1.before) &&
            JSON.stringify(unreached.after) === JSON.stringify(unreached.before),
          `${JSON.stringify(held1.before)} -> ${JSON.stringify(held1.after)}`,
        );
      }
    }
  }

  /* -- phase 4: the price window (step 1.2) -------------------------------- */

  // Everything above is x. This is y, and it is the half that decides whether
  // the mount is worth having: the chart fits y over its own low and high, so a
  // heatmap spreading all 4,096 texture rows over the pane draws the right book
  // at the wrong price. One row of the drawing buffer cannot see that, so this
  // phase samples a LADDER of rows and asks which of them carry the book.
  const TICK = 0.5;
  // Keeps LO_PRICE at BASE_TICK * TICK, so every colour assertion below is
  // written against the fixture's own mid whatever the texture height is.
  const ROW_AT_BOTTOM = 1536;
  const ROW_SPAN = 640;
  const LO_PRICE = (VIEWPORT_BASE_TICK + ROW_AT_BOTTOM) * TICK;
  const HI_PRICE = LO_PRICE + ROW_SPAN * TICK;
  const FRACS = [0.05, 0.15, 0.25, 0.35, 0.45, 0.5, 0.55, 0.65, 0.72, 0.75, 0.8, 0.85, 0.88, 0.95];

  /** Distinct colours, ground and unseeded counts for each of `fracs` up the pane. */
  const profileAt = (fracs) =>
    page.evaluate(
      ({ at, ground, unseeded, tol }) => {
        const probe = window.__heatProbe;
        const bottom = probe?.sample(0);
        if (bottom == null) return null;
        const height = bottom.height;
        const near = (px, i, rgb) =>
          Math.abs(px[i * 4] - rgb[0]) <= tol &&
          Math.abs(px[i * 4 + 1] - rgb[1]) <= tol &&
          Math.abs(px[i * 4 + 2] - rgb[2]) <= tol;
        const rows = at.map((f) => {
          const y = Math.min(height - 1, Math.floor(f * height));
          const s = probe?.sample(y) ?? null;
          if (s === null) return { f, y, width: 0, distinct: -1, ground: -1, unseeded: -1 };
          const seen = new Set();
          let g = 0;
          let u = 0;
          for (let i = 0; i < s.width; i += 1) {
            seen.add(`${s.pixels[i * 4]},${s.pixels[i * 4 + 1]},${s.pixels[i * 4 + 2]}`);
            if (near(s.pixels, i, ground)) g += 1;
            if (near(s.pixels, i, unseeded)) u += 1;
          }
          return { f, y, width: s.width, distinct: seen.size, ground: g, unseeded: u };
        });
        return { height, rows };
      },
      { at: fracs, ground: GROUND, unseeded: UNSEEDED, tol: TOL },
    );

  await page.evaluate(() => {
    window.__heatProbe?.setWindow(null);
    window.__heatProbe?.setPriceWindow(null);
  });
  const before = await profileAt(FRACS);
  check('the default price profile came back', before !== null);

  await page.evaluate((w) => window.__heatProbe?.setPriceWindow(w), {
    loPrice: LO_PRICE,
    hiPrice: HI_PRICE,
    tickSize: TICK,
  });
  const after = await profileAt(FRACS);
  check('the windowed price profile came back', after !== null);

  if (before !== null && after !== null) {
    // The shader's own row mapping, mirrored the way `colAt2` mirrors x, and
    // with clearance either side of the band so no assertion turns on a single
    // boundary pixel the GPU is entitled to round the other way.
    const rowAt = (y, h) => Math.floor(ROW_AT_BOTTOM + ((y + 0.5) / h) * ROW_SPAN);
    const isBook = (r) => r.distinct >= 8;
    const CLEAR = 8;
    const inBand = after.rows.filter((r) => {
      const row = rowAt(r.y, after.height);
      return row >= BAND_FIRST_ROW + CLEAR && row <= BAND_LAST_ROW - CLEAR;
    });
    const outBand = after.rows.filter((r) => {
      const row = rowAt(r.y, after.height);
      return row < BAND_FIRST_ROW - CLEAR || row > BAND_LAST_ROW + CLEAR;
    });

    // Premise. A ladder that missed the band would satisfy the two assertions
    // below vacuously, which is the whole phase passing on nothing.
    check(
      'the ladder straddles the band the window puts the book on',
      inBand.length >= 2 && outBand.length >= 4,
      `${inBand.length} inside, ${outBand.length} outside, of ${after.rows.length} sampled`,
    );
    check(
      `every row the price window puts on the book draws it (${inBand.length})`,
      inBand.length > 0 && inBand.every(isBook),
      inBand.map((r) => `y${r.y}:${r.distinct}`).join(' '),
    );
    check(
      `no row the window puts off the book draws it (${outBand.length})`,
      outBand.every((r) => !isBook(r)),
      outBand
        .filter(isBook)
        .map((r) => `y${r.y}:${r.distinct}`)
        .join(' '),
    );

    // And the pair that pins the mapping MOVED rather than merely agreeing with
    // itself. The fixture's levels sit around texture row 2048, which is the
    // middle of the pane by default and is where every phase above sampled.
    const midBefore = before.rows.find((r) => r.f === 0.5);
    const midAfter = after.rows.find((r) => r.f === 0.5);
    check(
      'the canvas middle drew the book before any price window',
      midBefore !== undefined && isBook(midBefore),
      `${midBefore?.distinct} distinct`,
    );
    check(
      'the same y stops drawing it once the pane sets the rows',
      midAfter !== undefined && !isBook(midAfter),
      `${midAfter?.distinct} distinct`,
    );
  }

  // Both texture bounds, which nothing above reaches. A chart can sit entirely
  // off the book in either direction, and there the shader has to answer
  // unseeded rather than fetch a texel it has no row for.
  for (const [name, rowBottom] of [
    ['above', 5000],
    ['below', -3000],
  ]) {
    await page.evaluate((w) => window.__heatProbe?.setPriceWindow(w), {
      loPrice: (VIEWPORT_BASE_TICK + rowBottom) * TICK,
      hiPrice: (VIEWPORT_BASE_TICK + rowBottom + 100) * TICK,
      tickSize: TICK,
    });
    const off = await profileAt([0.25, 0.5, 0.75]);
    check(
      `a pane ${name} the texture draws unseeded, not a texel`,
      off !== null && off.rows.every((r) => r.width > 0 && r.unseeded === r.width),
      off === null
        ? 'no profile'
        : off.rows.map((r) => `y${r.y}:${r.unseeded}/${r.width}`).join(' '),
    );
  }
  await page.screenshot({ path: path.join(outDir, 'p3-heatmap-priced.png') });

  /* -- phase 5: one window per region (step 1.5.2) -------------------------- */

  // The mount draws the plot in RUNS of time-contiguous bars, one linear window
  // each, because the chart's x axis is bar-index based and a closed session
  // occupies no width. Restricting the viewport is not enough on its own:
  // `gl_FragCoord` is framebuffer-relative, so without an origin uniform every
  // run samples as if it started at x = 0. jsdom has no WebGL2, so this phase is
  // the only instrument that sees either half.
  await page.evaluate(() => {
    window.__heatProbe?.setPriceWindow(null);
    window.__heatProbe?.setWindow(null);
  });

  const twoRegion = await page.evaluate(() => {
    const probe = window.__heatProbe;
    const canvas = document.querySelector('[data-testid="heatmap-dev"] canvas');
    if (probe === undefined || canvas === null) return null;
    const held = probe.view();
    const cssW = canvas.clientWidth;
    const PERIOD = 50;
    // A takes everything the ring holds, so its quarter is a full book. B takes
    // phase 2's window, twice the held span with the data in the right half, so
    // the unseeded-to-book boundary falls at B's OWN midpoint: that is what
    // makes the assertions positional rather than merely "something is drawn".
    const regions = [
      {
        x0: 0,
        x1: cssW / 4,
        fromMs: held.firstAbsIdx * PERIOD,
        toMs: (held.firstAbsIdx + held.count) * PERIOD,
      },
      {
        x0: (cssW * 3) / 4,
        x1: cssW,
        fromMs: (held.firstAbsIdx - held.count) * PERIOD,
        toMs: (held.firstAbsIdx + held.count) * PERIOD,
      },
    ];
    const before = probe.view();
    const bottom = probe.sampleRegions(0, regions);
    if (bottom === null) return null;
    const dpr = window.devicePixelRatio || 1;
    const mid = Math.floor(bottom.height / 2);
    // Paint the gap first, in this same call so no composite intervenes. The
    // context has no `preserveDrawingBuffer`, so one draw per composite leaves
    // the gap transparent whether `draw` clears or not.
    probe.sampleRegions(mid, [
      { x0: 0, x1: cssW, fromMs: regions[0].fromMs, toMs: regions[0].toMs },
    ]);
    const sample = probe.sampleRegions(mid, regions);
    return { dpr, regions, sample, before, after: probe.view() };
  });
  check('the two-region sample came back', twoRegion !== null && twoRegion.sample !== null);

  if (twoRegion?.sample) {
    const { dpr, regions } = twoRegion;
    const { width, pixels, error } = twoRegion.sample;
    const nearR = (i, rgb) =>
      Math.abs(pixels[i * 4] - rgb[0]) <= TOL &&
      Math.abs(pixels[i * 4 + 1] - rgb[1]) <= TOL &&
      Math.abs(pixels[i * 4 + 2] - rgb[2]) <= TOL;
    const distinct = (run) => {
      const seen = new Set();
      for (const i of run) seen.add(`${pixels[i * 4]},${pixels[i * 4 + 1]},${pixels[i * 4 + 2]}`);
      return seen.size;
    };
    check('gl.getError() is zero on the two-region read', error === 0, `${error}`);

    // Device pixels, the way the engine rounds them, with two pixels of
    // clearance at every boundary: a column straddling one is a rounding
    // question and not the property under test.
    const aEnd = Math.round(regions[0].x1 * dpr);
    const bStart = Math.round(regions[1].x0 * dpr);
    const bEnd = Math.min(width, Math.round(regions[1].x1 * dpr));
    const bMid = bStart + Math.floor((bEnd - bStart) / 2);
    const run = (from, to) => {
      const out = [];
      for (let i = Math.max(0, from); i < Math.min(width, to); i += 1) out.push(i);
      return out;
    };
    const inA = run(2, aEnd - 2);
    const between = run(aEnd + 2, bStart - 2);
    const bLeft = run(bStart + 2, bMid - 2);
    const bRight = run(bMid + 2, bEnd - 2);

    // Premise. Empty runs would satisfy `every` vacuously, which is the whole
    // phase passing on a canvas nobody looked at.
    check(
      'both regions and the gap between them map onto pixels',
      inA.length > 0 && between.length > 0 && bLeft.length > 0 && bRight.length > 0,
      `A ${inA.length}, gap ${between.length}, B ${bLeft.length}+${bRight.length}, width ${width}`,
    );

    check(
      `the first region draws its book (${inA.length}px)`,
      inA.length > 0 && distinct(inA) >= 8,
      `${distinct(inA)} distinct colours`,
    );
    check(
      `nothing is drawn between the regions (${between.length}px)`,
      between.length > 0 && between.every((i) => pixels[i * 4 + 3] === 0),
      `${between.filter((i) => pixels[i * 4 + 3] !== 0).length}px carry an alpha`,
    );
    // The second region's window opens a full span before the data, so its own
    // left half has nothing to draw. Under a missing origin uniform, or a
    // resolution left at the canvas width, the whole region reads as this half.
    check(
      `the second region is unseeded where its window has no data (${bLeft.length}px)`,
      bLeft.length > 0 && bLeft.every((i) => nearR(i, UNSEEDED)),
      bLeft
        .filter((i) => !nearR(i, UNSEEDED))
        .slice(0, 8)
        .map((i) => `${i}:${pixels[i * 4]},${pixels[i * 4 + 1]},${pixels[i * 4 + 2]}`)
        .join(' '),
    );
    check(
      `the second region draws its book in its own right half (${bRight.length}px)`,
      bRight.length > 0 && distinct(bRight) >= 8,
      `${distinct(bRight)} distinct colours`,
    );
    // A region sets the window it draws on, so a draw that did not put it back
    // would leave the engine holding the LAST run's window, and the next
    // whole-canvas draw would render that across the pane.
    check(
      'the per-region draw leaves the held window alone',
      JSON.stringify(twoRegion.after) === JSON.stringify(twoRegion.before),
      `${JSON.stringify(twoRegion.before)} -> ${JSON.stringify(twoRegion.after)}`,
    );
    await page.screenshot({ path: path.join(outDir, 'p3-heatmap-regions.png') });
  }

  /* -- phase 6: dispose gives the context back (set E item E3) -------------- */

  // Before the clear below, because this phase asks whether the pane still
  // DRAWS and an emptied ring draws nothing either way. A browser caps how many
  // WebGL contexts live at once and evicts the oldest, so an engine whose
  // dispose only deletes its objects holds its context until the GC runs: the
  // jsdom arm can watch `dispose` get called and never see that.
  const churned = await page.evaluate(() => {
    const probe = window.__heatProbe;
    if (probe === undefined) return null;
    const first = probe.sample(0);
    if (first === null) return null;
    const row = Math.floor(first.height / 2);
    const before = probe.sample(row);
    // Twice Chrome's per-renderer allowance, so a context held back is a
    // context this page's own engine is evicted for.
    probe.churn(32);
    return { before, after: probe.sample(row) };
  });
  check(
    'the churn phase read the row twice',
    churned !== null && churned.before !== null && churned.after !== null,
  );

  if (churned?.before && churned?.after) {
    const painted = ({ width, pixels }) => {
      let n = 0;
      for (let i = 0; i < width; i += 1) if (pixels[i * 4 + 3] !== 0) n += 1;
      return n;
    };
    // Premise: the row drew before the churn, so an empty row afterwards is the
    // eviction and not a pane that was already blank.
    check(
      'the row drew before the churn',
      painted(churned.before) > 0,
      `${painted(churned.before)}px`,
    );
    check(
      'gl.getError() is zero after 32 mount cycles',
      churned.after.error === 0,
      `${churned.after.error}`,
    );
    check(
      'the pane still draws after 32 mount cycles',
      painted(churned.after) === painted(churned.before),
      `${painted(churned.before)}px -> ${painted(churned.after)}px`,
    );
  }

  /* -- phase 7: a cleared engine clears the canvas (set D item D3) ---------- */

  // LAST, because `clear()` empties the ring for good. `draw` returned at a
  // guard that included "nothing ingested", so a clear left the previous frame
  // on screen; the fetch loop clears before every reply, which is exactly when
  // the pane must not still be showing the window it is replacing.
  await page.evaluate(() => {
    window.__heatProbe?.setPriceWindow(null);
    window.__heatProbe?.setWindow(null);
  });

  // One `evaluate` for the draw, the clear and both reads: the context has no
  // `preserveDrawingBuffer`, so a composite between them empties the buffer and
  // the arm would pass on a canvas nobody drew.
  const cleared = await page.evaluate(() => {
    const probe = window.__heatProbe;
    if (probe === undefined) return null;
    const first = probe.sample(0);
    if (first === null) return null;
    const before = probe.sample(Math.floor(first.height / 2));
    probe.clear();
    const after = probe.sample(Math.floor(first.height / 2));
    return { before, after };
  });
  check(
    'the clear phase read the row twice',
    cleared !== null && cleared.before !== null && cleared.after !== null,
  );

  if (cleared?.before && cleared?.after) {
    const distinctRow = ({ width, pixels }) => {
      const seen = new Set();
      for (let i = 0; i < width; i += 1) {
        seen.add(`${pixels[i * 4]},${pixels[i * 4 + 1]},${pixels[i * 4 + 2]},${pixels[i * 4 + 3]}`);
      }
      return seen.size;
    };
    // Premise: the row carried a book going in, so an empty row afterwards is
    // the clear and not a canvas that was blank all along.
    check(
      'the row held a book before the clear',
      distinctRow(cleared.before) >= 8,
      `${distinctRow(cleared.before)} distinct colours`,
    );
    check('gl.getError() is zero on the cleared read', cleared.after.error === 0, `${cleared.after.error}`);
    const painted = [];
    for (let i = 0; i < cleared.after.width; i += 1) {
      if (cleared.after.pixels[i * 4 + 3] !== 0) painted.push(i);
    }
    check(
      `a cleared engine leaves no pixel drawn (${cleared.after.width}px)`,
      cleared.after.width > 0 && painted.length === 0,
      `${painted.length}px still carry an alpha`,
    );
    await page.screenshot({ path: path.join(outDir, 'p3-heatmap-cleared.png') });
  }

  /* -- phase 8: the shader's bin is a MAX over binRows rows (finding 10) ---- */

  // The GLSL loop the whole zoom-bin package turns on, and until this phase
  // nothing asserted on it: jsdom has no WebGL2 so no unit test executes a line
  // of it, `engineBins.test.ts` stops at the uniform VALUES, and forcing
  // `uBinRows` to 1 on the GPU left all 48 assertions above green. That mutant
  // and its control are `docs/heatmap-zoom-bins-phase-review.md`, finding 10.
  //
  // Every phase above feeds a 128-row band, where a bin spreading a level onto
  // its partner row is invisible because the partner carries a level of its
  // own. This one feeds ONE hot level per column and reads the rows either side
  // of it, so which of them lights up is the bin and nothing else.
  //
  // LAST, and it depends on being last: phase 7 emptied the ring and unset the
  // texture base, so each arm's first column is what the engine adopts its base
  // from, which is what lets an arm choose `binPhase` through that base's
  // parity.

  /** Offset of the hot level inside its column, and a size against SCALE_REF
   *  1000 that puts the drawn colour nowhere near GROUND. */
  const HOT_LEVEL = 512;
  const HOT_SIZE = 800;
  const HOT_SLOTS = 40;
  const HOT_TICK = 0.5;
  /** `priceBins.ts`'s MIN_ROW_PX and MAX_BIN_TICKS, mirrored the way ROW_COUNT
   *  is: the gate has to know which bin regime it put the pane in. */
  const MIN_ROW_PX = 4;
  const MAX_BIN_TICKS = 64;
  /** Texture row the hot level lands on. A column's own base is `baseTick` and
   *  the engine adopts `baseTick - VIEWPORT_BASE_OFFSET`, so the two cancel. */
  const HOT_ROW = HOT_LEVEL + VIEWPORT_BASE_OFFSET;

  /** `binTicksFor` mirrored, for the premise below. */
  const binFor = (pxPerTick) =>
    Math.min(MAX_BIN_TICKS, Math.max(1, Math.ceil(MIN_ROW_PX / pxPerTick)));

  /**
   * One arm: a one-level book based at `baseTick`, a pane at `pxPerTick` CSS
   * pixels per tick, and the ground count of the hot row and both neighbours.
   */
  const binArm = async (baseTick, pxPerTick) => {
    const columns = [];
    for (let slot = 0; slot < HOT_SLOTS; slot += 1) {
      columns.push(
        toBase64(frameBytesFor(slot, baseTick, [{ row: HOT_LEVEL, size: HOT_SIZE }])),
      );
    }
    const set = await page.evaluate(
      ({ b64s, base, offset, hotRow, px, tick }) => {
        const probe = window.__heatProbe;
        const canvas = document.querySelector('[data-testid="heatmap-dev"] canvas');
        if (probe === undefined || canvas === null) return null;
        probe.setWindow(null);
        probe.setPriceWindow(null);
        // The texture base is adopted from the first column of an empty engine,
        // so the clear is what lets this arm pick the parity of `binPhase`.
        probe.clear();
        probe.feed(b64s.map((s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0)).buffer));
        // The bin follows CSS pixels per tick, which is the canvas height over
        // the rows the pane spans, so the window is derived from the height the
        // shell left rather than from the viewport this gate asked for.
        const cssHeight = canvas.clientHeight;
        const rowSpan = Math.round(cssHeight / px);
        const rowAtBottom = hotRow - Math.floor(rowSpan / 2);
        const viewportBase = base - offset;
        probe.setPriceWindow({
          loPrice: (viewportBase + rowAtBottom) * tick,
          hiPrice: (viewportBase + rowAtBottom + rowSpan) * tick,
          tickSize: tick,
        });
        return { cssHeight, rowSpan, rowAtBottom, columns: probe.view().count };
      },
      {
        b64s: columns,
        base: baseTick,
        offset: VIEWPORT_BASE_OFFSET,
        hotRow: HOT_ROW,
        px: pxPerTick,
        tick: HOT_TICK,
      },
    );
    if (set === null) return null;

    const read = await page.evaluate(
      ({ rowAtBottom, rowSpan, targets, ground, tol }) => {
        const probe = window.__heatProbe;
        const first = probe?.sample(0);
        if (first == null) return null;
        const height = first.height;
        const rowAt = (y) => Math.floor(rowAtBottom + ((y + 0.5) / height) * rowSpan);
        const rows = targets.map((r) => {
          // The y whose CENTRE sits mid-row, so no assertion turns on a
          // boundary pixel the GPU is entitled to round the other way.
          const y = Math.round(((r + 0.5 - rowAtBottom) * height) / rowSpan - 0.5);
          const s = y >= 0 && y < height ? probe.sample(y) : null;
          if (s === null) return { r, y, width: 0, ground: -1, resolved: -1 };
          let g = 0;
          for (let i = 0; i < s.width; i += 1) {
            if (
              Math.abs(s.pixels[i * 4] - ground[0]) <= tol &&
              Math.abs(s.pixels[i * 4 + 1] - ground[1]) <= tol &&
              Math.abs(s.pixels[i * 4 + 2] - ground[2]) <= tol
            ) {
              g += 1;
            }
          }
          return { r, y, width: s.width, ground: g, resolved: rowAt(y) };
        });
        return { height, rows };
      },
      {
        rowAtBottom: set.rowAtBottom,
        rowSpan: set.rowSpan,
        targets: [HOT_ROW - 1, HOT_ROW, HOT_ROW + 1],
        ground: GROUND,
        tol: TOL,
      },
    );
    return read === null ? null : { ...set, ...read };
  };

  /**
   * Assert one arm. `draws` and `blank` are offsets from the hot row: the rows
   * the bin must have spread the level onto, and the rows it must not have.
   */
  const checkArm = (label, arm, wantBin, draws, blank) => {
    if (arm === null) {
      check(`${label}: the arm came back`, false);
      return;
    }
    const at = (d) => arm.rows.find((r) => r.r === HOT_ROW + d);
    const pxPerTick = arm.cssHeight / arm.rowSpan;
    // Premises, and both are load-bearing. A pane in the other bin regime, or a
    // y that resolves to a texture row it was not picked for, would satisfy
    // every assertion below while measuring something else.
    check(
      `${label}: the pane bins at ${wantBin} (${arm.cssHeight}px over ${arm.rowSpan} rows)`,
      binFor(pxPerTick) === wantBin,
      `${pxPerTick.toFixed(3)} px per tick bins at ${binFor(pxPerTick)}`,
    );
    check(
      `${label}: the book is drawn and every sampled y lands on its own row`,
      arm.columns === HOT_SLOTS && arm.rows.every((r) => r.width > 0 && r.resolved === r.r),
      `${arm.columns} columns, ${arm.rows.map((r) => `y${r.y}->${r.resolved} want ${r.r}`).join(' ')}`,
    );
    for (const d of draws) {
      const r = at(d);
      check(
        `${label}: row ${HOT_ROW + d} draws the book`,
        r !== undefined && r.width > 0 && r.ground === 0,
        `${r?.ground} of ${r?.width}px are ground at y${r?.y}`,
      );
    }
    for (const d of blank) {
      const r = at(d);
      check(
        `${label}: row ${HOT_ROW + d} stays ground`,
        r !== undefined && r.width > 0 && r.ground === r.width,
        `${r?.ground} of ${r?.width}px are ground at y${r?.y}`,
      );
    }
  };

  // An EVEN base tick puts `binPhase` at zero, so the bin holding the hot row
  // is [hot, hot + 1] and the partner is the row ABOVE. The row below is the
  // far side of the neighbouring bin and has to stay ground, which is what
  // separates a MAX over the bin from a level smeared over both neighbours.
  checkArm('bin 2 phase 0', await binArm(BASE_TICK, 3), 2, [0, 1], [-1]);
  // An ODD one puts it at one: the bin becomes [hot - 1, hot] and the partner
  // flips to the row BELOW. Nothing but the base's parity moved between the two
  // arms, so an assertion that reads only `binRows` cannot pass both.
  checkArm('bin 2 phase 1', await binArm(BASE_TICK + 1, 3), 2, [0, -1], [1]);
  // At a bin of 2 the phase is 0 or 1 and `-p` is congruent to `+p` modulo 2, so
  // both arms above pass under a mirrored anchoring. Three is the smallest bin
  // that separates the direction; this base puts the hot row at its bin's bottom.
  checkArm('bin 3 phase 1', await binArm(BASE_TICK + 2, 1.5), 3, [0, 1], [-1]);
  // And the other side of the bin itself: zoomed in far enough that a tick owns
  // a row, neither neighbour draws.
  checkArm('bin 1', await binArm(BASE_TICK, 8), 1, [0], [-1, 1]);
  await page.screenshot({ path: path.join(outDir, 'p3-heatmap-bins.png') });

  /* -- phase 9: the seven-stop ramp resolves its exact stops (W1) --------- */

  // The ramp is data plus one arithmetic constant, and jsdom has no WebGL2,
  // so this phase is the only instrument that executes `ramp()`. With
  // SCALE_REF = 1000 a fed size of 500 sits at t = 0.5, which the seven-stop
  // function resolves to exactly uRamp[3] with no interpolation, and a fed
  // size of 1000 sits at t = 1.0, which resolves to uRamp[6] through the
  // `min` clamp. The second arm is the one that matters: under the shipped
  // five-stop shader t = 1.0 resolves to the old pale-yellow top stop.
  const RAMP_SLOTS = 40;
  const RAMP_LEVEL = 512;
  const RAMP_TICK = 0.5;
  const RAMP_ROW = RAMP_LEVEL + VIEWPORT_BASE_OFFSET;

  const rampArm = async (size) => {
    const columns = [];
    for (let slot = 0; slot < RAMP_SLOTS; slot += 1) {
      columns.push(toBase64(frameBytesFor(slot, BASE_TICK, [{ row: RAMP_LEVEL, size }])));
    }
    const set = await page.evaluate(
      ({ b64s, base, offset, hotRow, tick }) => {
        const probe = window.__heatProbe;
        const canvas = document.querySelector('[data-testid="heatmap-dev"] canvas');
        if (probe === undefined || canvas === null) return null;
        probe.setWindow(null);
        probe.setPriceWindow(null);
        // The texture base is adopted from the first column of an empty
        // engine, so the clear lets this arm put the hot row where it wants.
        probe.clear();
        probe.feed(b64s.map((s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0)).buffer));
        const held = probe.view();
        // The whole width shows the fed columns, so every pixel of the hot
        // row draws the same level.
        probe.setWindow({
          fromMs: held.firstAbsIdx * 50,
          toMs: (held.firstAbsIdx + held.count) * 50,
        });
        // A bin of one tick per row, the way phase 8's bin-1 arm picks it.
        const cssHeight = canvas.clientHeight;
        const rowSpan = Math.round(cssHeight / 8);
        const rowAtBottom = hotRow - Math.floor(rowSpan / 2);
        const viewportBase = base - offset;
        probe.setPriceWindow({
          loPrice: (viewportBase + rowAtBottom) * tick,
          hiPrice: (viewportBase + rowAtBottom + rowSpan) * tick,
          tickSize: tick,
        });
        return { cssHeight, rowSpan, rowAtBottom, columns: probe.view().count };
      },
      {
        b64s: columns,
        base: BASE_TICK,
        offset: VIEWPORT_BASE_OFFSET,
        hotRow: RAMP_ROW,
        tick: RAMP_TICK,
      },
    );
    if (set === null) return null;

    const read = await page.evaluate(
      ({ rowAtBottom, rowSpan, hotRow }) => {
        const probe = window.__heatProbe;
        const first = probe?.sample(0);
        if (first == null) return null;
        const height = first.height;
        const rowAt = (y) => Math.floor(rowAtBottom + ((y + 0.5) / height) * rowSpan);
        // The y whose centre sits mid-row, so no assertion turns on a
        // boundary pixel the GPU is entitled to round the other way.
        const y = Math.round(((hotRow + 0.5 - rowAtBottom) * height) / rowSpan - 0.5);
        const s = y >= 0 && y < height ? probe.sample(y) : null;
        if (s === null) return null;
        return { y, width: s.width, pixels: s.pixels, error: s.error, resolved: rowAt(y) };
      },
      { rowAtBottom: set.rowAtBottom, rowSpan: set.rowSpan, hotRow: RAMP_ROW },
    );
    return read === null ? null : { ...set, ...read };
  };

  const checkRampArm = async (label, size, want) => {
    const arm = await rampArm(size);
    if (arm === null) {
      check(`${label}: the arm came back`, false);
      return;
    }
    // Premises. A pane in the wrong bin regime, a y resolving to another
    // row, or a row with no drawn pixel would satisfy the colour assertion
    // below while measuring something else, or pass it vacuously.
    const pxPerTick = arm.cssHeight / arm.rowSpan;
    check(
      `${label}: the pane bins at 1 (${arm.cssHeight}px over ${arm.rowSpan} rows)`,
      binFor(pxPerTick) === 1,
      `${pxPerTick.toFixed(3)} px per tick bins at ${binFor(pxPerTick)}`,
    );
    check(
      `${label}: the book is drawn and the sampled y lands on its own row`,
      arm.columns === RAMP_SLOTS && arm.width > 0 && arm.resolved === RAMP_ROW,
      `${arm.columns} columns, y${arm.y}->${arm.resolved} want ${RAMP_ROW}`,
    );
    const near = (i) =>
      Math.abs(arm.pixels[i * 4] - want[0]) <= TOL &&
      Math.abs(arm.pixels[i * 4 + 1] - want[1]) <= TOL &&
      Math.abs(arm.pixels[i * 4 + 2] - want[2]) <= TOL;
    let hits = 0;
    for (let i = 0; i < arm.width; i += 1) if (near(i)) hits += 1;
    check(
      `${label}: the arm's rows map onto pixels at all`,
      hits > 0,
      `${hits} of ${arm.width}px within ${TOL} of [${want}]`,
    );
    check(
      `${label}: every pixel of the row draws stop [${want}] (${arm.width}px)`,
      arm.width > 0 && hits === arm.width,
      `${hits} of ${arm.width}px within ${TOL} of [${want}]`,
    );
  };

  // t = 0.5 resolves to exactly uRamp[3], thermal [0.20, 0.75, 0.62].
  await checkRampArm('ramp stop 3', 500, [51, 191, 158]);
  // t = 1.0 resolves to exactly uRamp[6] through the min clamp, thermal
  // [0.92, 0.16, 0.10]. Under the shipped five-stop shader this pixel is the
  // old pale-yellow top stop, so this arm fails red and passes green.
  await checkRampArm('ramp stop 6', 1000, [235, 41, 26]);
  await page.screenshot({ path: path.join(outDir, 'p3-heatmap-ramp.png') });

  /* -- phase 10: exposure and gamma reshape the transfer (W2) --------- */

  // No unit test executes the shader copy of the transfer, since jsdom has
  // no WebGL2. This phase pins the two knobs as distinct operations on the
  // same input, raw 0.25: gamma 0.5 and exposure 2 both reach ramp(0.5).
  const CURVE_SLOTS = 40;
  const CURVE_LEVEL = 512;
  const CURVE_TICK = 0.5;
  const CURVE_SIZE = 250;
  // Twice the fixture's SCALE_REF, which is the only region where clamping
  // before the gain and clamping after it give different colours.
  const OVER_SIZE = 2000;
  const CURVE_ROW = CURVE_LEVEL + VIEWPORT_BASE_OFFSET;
  const TOP_STOP = [235, 41, 26];

  const curveColumns = [];
  for (let slot = 0; slot < CURVE_SLOTS; slot += 1) {
    curveColumns.push(toBase64(frameBytesFor(slot, BASE_TICK, [{ row: CURVE_LEVEL, size: CURVE_SIZE }])));
  }
  const curveSet = await page.evaluate(
    ({ b64s, base, offset, hotRow, tick }) => {
      const probe = window.__heatProbe;
      const canvas = document.querySelector('[data-testid="heatmap-dev"] canvas');
      if (probe === undefined || canvas === null) return null;
      probe.setWindow(null);
      probe.setPriceWindow(null);
      probe.clear();
      probe.feed(b64s.map((s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0)).buffer));
      const held = probe.view();
      probe.setWindow({
        fromMs: held.firstAbsIdx * 50,
        toMs: (held.firstAbsIdx + held.count) * 50,
      });
      const cssHeight = canvas.clientHeight;
      const rowSpan = Math.round(cssHeight / 8);
      const rowAtBottom = hotRow - Math.floor(rowSpan / 2);
      const viewportBase = base - offset;
      probe.setPriceWindow({
        loPrice: (viewportBase + rowAtBottom) * tick,
        hiPrice: (viewportBase + rowAtBottom + rowSpan) * tick,
        tickSize: tick,
      });
      return { cssHeight, rowSpan, rowAtBottom, columns: probe.view().count };
    },
    {
      b64s: curveColumns,
      base: BASE_TICK,
      offset: VIEWPORT_BASE_OFFSET,
      hotRow: CURVE_ROW,
      tick: CURVE_TICK,
    },
  );
  check('the curve arm came back', curveSet !== null);

  // Premise for every pixel assertion below: without the W2 probe method
  // there is no style to set, so the arms below cannot run. Fails red.
  const styleCapable = await page.evaluate(() => typeof window.__heatProbe?.setStyle === 'function');
  check('the probe exposes setStyle', styleCapable === true, 'no style probe in this build');

  const curveRead = async (style) =>
    page.evaluate(
      ({ rowAtBottom, rowSpan, hotRow, st }) => {
        const probe = window.__heatProbe;
        const first = probe?.sample(0);
        if (first == null) return null;
        probe.setStyle(st);
        const height = first.height;
        const rowAt = (y) => Math.floor(rowAtBottom + ((y + 0.5) / height) * rowSpan);
        const y = Math.round(((hotRow + 0.5 - rowAtBottom) * height) / rowSpan - 0.5);
        const s = y >= 0 && y < height ? probe.sample(y) : null;
        if (s === null) return null;
        return { y, width: s.width, pixels: s.pixels, error: s.error, resolved: rowAt(y) };
      },
      { rowAtBottom: curveSet.rowAtBottom, rowSpan: curveSet.rowSpan, hotRow: CURVE_ROW, st: style },
    );

  const checkCurveArm = async (label, style, want) => {
    const arm = await curveRead(style);
    if (arm === null) {
      check(`${label}: the arm came back`, false);
      return;
    }
    const pxPerTick = curveSet.cssHeight / curveSet.rowSpan;
    check(
      `${label}: the pane bins at 1 (${curveSet.cssHeight}px over ${curveSet.rowSpan} rows)`,
      binFor(pxPerTick) === 1,
      `${pxPerTick.toFixed(3)} px per tick bins at ${binFor(pxPerTick)}`,
    );
    check(
      `${label}: the book is drawn and the sampled y lands on its own row`,
      curveSet.columns === CURVE_SLOTS && arm.width > 0 && arm.resolved === CURVE_ROW,
      `${curveSet.columns} columns, y${arm.y}->${arm.resolved} want ${CURVE_ROW}`,
    );
    const near = (i) =>
      Math.abs(arm.pixels[i * 4] - want[0]) <= TOL &&
      Math.abs(arm.pixels[i * 4 + 1] - want[1]) <= TOL &&
      Math.abs(arm.pixels[i * 4 + 2] - want[2]) <= TOL;
    let hits = 0;
    for (let i = 0; i < arm.width; i += 1) if (near(i)) hits += 1;
    check(
      `${label}: the arm's rows map onto pixels at all`,
      hits > 0,
      `${hits} of ${arm.width}px within ${TOL} of [${want}]`,
    );
    check(
      `${label}: every pixel of the row draws [${want}] (${arm.width}px)`,
      arm.width > 0 && hits === arm.width,
      `${hits} of ${arm.width}px within ${TOL} of [${want}]`,
    );
  };

  if (styleCapable === true && curveSet !== null) {
    const baseCurve = { palette: 'thermal', lightMode: false, filter: null, exposure: 1, gamma: 1 };
    // Raw 0.25 at identity: s = 1.5, the midpoint of stops 1 and 2.
    await checkCurveArm('identity exposure 1 gamma 1', baseCurve, [18, 108, 162]);
    // The same input lifted to ramp(0.5), exactly stop 3, by the power curve.
    await checkCurveArm('gamma 0.5 lifts 0.25 to 0.5', { ...baseCurve, gamma: 0.5 }, [51, 191, 158]);
    // The same pixel by the linear gain instead: the two knobs meet on one
    // input, which a single-knob arm cannot show.
    await checkCurveArm('exposure 2 doubles 0.25 to 0.5', { ...baseCurve, exposure: 2 }, [51, 191, 158]);
    // The filter reads the RAW 0.25 against the 30% threshold, not the
    // transferred 0.5, so under gamma 0.5 the cell stays ground. Filtering
    // on the post-transfer t would draw it instead.
    const rawFiltered = await curveRead({ ...baseCurve, gamma: 0.5, filter: { unit: 'percent', level: 30 } });
    check('the raw-filter arm came back', rawFiltered !== null);
    if (rawFiltered !== null) {
      let ground = 0;
      for (let i = 0; i < rawFiltered.width; i += 1) {
        if (
          Math.abs(rawFiltered.pixels[i * 4] - GROUND[0]) <= TOL &&
          Math.abs(rawFiltered.pixels[i * 4 + 1] - GROUND[1]) <= TOL &&
          Math.abs(rawFiltered.pixels[i * 4 + 2] - GROUND[2]) <= TOL
        ) {
          ground += 1;
        }
      }
      check(
        'a cell below the raw threshold stays ground under gamma 0.5',
        rawFiltered.width > 0 && ground === rawFiltered.width,
        `${ground} of ${rawFiltered.width}px are ground`,
      );
    }

    // The one input where the CPU definition and the shader can disagree: a
    // level ABOVE its column's reference, turned down. heatT clamps after the
    // gain, so raw 2.0 at exposure 0.5 is 1.0 and stays the top stop; a shader
    // clamping before the gain flattens it to 0.5 and draws stop 3 instead.
    const overColumns = [];
    for (let slot = 0; slot < CURVE_SLOTS; slot += 1) {
      overColumns.push(toBase64(frameBytesFor(slot, BASE_TICK, [{ row: CURVE_LEVEL, size: OVER_SIZE }])));
    }
    const overFed = await page.evaluate(
      ({ b64s, rowAtBottom, rowSpan, base, offset, tick }) => {
        const probe = window.__heatProbe;
        if (probe === undefined) return null;
        probe.setWindow(null);
        probe.setPriceWindow(null);
        probe.clear();
        probe.feed(b64s.map((s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0)).buffer));
        const held = probe.view();
        probe.setWindow({
          fromMs: held.firstAbsIdx * 50,
          toMs: (held.firstAbsIdx + held.count) * 50,
        });
        const viewportBase = base - offset;
        probe.setPriceWindow({
          loPrice: (viewportBase + rowAtBottom) * tick,
          hiPrice: (viewportBase + rowAtBottom + rowSpan) * tick,
          tickSize: tick,
        });
        return probe.view().count;
      },
      {
        b64s: overColumns,
        rowAtBottom: curveSet.rowAtBottom,
        rowSpan: curveSet.rowSpan,
        base: BASE_TICK,
        offset: VIEWPORT_BASE_OFFSET,
        tick: CURVE_TICK,
      },
    );
    check('the over-reference book is drawn', overFed === CURVE_SLOTS, `${overFed} columns`);
    const overArm = await curveRead({ ...baseCurve, exposure: 0.5 });
    check('the over-reference arm came back', overArm !== null);
    if (overArm !== null) {
      // Premise, so a miss cannot pass vacuously: the sampled y is the hot row.
      check(
        'the over-reference arm samples its own row',
        overArm.width > 0 && overArm.resolved === CURVE_ROW,
        `y${overArm.y}->${overArm.resolved} want ${CURVE_ROW}`,
      );
      let top = 0;
      for (let i = 0; i < overArm.width; i += 1) {
        if (
          Math.abs(overArm.pixels[i * 4] - TOP_STOP[0]) <= TOL &&
          Math.abs(overArm.pixels[i * 4 + 1] - TOP_STOP[1]) <= TOL &&
          Math.abs(overArm.pixels[i * 4 + 2] - TOP_STOP[2]) <= TOL
        ) {
          top += 1;
        }
      }
      check(
        'a level above the reference holds the top stop at exposure 0.5',
        overArm.width > 0 && top === overArm.width,
        `${top} of ${overArm.width}px within ${TOL} of [${TOP_STOP}]`,
      );
    }
  }
  await page.screenshot({ path: path.join(outDir, 'p3-heatmap-curve.png') });

  /* -- phase 11: one denominator across the drawable ring (W4) --------- */

  // vitest runs under jsdom with no WebGL2, so no unit test executes the
  // shader copy of the denominator. This phase is the only instrument that
  // sees it. Two runs in one ring share one fed size: under the shipped
  // per-column shader they draw two colours, under the ring median one.
  const RING_SLOTS = 40;
  const RING_LEVEL = 512;
  const RING_TICK = 0.5;
  const RING_ROW = RING_LEVEL + VIEWPORT_BASE_OFFSET;
  const RING_SIZE = 20;
  const QUIET_REF = 20;
  const SPIKE_REF = 109;

  const ringColumns = [];
  for (let slot = 0; slot < RING_SLOTS; slot += 1) {
    const scaleRef = slot < RING_SLOTS / 2 ? QUIET_REF : SPIKE_REF;
    ringColumns.push(
      toBase64(frameBytesFor(slot, BASE_TICK, [{ row: RING_LEVEL, size: RING_SIZE }], 0, scaleRef)),
    );
  }

  const ringSet = await page.evaluate(
    ({ b64s, base, offset, hotRow, tick }) => {
      const probe = window.__heatProbe;
      const canvas = document.querySelector('[data-testid="heatmap-dev"] canvas');
      if (probe === undefined || canvas === null) return null;
      probe.setWindow(null);
      probe.setPriceWindow(null);
      probe.clear();
      probe.feed(b64s.map((s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0)).buffer));
      const held = probe.view();
      probe.setWindow({
        fromMs: held.firstAbsIdx * 50,
        toMs: (held.firstAbsIdx + held.count) * 50,
      });
      const cssHeight = canvas.clientHeight;
      const rowSpan = Math.round(cssHeight / 8);
      const rowAtBottom = hotRow - Math.floor(rowSpan / 2);
      const viewportBase = base - offset;
      probe.setPriceWindow({
        loPrice: (viewportBase + rowAtBottom) * tick,
        hiPrice: (viewportBase + rowAtBottom + rowSpan) * tick,
        tickSize: tick,
      });
      return { cssHeight, rowSpan, rowAtBottom, columns: probe.view().count };
    },
    {
      b64s: ringColumns,
      base: BASE_TICK,
      offset: VIEWPORT_BASE_OFFSET,
      hotRow: RING_ROW,
      tick: RING_TICK,
    },
  );
  check('the ring arm came back', ringSet !== null);

  const ringRead = () =>
    page.evaluate(
      ({ rowAtBottom, rowSpan, hotRow }) => {
        const probe = window.__heatProbe;
        const first = probe?.sample(0);
        if (first == null) return null;
        const height = first.height;
        const rowAt = (y) => Math.floor(rowAtBottom + ((y + 0.5) / height) * rowSpan);
        const y = Math.round(((hotRow + 0.5 - rowAtBottom) * height) / rowSpan - 0.5);
        const s = y >= 0 && y < height ? probe.sample(y) : null;
        if (s === null) return null;
        return { y, width: s.width, pixels: s.pixels, error: s.error, resolved: rowAt(y) };
      },
      { rowAtBottom: ringSet?.rowAtBottom, rowSpan: ringSet?.rowSpan, hotRow: RING_ROW },
    );

  if (ringSet !== null) {
    const arm = await ringRead();
    check('the ring arm read back', arm !== null);
    if (arm !== null) {
      const pxPerTick = ringSet.cssHeight / ringSet.rowSpan;
      check(
        `ring denominator: the pane bins at 1 (${ringSet.cssHeight}px over ${ringSet.rowSpan} rows)`,
        binFor(pxPerTick) === 1,
        `${pxPerTick.toFixed(3)} px per tick bins at ${binFor(pxPerTick)}`,
      );
      check(
        'ring denominator: the book is drawn and the sampled y lands on its own row',
        ringSet.columns === RING_SLOTS && arm.width > 0 && arm.resolved === RING_ROW,
        `${ringSet.columns} columns, y${arm.y}->${arm.resolved} want ${RING_ROW}`,
      );
      // One fed size in two runs with different references. Under the ring
      // median every pixel draws the same colour; under the shipped
      // per-column shader the halves differ. Fails red, passes green.
      const same = (a, b) =>
        Math.abs(arm.pixels[a * 4] - arm.pixels[b * 4]) <= TOL &&
        Math.abs(arm.pixels[a * 4 + 1] - arm.pixels[b * 4 + 1]) <= TOL &&
        Math.abs(arm.pixels[a * 4 + 2] - arm.pixels[b * 4 + 2]) <= TOL;
      let mismatched = 0;
      for (let i = 1; i < arm.width; i += 1) {
        if (!same(0, i)) mismatched += 1;
      }
      // Council A8: the arm below asks only that every pixel AGREE, which a run
      // that painted ground everywhere satisfies for free. So state the premise
      // first, the same way phase 12 does with its own ground row.
      const offGround =
        Math.abs(arm.pixels[0] - GROUND[0]) > TOL ||
        Math.abs(arm.pixels[1] - GROUND[1]) > TOL ||
        Math.abs(arm.pixels[2] - GROUND[2]) > TOL;
      check(
        'ring denominator: the sampled row is drawn, not ground',
        arm.width > 0 && offGround,
        `first px rgb(${arm.pixels[0]} ${arm.pixels[1]} ${arm.pixels[2]})`
          + ` against ground rgb(${GROUND.join(' ')})`,
      );
      check(
        'the same fed size draws the same pixel in both runs',
        arm.width > 0 && mismatched === 0,
        `${mismatched} of ${arm.width}px differ from the first`,
      );
    }
  }

  // The zero-reference arm, the only one reaching `max(ref, 1.0)`. A fed size
  // of 1 at exposure 0.5 is ramp(0.5) through the clamp and the top stop
  // without it, so without the clamp the row saturates.
  const zeroColumns = [];
  for (let slot = 0; slot < 20; slot += 1) {
    zeroColumns.push(
      toBase64(frameBytesFor(slot, BASE_TICK, [{ row: RING_LEVEL, size: 1 }], 0, 0)),
    );
  }
  const zeroFed = await page.evaluate(
    ({ b64s, base, offset, rowAtBottom, rowSpan, tick }) => {
      const probe = window.__heatProbe;
      if (probe === undefined) return null;
      probe.setWindow(null);
      probe.setPriceWindow(null);
      probe.clear();
      probe.feed(b64s.map((s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0)).buffer));
      const held = probe.view();
      probe.setWindow({
        fromMs: held.firstAbsIdx * 50,
        toMs: (held.firstAbsIdx + held.count) * 50,
      });
      // The same band the ring arm set, because this arm samples with the ring
      // arm's row constants. Without it the engine has no price window, the
      // sampled row is unpainted ground, and every assertion below is vacuous.
      const viewportBase = base - offset;
      probe.setPriceWindow({
        loPrice: (viewportBase + rowAtBottom) * tick,
        hiPrice: (viewportBase + rowAtBottom + rowSpan) * tick,
        tickSize: tick,
      });
      return probe.view().count;
    },
    {
      b64s: zeroColumns,
      base: BASE_TICK,
      offset: VIEWPORT_BASE_OFFSET,
      rowAtBottom: ringSet?.rowAtBottom,
      rowSpan: ringSet?.rowSpan,
      tick: RING_TICK,
    },
  );
  check('the zero-reference book is drawn', zeroFed === 20, `${zeroFed} columns`);
  const zeroArm = await page.evaluate(
    ({ rowAtBottom, rowSpan, hotRow }) => {
      const probe = window.__heatProbe;
      const first = probe?.sample(0);
      if (first == null) return null;
      probe.setStyle({ palette: 'thermal', lightMode: false, filter: null, exposure: 0.5, gamma: 1 });
      const height = first.height;
      const rowAt = (y) => Math.floor(rowAtBottom + ((y + 0.5) / height) * rowSpan);
      const y = Math.round(((hotRow + 0.5 - rowAtBottom) * height) / rowSpan - 0.5);
      const s = y >= 0 && y < height ? probe.sample(y) : null;
      if (s === null) return null;
      return { y, width: s.width, pixels: s.pixels, resolved: rowAt(y) };
    },
    { rowAtBottom: ringSet?.rowAtBottom, rowSpan: ringSet?.rowSpan, hotRow: RING_ROW },
  );
  check('the zero-reference arm came back', zeroArm !== null);
  if (zeroArm !== null) {
    check(
      'the zero-reference arm samples its own row',
      zeroArm.width > 0 && zeroArm.resolved === RING_ROW,
      `y${zeroArm.y}->${zeroArm.resolved} want ${RING_ROW}`,
    );
    // The exact colour, not merely "not the top stop". An inequality is also
    // satisfied by ground, so it passed for as long as this arm painted
    // nothing, and the mutant it exists to kill survived a full pass.
    const WANT = [51, 191, 158];
    let hits = 0;
    for (let i = 0; i < zeroArm.width; i += 1) {
      if (
        Math.abs(zeroArm.pixels[i * 4] - WANT[0]) <= TOL &&
        Math.abs(zeroArm.pixels[i * 4 + 1] - WANT[1]) <= TOL &&
        Math.abs(zeroArm.pixels[i * 4 + 2] - WANT[2]) <= TOL
      ) {
        hits += 1;
      }
    }
    check(
      'a zero reference draws ramp(0.5), which is the clamp holding',
      zeroArm.width > 0 && hits === zeroArm.width,
      `${hits} of ${zeroArm.width}px within ${TOL} of [${WANT}], `
        + `row 0 is [${zeroArm.pixels[0]},${zeroArm.pixels[1]},${zeroArm.pixels[2]}]`,
    );
    await page.evaluate(() => {
      window.__heatProbe?.setStyle({ palette: 'thermal', lightMode: false, filter: null, exposure: 1, gamma: 1 });
    });
  }

  // The rollback. Without the probe method there is no way to reach
  // `uRingRef == 0` after a column has arrived, so this fails red. Fails red.
  const ringCapable = await page.evaluate(() => typeof window.__heatProbe?.setRingRefEnabled === 'function');
  check('the probe exposes setRingRefEnabled', ringCapable === true, 'no ring switch in this build');
  if (ringCapable === true && ringSet !== null) {
    const halvesDiffer = async () => {
      const arm = await ringRead();
      if (arm === null || arm.width === 0) return null;
      const same = (a, b) =>
        Math.abs(arm.pixels[a * 4] - arm.pixels[b * 4]) <= TOL &&
        Math.abs(arm.pixels[a * 4 + 1] - arm.pixels[b * 4 + 1]) <= TOL &&
        Math.abs(arm.pixels[a * 4 + 2] - arm.pixels[b * 4 + 2]) <= TOL;
      let mismatched = 0;
      for (let i = 1; i < arm.width; i += 1) {
        if (!same(0, i)) mismatched += 1;
      }
      return mismatched > 0;
    };
    await page.evaluate(
      ({ b64s, base, offset, hotRow, tick }) => {
        const probe = window.__heatProbe;
        if (probe === undefined) return;
        probe.setWindow(null);
        probe.setPriceWindow(null);
        probe.clear();
        probe.feed(b64s.map((s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0)).buffer));
        const held = probe.view();
        probe.setWindow({
          fromMs: held.firstAbsIdx * 50,
          toMs: (held.firstAbsIdx + held.count) * 50,
        });
        const canvas = document.querySelector('[data-testid="heatmap-dev"] canvas');
        const cssHeight = canvas?.clientHeight ?? 1362;
        const rowSpan = Math.round(cssHeight / 8);
        const rowAtBottom = hotRow - Math.floor(rowSpan / 2);
        const viewportBase = base - offset;
        probe.setPriceWindow({
          loPrice: (viewportBase + rowAtBottom) * tick,
          hiPrice: (viewportBase + rowAtBottom + rowSpan) * tick,
          tickSize: tick,
        });
      },
      {
        b64s: ringColumns,
        base: BASE_TICK,
        offset: VIEWPORT_BASE_OFFSET,
        hotRow: RING_ROW,
        tick: RING_TICK,
      },
    );
    await page.evaluate(() => window.__heatProbe?.setRingRefEnabled(false));
    check('the runs draw different pixels with the ring denominator off', (await halvesDiffer()) === true);
    await page.evaluate(() => window.__heatProbe?.setRingRefEnabled(true));
    check('the runs draw the same pixel with the ring denominator on', (await halvesDiffer()) === false);
  }
  await page.screenshot({ path: path.join(outDir, 'p3-heatmap-ring.png') });

  /* -- phase 12: the volume filter fades across a band (W3) --------- */

  // jsdom has no WebGL2, so no vitest arm executes the shader copy of the
  // filter. This phase is the only instrument that sees these draws. One
  // book at one size, fed once, drawn FOUR times at four filter levels
  // through the setStyle probe W2 added. The size is fixed at 200 against
  // SCALE_REF 1000, so t is identical in every draw and only pass moves;
  // varying the size would move pass and t together and the distance from
  // ground would mix the two effects.
  const FADE_SLOTS = 40;
  const FADE_LEVEL = 512;
  const FADE_TICK = 0.5;
  const FADE_SIZE = 200;
  const FADE_ROW = FADE_LEVEL + VIEWPORT_BASE_OFFSET;
  // An off-book row inside the same price window, whose pixel is the ground
  // this phase measures against. Ground is read from the frame, never
  // assumed: asserting against the constant would pass on a uniform
  // mis-paint of the whole pane.
  const FADE_GROUND_ROW = FADE_ROW + 24;

  const fadeColumns = [];
  for (let slot = 0; slot < FADE_SLOTS; slot += 1) {
    fadeColumns.push(toBase64(frameBytesFor(slot, BASE_TICK, [{ row: FADE_LEVEL, size: FADE_SIZE }])));
  }
  const fadeSet = await page.evaluate(
    ({ b64s, base, offset, hotRow, tick }) => {
      const probe = window.__heatProbe;
      const canvas = document.querySelector('[data-testid="heatmap-dev"] canvas');
      if (probe === undefined || canvas === null) return null;
      probe.setWindow(null);
      probe.setPriceWindow(null);
      probe.clear();
      probe.feed(b64s.map((s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0)).buffer));
      const held = probe.view();
      probe.setWindow({
        fromMs: held.firstAbsIdx * 50,
        toMs: (held.firstAbsIdx + held.count) * 50,
      });
      // The same band shape the ring arm sets: without a price window the
      // sampled rows are unpainted ground and every assertion below passes
      // vacuously. That exact defect stood in the zero-reference arm until
      // 80257462.
      const cssHeight = canvas.clientHeight;
      const rowSpan = Math.round(cssHeight / 8);
      const rowAtBottom = hotRow - Math.floor(rowSpan / 2);
      const viewportBase = base - offset;
      probe.setPriceWindow({
        loPrice: (viewportBase + rowAtBottom) * tick,
        hiPrice: (viewportBase + rowAtBottom + rowSpan) * tick,
        tickSize: tick,
      });
      return { cssHeight, rowSpan, rowAtBottom, columns: probe.view().count };
    },
    {
      b64s: fadeColumns,
      base: BASE_TICK,
      offset: VIEWPORT_BASE_OFFSET,
      hotRow: FADE_ROW,
      tick: FADE_TICK,
    },
  );
  check('the fade arm came back', fadeSet !== null);

  // One draw: set the filter level, then read the hot row and the ground row
  // back off the GPU in the same composite.
  const fadeRead = async (level, unit = 'percent') =>
    page.evaluate(
      ({ rowAtBottom, rowSpan, hotRow, groundRow, lv, un }) => {
        const probe = window.__heatProbe;
        const first = probe?.sample(0);
        if (first == null) return null;
        probe.setStyle({
          palette: 'thermal',
          lightMode: false,
          filter: { unit: un, level: lv },
          exposure: 1,
          gamma: 1,
        });
        const height = first.height;
        const rowAt = (y) => Math.floor(rowAtBottom + ((y + 0.5) / height) * rowSpan);
        const readRow = (r) => {
          const y = Math.round(((r + 0.5 - rowAtBottom) * height) / rowSpan - 0.5);
          const s = y >= 0 && y < height ? probe.sample(y) : null;
          if (s === null) return null;
          return { y, width: s.width, pixels: s.pixels, resolved: rowAt(y) };
        };
        const hot = readRow(hotRow);
        const ground = readRow(groundRow);
        if (hot === null || ground === null) return null;
        return { hot, ground };
      },
      {
        rowAtBottom: fadeSet?.rowAtBottom,
        rowSpan: fadeSet?.rowSpan,
        hotRow: FADE_ROW,
        groundRow: FADE_GROUND_ROW,
        lv: level,
        un: unit,
      },
    );

  if (fadeSet !== null) {
    const draws = {};
    for (const [name, level] of [
      ['A', 10],
      ['B', 20],
      ['C', 22],
      ['D', 25],
    ]) {
      draws[name] = await fadeRead(level);
      check(`the fade draw ${name} (level ${level}) came back`, draws[name] !== null);
    }

    if (draws.A !== null && draws.B !== null && draws.C !== null && draws.D !== null) {
      const pxPerTick = fadeSet.cssHeight / fadeSet.rowSpan;
      check(
        `fade: the pane bins at 1 (${fadeSet.cssHeight}px over ${fadeSet.rowSpan} rows)`,
        binFor(pxPerTick) === 1,
        `${pxPerTick.toFixed(3)} px per tick bins at ${binFor(pxPerTick)}`,
      );
      const rowsOk = [draws.A, draws.B, draws.C, draws.D].every(
        (d) =>
          d.hot.width > 0 &&
          d.hot.resolved === FADE_ROW &&
          d.ground.width > 0 &&
          d.ground.resolved === FADE_GROUND_ROW,
      );
      check(
        'fade: the book is drawn and every sampled y lands on its own row',
        fadeSet.columns === FADE_SLOTS && rowsOk,
        `${fadeSet.columns} columns, hot y${draws.A.hot.y}->${draws.A.hot.resolved} want ${FADE_ROW},`
          + ` ground y${draws.A.ground.y}->${draws.A.ground.resolved} want ${FADE_GROUND_ROW}`,
      );
      const mean = (row) => {
        let r = 0;
        let g = 0;
        let b = 0;
        for (let i = 0; i < row.width; i += 1) {
          r += row.pixels[i * 4];
          g += row.pixels[i * 4 + 1];
          b += row.pixels[i * 4 + 2];
        }
        return [r / row.width, g / row.width, b / row.width];
      };
      const fmt = (c) => `[${c.map((v) => v.toFixed(1)).join(',')}]`;
      const ground = mean(draws.A.ground);
      const colour = { A: mean(draws.A.hot), B: mean(draws.B.hot), C: mean(draws.C.hot), D: mean(draws.D.hot) };
      const dist = (c) => Math.hypot(c[0] - ground[0], c[1] - ground[1], c[2] - ground[2]);
      const dA = dist(colour.A);
      const dC = dist(colour.C);
      const dD = dist(colour.D);
      // Premises, so nothing below passes vacuously or on a mis-paint: A is
      // above the band entirely and must draw the full ramp colour, D is
      // below the band and must be ground.
      check(
        'fade: draw A sits off ground (the book draws above the band)',
        dA > TOL,
        `A ${fmt(colour.A)} against ground ${fmt(ground)}, distance ${dA.toFixed(1)}`,
      );
      check(
        'fade: draw D sits on ground (below the band the level hides)',
        dD <= TOL,
        `D ${fmt(colour.D)} against ground ${fmt(ground)}, distance ${dD.toFixed(1)}`,
      );
      // 1. The exact-threshold property, in the shader, where
      // engineBins.test.ts pins it only on the CPU.
      const sameAB =
        Math.abs(colour.A[0] - colour.B[0]) <= TOL &&
        Math.abs(colour.A[1] - colour.B[1]) <= TOL &&
        Math.abs(colour.A[2] - colour.B[2]) <= TOL;
      check(
        'fade: the threshold draw matches the above-band draw (B == A)',
        sameAB,
        `A ${fmt(colour.A)}, B ${fmt(colour.B)}`,
      );
      // 2. The fade exists at all. Same shape as phase 1's UNCONFIRMED_MIX
      // ratio check.
      check(
        'fade: the in-band draw sits strictly between ground and full (D < C < A)',
        dD < dC && dC < dA,
        `distances from ground ${fmt(ground)}: D ${dD.toFixed(1)}, C ${dC.toFixed(1)}, A ${dA.toFixed(1)}`,
      );
      // 3. Mixes toward ground, not by scaling t: C is COLLINEAR with ground
      // and A, at a ratio strictly inside (0, 1). Scaling t would also land
      // some distance from ground and so passes assertion 2, but off the
      // line, at a different hue. The 0.1 spread absorbs 8-bit rounding,
      // which moves a ratio by at most 0.05 on a channel 10 clear of
      // ground; every channel here differs by far more than that.
      const ratios = [];
      for (let ch = 0; ch < 3; ch += 1) {
        if (Math.abs(colour.A[ch] - ground[ch]) > TOL) {
          ratios.push((colour.C[ch] - ground[ch]) / (colour.A[ch] - ground[ch]));
        }
      }
      const lo = Math.min(...ratios);
      const hi = Math.max(...ratios);
      check(
        'fade: the in-band draw is collinear with ground and full at a ratio strictly inside (0, 1)',
        ratios.length > 0 && hi - lo <= 0.1 && lo > 0 && hi < 1,
        `C ${fmt(colour.C)} against ground ${fmt(ground)} and A ${fmt(colour.A)},`
          + ` ratios [${ratios.map((r) => r.toFixed(3)).join(',')}]`,
      );
      // Council A5: everything above draws the PERCENT branch, and `contracts`
      // appeared nowhere in this file, so the second smoothstep in the shader
      // was drawn by no instrument at all and a hard cut on it survived
      // everything. The same four positions against the fed size of 200
      // itself: 100 is above the band, 200 is the threshold, 220 puts the size
      // inside [187, 220], and 250 puts it under the lower edge of 212.5.
      const ctr = {};
      for (const [name, level] of [
        ['A', 100],
        ['B', 200],
        ['C', 220],
        ['D', 250],
      ]) {
        ctr[name] = await fadeRead(level, 'contracts');
        check(`the contract fade draw ${name} (level ${level}) came back`, ctr[name] !== null);
      }
      if (ctr.A !== null && ctr.B !== null && ctr.C !== null && ctr.D !== null) {
        const cg = mean(ctr.A.ground);
        const cd = (c) => Math.hypot(c[0] - cg[0], c[1] - cg[1], c[2] - cg[2]);
        const cA = mean(ctr.A.hot);
        const cB = mean(ctr.B.hot);
        const cC = mean(ctr.C.hot);
        const cDd = cd(mean(ctr.D.hot));
        check(
          'contract fade: draw A sits off ground (the book draws above the band)',
          cd(cA) > TOL,
          `A ${fmt(cA)} against ground ${fmt(cg)}, distance ${cd(cA).toFixed(1)}`,
        );
        check(
          'contract fade: draw D sits on ground (below the band the level hides)',
          cDd <= TOL,
          `D ${fmt(mean(ctr.D.hot))} against ground ${fmt(cg)}, distance ${cDd.toFixed(1)}`,
        );
        check(
          'contract fade: the threshold draw matches the above-band draw (B == A)',
          Math.abs(cA[0] - cB[0]) <= TOL &&
            Math.abs(cA[1] - cB[1]) <= TOL &&
            Math.abs(cA[2] - cB[2]) <= TOL,
          `A ${fmt(cA)}, B ${fmt(cB)}`,
        );
        check(
          'contract fade: the in-band draw sits strictly between ground and full (D < C < A)',
          cDd < cd(cC) && cd(cC) < cd(cA),
          `distances from ground ${fmt(cg)}: D ${cDd.toFixed(1)}, C ${cd(cC).toFixed(1)},`
            + ` A ${cd(cA).toFixed(1)}`,
        );
      }
      await page.evaluate(() => {
        window.__heatProbe?.setStyle({
          palette: 'thermal',
          lightMode: false,
          filter: null,
          exposure: 1,
          gamma: 1,
        });
      });
    }
    await page.screenshot({ path: path.join(outDir, 'p3-heatmap-fade.png') });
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
  '\nHEATMAP GATE OK — ring wrapped, getError zero, book drawn, the injected gap is a scar and nothing else is, the distrusted run drew a dimmed book, the bin spread one level onto the partner row its phase chose; zero console errors. Shot in .artifacts/p3-heatmap-dev.png',
);
