// U3 headless gate: the strip LIVE dot must match the TopBar dot and must sit on the
// OPTICAL centre of its label. Both halves need a real layout engine, so jsdom cannot
// answer either.
//
// The centring half is the reason this file exists. The spec's stated cause was read from
// the stylesheets and never confirmed in a browser: `.live` is already
// `display:inline-flex; align-items:center`, so the dot is geometrically centred, and the
// leading explanation for it still reading low was that all-caps mono glyphs occupy
// baseline to cap height while the line box also carries descender space below the
// baseline. That is a claim about numbers, so it gets measured rather than assumed, and the
// fix is sized from the measurement instead of nudged by eye.
//
// Three quantities per strip, all in viewport px:
//
//   lineBoxCentre  the centre of the label's line box, which is what `align-items:center`
//                  actually targets.
//   inkCentre      the centre of the label's INK band, from the baseline and the canvas
//                  glyph metrics for the same resolved font. For all-caps this is the
//                  cap-height band, which is what the eye reads as "the centre of the text".
//   dotCentre      the centre of the dot's border box.
//
// `dotCentre - lineBoxCentre` tests the spec's premise (is it geometrically centred?).
// `dotCentre - inkCentre` is the operator's complaint, and its SIGN matters: positive means
// the dot sits below the text's optical centre.
//
// The baseline is derived two independent ways and the run fails if they disagree: once
// from the canvas font metrics, and once from a DOM strut (a zero-size inline-block at
// `vertical-align:baseline`) in an off-screen replica of the label. The strut trick cannot
// be used on the real element, because `.live` is a flex container and an inline-block
// child there becomes a flex item instead of joining the label's line box. One route alone
// would be a number with nothing to check it against.
/* global document, getComputedStyle, Range -- page.evaluate callbacks run in the browser */
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

process.env.PLAYWRIGHT_BROWSERS_PATH ??= 'D:/pw-browsers';
const { chromium } = await import('playwright');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.HEADLESS_PORT ?? 5221);
const base = `http://localhost:${PORT}`;
const outDir = path.join(root, '.artifacts');
const VIEWPORT = { width: 1440, height: 900 };

// Every page that renders SummaryStrip. The design note says four; Intel is a fifth and is
// included here because the fix lands in the one stylesheet all five share.
const ROUTES = ['flow', 'orderflow', 'structure', 'options', 'intel'];

// Sub-pixel rounding, not a visible misalignment.
const CENTRED_PX = 0.5;
// The two baseline derivations are independent, so anything above this means one of them is
// wrong and no number in the run can be trusted.
const BASELINE_AGREE_PX = 0.35;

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

// One page-context function, so every quantity below comes from a single layout pass.
// Splitting it would cost a round trip per number and let the page relayout between them.
function measureInPage() {
  const live = document.querySelector('.strip .live');
  const dot = document.querySelector('.strip .live .dot');
  const statDot = document.querySelector('.stat-dot');
  if (live === null || dot === null) return { error: 'no .strip .live .dot on this page' };

  // The label is the first non-empty text node directly inside `.live`. A Range over it
  // gives its line box, which is the flex line the dot is centred against.
  let labelNode = null;
  for (const n of live.childNodes) {
    if (n.nodeType === 3 && n.textContent.trim().length > 0) {
      labelNode = n;
      break;
    }
  }
  if (labelNode === null) return { error: 'no label text node inside .live' };
  const range = new Range();
  range.selectNodeContents(labelNode);
  const textRect = range.getBoundingClientRect();
  const label = labelNode.textContent;

  const cs = getComputedStyle(live);
  const font = `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize}/${cs.lineHeight} ${cs.fontFamily}`;
  // Canvas wants the shorthand without the line-height component.
  const canvasFont = `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;

  const ctx = document.createElement('canvas').getContext('2d');
  ctx.font = canvasFont;
  const m = ctx.measureText(label);
  const fontAscent = m.fontBoundingBoxAscent;
  const fontDescent = m.fontBoundingBoxDescent;
  const inkAscent = m.actualBoundingBoxAscent;
  const inkDescent = m.actualBoundingBoxDescent;

  // Route 1: the content area (fontAscent + fontDescent) is centred in the line box, so
  // half-leading is symmetric and the baseline follows from the line box top.
  const lineHeight = textRect.height;
  const halfLeading = (lineHeight - (fontAscent + fontDescent)) / 2;
  const baselineCanvas = textRect.top + halfLeading + fontAscent;

  // Route 2: an off-screen replica of the label, NOT a flex container, carrying a
  // zero-size strut at `vertical-align:baseline`. The strut's top IS the baseline.
  const replica = document.createElement('div');
  replica.style.cssText = `position:absolute;left:-9999px;top:0;font:${font};letter-spacing:${cs.letterSpacing};white-space:nowrap`;
  replica.textContent = label;
  const strut = document.createElement('span');
  strut.style.cssText = 'display:inline-block;width:0;height:0;vertical-align:baseline';
  replica.appendChild(strut);
  document.body.appendChild(replica);
  const replicaRect = replica.getBoundingClientRect();
  const baselineOffset = strut.getBoundingClientRect().top - replicaRect.top;
  replica.remove();
  const baselineStrut = textRect.top + baselineOffset;

  const dotRect = dot.getBoundingClientRect();
  const dcs = getComputedStyle(dot);
  const scs = statDot === null ? null : getComputedStyle(statDot);

  return {
    label,
    font,
    resolvedFamily: cs.fontFamily,
    lineHeight,
    fontAscent,
    fontDescent,
    inkAscent,
    inkDescent,
    baselineCanvas,
    baselineStrut,
    lineBoxCentre: textRect.top + textRect.height / 2,
    // The ink band runs from baseline-inkAscent to baseline+inkDescent.
    inkCentre: baselineCanvas - (inkAscent - inkDescent) / 2,
    dotCentre: dotRect.top + dotRect.height / 2,
    dotW: dotRect.width,
    dotH: dotRect.height,
    dotClass: dot.className,
    dotShadow: dcs.boxShadow,
    dotRadius: dcs.borderRadius,
    statW: scs === null ? null : scs.width,
    statH: scs === null ? null : scs.height,
    statShadow: scs === null ? null : scs.boxShadow,
  };
}

let browser;
const rows = [];
try {
  await waitForServer(`${base}/`);
  await mkdir(outDir, { recursive: true });
  browser = await chromium.launch();
  const page = await browser.newPage({ viewport: VIEWPORT, colorScheme: 'dark' });
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(`[console.error] ${m.text()}`);
  });
  page.on('pageerror', (e) => errors.push(`[pageerror] ${e.message}`));

  for (const route of ROUTES) {
    await page.goto(`${base}/gc/${route}`, { waitUntil: 'networkidle' });
    await page.waitForSelector('.strip .live .dot', { timeout: 15_000 });
    // Glyph metrics are meaningless until the mono font has actually resolved.
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(400);
    const r = await page.evaluate(measureInPage);
    rows.push({ route, ...r });
    if (route === 'flow') {
      await page.screenshot({ path: path.join(outDir, 'u3-strip-flow.png'), clip: { x: 0, y: 0, width: 1440, height: 120 } });
    }
  }

  const good = rows.filter((r) => r.error === undefined);
  console.log(`\n  measured ${good.length}/${ROUTES.length} routes`);
  if (good.length > 0) {
    const f = good[0];
    console.log(`  label="${f.label}"  font=${f.font}`);
    console.log(
      `  line-height=${f.lineHeight.toFixed(2)}  font asc/desc=${f.fontAscent.toFixed(2)}/${f.fontDescent.toFixed(2)}` +
        `  ink asc/desc=${f.inkAscent.toFixed(2)}/${f.inkDescent.toFixed(2)}`,
    );
    console.log(`  TopBar .stat-dot: ${f.statW} x ${f.statH}   shadow=${f.statShadow}`);
    console.log(`  strip  .live .dot: ${f.dotW.toFixed(2)} x ${f.dotH.toFixed(2)}   shadow=${f.dotShadow}   class="${f.dotClass}"`);
  }

  console.log('\n  route         dot-lineBox   dot-inkCentre   baseline agree');
  for (const r of good) {
    console.log(
      `    ${r.route.padEnd(12)} ${(r.dotCentre - r.lineBoxCentre).toFixed(3).padStart(7)}` +
        `      ${(r.dotCentre - r.inkCentre).toFixed(3).padStart(7)}` +
        `        ${(r.baselineCanvas - r.baselineStrut).toFixed(3).padStart(7)}`,
    );
  }

  check(`every route rendered a strip dot (${good.length}/${ROUTES.length})`, good.length === ROUTES.length);

  const disagree = good.filter((r) => Math.abs(r.baselineCanvas - r.baselineStrut) > BASELINE_AGREE_PX);
  check(
    `the two baseline derivations agree within ${BASELINE_AGREE_PX}px, so the ink centre is trustworthy` +
      (disagree.length > 0
        ? `, disagreeing: ${disagree.map((r) => `${r.route}=${(r.baselineCanvas - r.baselineStrut).toFixed(2)}`).join(', ')}`
        : ''),
    disagree.length === 0 && good.length > 0,
  );

  // The operator's first request: "look the same as the one on the top".
  const wrongSize = good.filter((r) => `${r.dotW}px` !== r.statW || `${r.dotH}px` !== r.statH);
  check(
    `every strip dot is the TopBar size (${good[0]?.statW} x ${good[0]?.statH})` +
      (wrongSize.length > 0 ? `, wrong: ${wrongSize.map((r) => `${r.route}=${r.dotW}x${r.dotH}`).join(', ')}` : ''),
    wrongSize.length === 0 && good.length > 0,
  );
  const noRing = good.filter((r) => r.dotShadow === 'none' || r.dotShadow === '');
  check(
    'every strip dot carries the TopBar glow ring' +
      (noRing.length > 0 ? `, missing on: ${noRing.map((r) => r.route).join(', ')}` : ''),
    noRing.length === 0 && good.length > 0,
  );

  // The operator's second request: "aligned to the centre of the text not the bottom".
  const offCentre = good.filter((r) => Math.abs(r.dotCentre - r.inkCentre) > CENTRED_PX);
  check(
    `every strip dot sits on its label's OPTICAL centre (|dot - inkCentre| <= ${CENTRED_PX}px)` +
      (offCentre.length > 0
        ? `, off: ${offCentre.map((r) => `${r.route}=${(r.dotCentre - r.inkCentre).toFixed(2)}`).join(', ')}`
        : ''),
    offCentre.length === 0 && good.length > 0,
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
console.log('\nU3 HEADLESS OK: strip dot matches the TopBar token and sits on its label\'s optical centre; screenshot in .artifacts/');
