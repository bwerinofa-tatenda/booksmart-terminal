// Golden-frame fixture generator (§5 P4a golden gate, step 1).
//
// Runs the MOCKUP's own `genSeries("GC","5m")` + `levelsFor` (transcribed
// VERBATIM from docs/frontend-v2-mockup.html) in node, plus the mockup `draw()`
// geometry math (viewLive, y-range, px2y, the gutter collision-push, y-axis
// labels) at a FIXED chartwrap size, and writes both the injected
// series AND the expected geometry to src/test/fixtures/mockup-golden.json.
//
// The engine is an INDEPENDENT TS port of the same mockup; the headless gate
// asserts the engine's actual DOM/probe output matches these expected values —
// so divergence between the port and the mockup is caught.
//
// 2026-07-18 chart-view fixes: candles-fit y-range + off-range cull + price-chip
// band — deliberate divergence from the mockup draw(); operator order A/D
// supersedes the P4a verbatim-port pin. The geometry section below reimplements
// the NEW engine rules (not the mockup's) so the fixture pins the new behavior.
// The price-chip band of that set is retired by G5b: the last price is a canvas
// chip in the price-axis band now and is out of the DOM entirely.

import { mkdir, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

/* ---- fixed chartwrap geometry (the golden route forces these) ---- */
const W = 1384;
const H = 820;
const PAD_T = 18;
const PAD_B = 26;
const DECIMALS = 1;
/* 300s-aligned anchor (2024-01-01 00:00:00 UTC) so bars cross sessions. */
const ANCHOR = 1_704_067_200;
const TF_SEC = 300;

/* ---- mockup transcription (docs/frontend-v2-mockup.html <script>) ---- */
function mulberry32(a) {
  return function () {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const GC = { base: 4187.3, tick: 0.1, dec: 1, seed: 11 };
const TF = { n: 150, vol: 1.0, sec: 300 };

function genSeries() {
  const P = GC;
  const cfg = TF;
  const rnd = mulberry32(P.seed * 97 + '5m'.length * 13);
  const amp = P.base * 0.0009 * cfg.vol;
  let px = P.base - P.base * 0.004;
  const bars = [];
  let drift = 0;
  for (let i = 0; i < cfg.n; i++) {
    if (i % 28 === 0) drift = (rnd() - 0.42) * amp * 0.5;
    const o = px;
    const span = (rnd() * 0.9 + 0.25) * amp;
    const dir = rnd() < 0.5 ? -1 : 1;
    const c = o + drift + dir * span * (rnd() * 0.8);
    const h = Math.max(o, c) + rnd() * span * 0.5;
    const l = Math.min(o, c) - rnd() * span * 0.5;
    const v = Math.round(120 + rnd() * 900 + (Math.abs(c - o) / amp) * 700);
    bars.push({ o, h, l, c, v });
    px = c;
  }
  const off = P.base - bars[bars.length - 1].c;
  bars.forEach((b) => {
    b.o += off;
    b.h += off;
    b.l += off;
    b.c += off;
  });
  const lts = [];
  const r2 = mulberry32(P.seed * 31 + 5);
  for (let k = 0; k < 9; k++) {
    const i = Math.floor(r2() * (cfg.n - 8)) + 4;
    const b = bars[i];
    lts.push({ i, px: r2() < 0.5 ? b.h : b.l, side: r2() < 0.5 ? 'B' : 'S', size: Math.round(20 + r2() * 190) });
  }
  return { bars, lts };
}

function levelsFor(bars) {
  const hs = bars.map((b) => b.h);
  const ls = bars.map((b) => b.l);
  const hi = Math.max(...hs);
  const lo = Math.min(...ls);
  const rg = hi - lo;
  const P = GC;
  const q = (x) => +(lo + rg * x).toFixed(P.dec);
  return {
    kl: [
      { px: q(1.02), cls: 'res', d: 'PDH · NAKED' },
      { px: q(0.86), cls: 'res', d: 'VAH · VALUE EDGE' },
      { px: q(0.52), cls: 'sup', d: 'POC · CONFLUENCE +RESTING · BLK' },
      { px: q(0.3), cls: 'sup', d: 'VAL' },
      { px: q(0.06), cls: 'sup', d: 'PDL' },
      { px: q(1.12), cls: 'res', d: 'WEEKLY HIGH' },
    ],
    gex: [
      { px: q(1.2), cls: 'gex', d: 'CALL WALL · +2.1B' },
      { px: q(-0.06), cls: 'gex', d: 'PUT WALL · −1.4B' },
    ],
    zg: { px: q(0.22), cls: 'zg', d: 'ZERO-Γ' },
    cob: [
      { px: q(0.46), size: 640 },
      { px: q(0.965), size: 480 },
    ],
    lqm: [
      { px: q(0.52), side: 'stack', lab: '+640' },
      { px: q(0.86), side: 'pull', lab: '−280' },
    ],
  };
}

const fmt = (v) => v.toFixed(DECIMALS);

/* ---- main ---- */
const { bars: rawBars, lts } = genSeries();
const lvls = levelsFor(rawBars);

// MinuteBar shape with 300s-aligned times (identity under 5M aggregation).
const bars = rawBars.map((b, i) => ({
  time: ANCHOR + i * TF_SEC,
  open: b.o,
  high: b.h,
  low: b.l,
  close: b.c,
  volume: b.v,
  bidVolume: Math.round(b.v / 2),
  askVolume: b.v - Math.round(b.v / 2),
}));

const levels = { kl: lvls.kl, gex: lvls.gex, zg: lvls.zg, cob: lvls.cob, lqm: lvls.lqm, lts };

// viewLive (plan pin cnt = max(30, round(n*0.6)))
const n = bars.length;
const cnt = Math.max(30, Math.round(n * 0.6));
const off = Math.max(0, n - cnt);
const vb = bars.slice(off, off + cnt);

// y-range = visible candle extremes + 4% range pad per side (candles-fit; NO wall
// union) — mirrors engine axes.computeYRange.
const rawHi = Math.max(...vb.map((b) => b.high));
const rawLo = Math.min(...vb.map((b) => b.low));
const Y_PAD = (rawHi - rawLo) * 0.04;
const hi = rawHi + Y_PAD;
const lo = rawLo - Y_PAD;
const px2y = (v) => PAD_T + ((hi - v) / (hi - lo)) * (H - PAD_T - PAD_B);

// y-axis rows (the gutter redesign's GD3/GD11/GD12): the coarsest tick-legal step off
// the ruled ladder that still keeps a row 16 px tall, then every absolute multiple of it
// inside the range. Supersedes the six equal intervals, which named prices that cannot
// trade.
//
// Written out here rather than imported from `engine/axes.ts`, and F5 of
// docs/chart-gutter-redesign-g1-g4-review.md corrects what that buys. It is a verbatim
// re-typing of `rowStep`, down to the 1e-9 epsilon on the loop bounds, so it is NOT an
// independent implementation and this gate does NOT cross-check the formula: a wrong
// ladder or a wrong floor is wrong identically on both sides and the comparison passes.
// What it does check is the WIRING around the formula — that the engine reaches this
// step with the same range, the same plot height and the same tick size, and renders a
// label per rung. That is worth having and is what the diff will actually catch. Copy
// any change to `rowStep` across by hand; nothing enforces the two staying in step.
const ROW_MIN_PX = 16; // the default CHART TEXT step's floor
const PLOT_H = H - PAD_T - PAD_B;
const LADDER = [0.25, 0.5, 1, 2, 5, 10, 25];
const legal = LADDER.filter((v) => Math.abs(v / GC.tick - Math.round(v / GC.tick)) < 1e-6);
const rungs = [...new Set([GC.tick, ...legal])].sort((a, b) => a - b);
const need = (ROW_MIN_PX * (hi - lo)) / PLOT_H;
let step = rungs.find((v) => v >= need) ?? rungs[rungs.length - 1];
while (step < need) step *= 2;
const yLabels = [];
for (let k = Math.ceil(lo / step - 1e-9); k <= Math.floor(hi / step + 1e-9); k++) {
  yLabels.push(fmt(k * step));
}

// The right-hand band boundaries (GD1, plan section 3.1, transcribed from the layout
// study's grid template `cols: "1fr 105px 74px 90px 110px"` at gutter-contention.html:1310).
//
// Unlike the ladder above, this one IS independent of the engine, and it is written as
// constants for that reason. The golden route's width is fixed, so the ruled boundaries
// are fixed numbers; `engine/bands.ts` arrives at the same numbers by arithmetic, and if
// that arithmetic drifts these do not move with it. Re-typing its expressions here would
// buy nothing, which is exactly the trap F5 of the G1-G4 review found in the ladder.
//
// This fixture composes no `vpBand`, so `hasProfile` is false and the frame takes the
// NARROW arm even at 1384: the profile gets no column of its own, its two x's collapse
// onto the plot's right edge, and the chrome is the other three bands, 74 + 90 + 110.
// The guard is what keeps that premise from going quietly false, since a fixture that
// later composed a profile would need the wide table instead and nothing else would say so.
if (W !== 1384 || levels.vpBand != null) {
  throw new Error(`the band table is written for the narrow arm at W=1384, got W=${W}`);
}
const bandsExpected = {
  chrome: 274,
  plotW: 1110,
  profileX0: 1110,
  profileX1: 1110,
  axisX0: 1110,
  axisX1: 1184,
  restX0: 1184,
  restX1: 1274,
  labelX0: 1274,
  profileInline: true,
};

// gutter chips (kl + gex + zg): cull off-range [lo,hi] (mirrors the levelsOverlay
// inRange gate), then the ChartEngine.renderGutter §6 walk — 24px separation and the
// top/bottom overflow culls.
//
// COB used to be a fourth source here and is not one with G7: the resting size is drawn
// in the ruled band instead. Its blocks stay in `levels` above, because the fixture is
// the engine's INPUT as well as its expected output and the band still draws them.
//
// The 22px price-chip exclusion band that used to sit in this walk is gone with G5b of
// docs/chart-gutter-redesign-plan.md: the last price is drawn as a canvas chip inside the
// price-axis band now, so it no longer shares the label column and has nothing to push
// a level chip away from.
const inRange = (v) => v >= lo && v <= hi;
const items = [
  ...lvls.kl.map((l) => ({ px: l.px, cls: l.cls, d: l.d })),
  ...lvls.gex.map((l) => ({ px: l.px, cls: l.cls, d: l.d })),
  { px: lvls.zg.px, cls: lvls.zg.cls, d: lvls.zg.d },
]
  .filter((l) => inRange(l.px))
  .sort((a, b) => a.px - b.px);
const SEP = 24;
const botClamp = H - PAD_B - 10;
let lastY = 1e9;
const gutter = [];
for (const l of items) {
  const y = Math.min(Math.max(16, Math.min(botClamp, px2y(l.px))), lastY - SEP);
  if (y < 16 || y > botClamp) continue;
  lastY = y;
  gutter.push({ cls: l.cls, d: l.d, top: Math.round(y * 100) / 100 });
}

// session bands over the visible slice (4 HELLO sessions)
const SESSIONS = [
  { name: 'SYDNEY', start_utc: '21:00', end_utc: '00:00' },
  { name: 'ASIA', start_utc: '00:00', end_utc: '07:00' },
  { name: 'LONDON', start_utc: '07:00', end_utc: '13:00' },
  { name: 'NEW_YORK', start_utc: '13:00', end_utc: '21:00' },
];
function hm(x) {
  const [h, m] = x.split(':').map(Number);
  return h * 60 + m;
}
function sessionIndex(epoch) {
  const mod = Math.floor(((((epoch % 86400) + 86400) % 86400) / 60));
  for (let i = 0; i < SESSIONS.length; i++) {
    let s = hm(SESSIONS[i].start_utc);
    let e = hm(SESSIONS[i].end_utc);
    if (e === 0) e = 1440;
    if (s === e) continue;
    const inS = s < e ? mod >= s && mod < e : mod >= s || mod < e % 1440;
    if (inS) return i;
  }
  return -1;
}
let bandCount = 0;
let prev = -2;
for (const b of vb) {
  const idx = sessionIndex(b.time);
  if (idx === -1) {
    prev = -2;
    continue;
  }
  if (idx !== prev) bandCount++;
  prev = idx;
}

const fixture = {
  meta: { note: 'Generated by scripts/gen-golden-fixture.mjs — do not hand-edit.', product: 'GC' },
  W,
  H,
  decimals: DECIMALS,
  // The golden product is GC, so its tick is 0.1 and its row ladder drops 0.25. The
  // golden route has to set it or the axis renders on the unfiltered ladder and names
  // prices that cannot trade (G3 of docs/chart-gutter-redesign-plan.md).
  tickSize: GC.tick,
  sessions: SESSIONS,
  overlayFlags: { kl: true, cob: true, lt: true, gex: true, sess: true, pins: false, lqm: true },
  bars,
  levels,
  view: { off, cnt },
  expected: {
    candleCount: cnt,
    yLabels,
    gutter,
    sessionBandCount: bandCount,
    hi,
    lo,
    // G10 step 4. `yLabels` already depends on the step, but only through the rendered
    // strings at this product's one decimal: a step the engine rounded differently would
    // have to move a label by 0.05 before the comparison saw it. The step itself is the
    // thing GD3 rules, so it is pinned as a number.
    rowStep: step,
    bands: bandsExpected,
  },
};

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const outDir = path.join(root, 'src', 'test', 'fixtures');
await mkdir(outDir, { recursive: true });
await writeFile(path.join(outDir, 'mockup-golden.json'), JSON.stringify(fixture, null, 2) + '\n');
console.log(
  `golden fixture written: ${bars.length} bars, view ${off}/${cnt}, ${gutter.length} gutter chips, ${bandCount} session bands`,
);
