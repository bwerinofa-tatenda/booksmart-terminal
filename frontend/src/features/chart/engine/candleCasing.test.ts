/**
 * D555 option A: the candle layer is cased in the chart ground colour, so it
 * stays legible where the opaque heatmap draws behind it.
 *
 * The measurement that picked this device rather than one of the other three is
 * in D555. Candle ink against the chart ground runs 5.20:1 to 7.98:1; against
 * the thermal ramp it is under 3.0:1 at six of the seven stops, worst pair
 * 1.02:1. So the casing is not decoration, and it is not a contrast tweak
 * either: it puts a stroke of KNOWN contrast on the candle's own inner edge,
 * which is why it works whatever the ramp happens to be doing behind it.
 *
 * A new file rather than an arm in `ChartEngine.test.ts`, which a peer session
 * owns.
 *
 * The seam is `draw()` itself, because this pass is inline in the engine rather
 * than an extracted overlay module like `restingBand`. A recording 2D context on
 * the engine's own canvas is the narrowest honest place to read what it drew.
 * The global stub in `src/test/setup.ts` is what lets `draw()` run at all under
 * jsdom, since `getContext('2d')` is null without the `canvas` package and
 * `draw()` returns on that; and the stub is a no-op, so nothing in the suite read
 * `strokeStyle` or `strokeRect` geometry through `draw()` before this file. That
 * is narrower than what this docstring first claimed, which was that every line
 * after the guard could have been deleted with the suite still green. It could
 * not: `ChartEngine.test.ts` installs four recorders of its own, shadowing
 * `getContext` exactly as this file does, and asserts on the body fills, the
 * crosshair and the grid. What it never asserts on is a stroke's colour or a
 * stroked rectangle, and every one of its recorders has `strokeRect` as a no-op.
 *
 * The arms assert the PROPERTY and not the call sequence: that some ground stroke
 * encloses the body, and that some earlier, wider ground stroke covers the wick.
 * Batching the casings differently, or reordering them among themselves, leaves
 * them green; removing the casing is what fails them.
 *
 * One arm is the exception and reads the sequence on purpose, because there the
 * z-order IS the behaviour: the outline's top edge crosses the wick where it leaves
 * the body, so drawn before the coloured wick instead of after it, the band that
 * separates the two is painted over and the pass loses its stated purpose. The
 * shipped order and the reordering differ in what ends up on the canvas, so an arm
 * that could not tell them apart would be missing a defect rather than tolerating a
 * refactor.
 */

import { afterEach, describe, expect, it } from 'vitest';
import { ChartEngine } from './ChartEngine';
import type { MinuteBar } from './types';
import type { RafLike } from './scheduler';

const noopRaf: RafLike = { request: () => 1, cancel: () => undefined };

const W = 800;
const H = 400;
const TF = 60;
const T0 = 1_704_067_200;

/** Distinct from each other and from every other token this pass reads, so a
 *  filter on one of them cannot pick up an unrelated overlay's rect. */
const BG = '#0b0e13';
const BULL = '#11ff22';
const BEAR = '#ff1133';

interface Seg {
  x0: number;
  y0: number;
  x1: number;
  y1: number;
}

interface DrawCall {
  op: 'fillRect' | 'strokeRect' | 'stroke';
  /** `fillStyle` for a fill, `strokeStyle` for a stroke, snapshotted at the call. */
  style: string;
  lineWidth: number;
  rect?: { x: number; y: number; w: number; h: number };
  segs?: Seg[];
}

/**
 * A recording 2D context. Only the members this draw pass calls are implemented,
 * for the reason `restingBand.test.ts` gives about its own fake: the rest of the
 * interface is surface this pass never touches, and transcribing it would have to
 * be redone whenever an unrelated overlay gains a call.
 *
 * A class rather than an object literal because the members read their own
 * mutable style fields, which in a literal is a circular inference TS refuses.
 */
class Recorder {
  fillStyle = '';
  strokeStyle = '';
  lineWidth = 1;
  font = '';
  textAlign = '';
  textBaseline = '';
  globalAlpha = 1;
  letterSpacing = '';
  readonly calls: DrawCall[] = [];
  private segs: Seg[] = [];
  private cx = 0;
  private cy = 0;

  setTransform(): void {}
  clearRect(): void {}
  closePath(): void {}
  save(): void {}
  restore(): void {}
  translate(): void {}
  scale(): void {}
  setLineDash(): void {}
  fill(): void {}
  arc(): void {}
  rect(): void {}
  roundRect(): void {}
  fillText(): void {}

  measureText(): { width: number } {
    return { width: 10 };
  }

  createLinearGradient(): { addColorStop: () => void } {
    return { addColorStop: () => undefined };
  }

  beginPath(): void {
    this.segs = [];
  }

  moveTo(x: number, y: number): void {
    this.cx = x;
    this.cy = y;
  }

  lineTo(x: number, y: number): void {
    this.segs.push({ x0: this.cx, y0: this.cy, x1: x, y1: y });
    this.cx = x;
    this.cy = y;
  }

  stroke(): void {
    this.calls.push({
      op: 'stroke',
      style: this.strokeStyle,
      lineWidth: this.lineWidth,
      segs: this.segs.slice(),
    });
  }

  fillRect(x: number, y: number, w: number, h: number): void {
    this.calls.push({
      op: 'fillRect',
      style: this.fillStyle,
      lineWidth: this.lineWidth,
      rect: { x, y, w, h },
    });
  }

  strokeRect(x: number, y: number, w: number, h: number): void {
    this.calls.push({
      op: 'strokeRect',
      style: this.strokeStyle,
      lineWidth: this.lineWidth,
      rect: { x, y, w, h },
    });
  }
}

const bar = (
  time: number,
  open: number,
  high: number,
  low: number,
  close: number,
): MinuteBar => ({
  time,
  open,
  high,
  low,
  close,
  volume: 0,
  bidVolume: 0,
  askVolume: 0,
});

/** One rising, one falling, one doji whose body clamps to 1.2 px, one rising.
 *  The doji is the arm that matters for where the outline sits: a 1 px stroke on
 *  the body's own rect would consume most of a 1.2 px body. */
const BARS: MinuteBar[] = [
  bar(T0, 100, 108, 98, 105),
  bar(T0 + TF, 105, 106, 99, 101),
  bar(T0 + 2 * TF, 101, 103, 100, 101),
  bar(T0 + 3 * TF, 101, 105, 100, 104),
];

/**
 * A dense view, where the slot pitch falls under 3 px. That is the regime the
 * phase review measured pass 3 failing in: the outline rect is `bw + 1` wide and
 * the stroke paints half a line width outside it either side, so the painted band
 * spans `bw + 2` while the slot it sits in is narrower, and because every outline
 * is drawn AFTER every fill it lands in the neighbour's ink rather than its own
 * bar's margin. Review measurement on a 1110 px plot: pitch 1.25 at the 1M
 * timeframe's own opening view, 58.2% of candle ink surviving, and 12.8% at the
 * seven-day fit-all.
 *
 * 400 bars over this 526 px plot is a pitch near 1.24, so it reproduces the 1M
 * case rather than an invented extreme. Every body is deliberately the SAME rect,
 * open and close swapped so both colours appear: that fixes the vertical overlap
 * and leaves the arm reading the x axis, which is where the defect is.
 */
const flat = (i: number): MinuteBar =>
  i % 2 === 0
    ? bar(T0 + i * TF, 100, 102, 99, 101)
    : bar(T0 + i * TF, 101, 102, 99, 100);

const DENSE: MinuteBar[] = Array.from({ length: 400 }, (_, i) => flat(i));

/**
 * 170 bars is a pitch near 2.92, just inside the threshold. A fixture only at the
 * extreme cannot tell a correct threshold from a loose one: at 1.24 px a gate of
 * `>= 2` is off as well, so it would pass one. This is the arm that pins WHERE the
 * casing has to stop, and 2.92 is where the painted band first exceeds its slot.
 */
const NEAR: MinuteBar[] = Array.from({ length: 170 }, (_, i) => flat(i));

/**
 * 155 bars is a pitch near 3.21, the tightest pitch at which the device still fits:
 * above the 3 px threshold, and below the 3.226 px where `bw` stops flooring at 2 and
 * starts tracking the slot, so it is the narrowest slot the floored width has to sit
 * in. The two rows above bracket the threshold from BELOW only, and a threshold
 * tightened from 3 px to 4 px passes both of them, because nothing there requires the
 * casing to be ON anywhere. This is the fixture that closes that.
 */
const TIGHT: MinuteBar[] = Array.from({ length: 155 }, (_, i) => flat(i));

let live: ChartEngine | null = null;

afterEach(() => {
  live?.destroy();
  live = null;
  document.body.innerHTML = '';
  for (const name of ['--bg0', '--bull', '--bear']) {
    document.documentElement.style.removeProperty(name);
  }
});

/** Draw `bars` as candles and return what the context recorded. */
function drawCandles(bars: MinuteBar[] = BARS): DrawCall[] {
  document.documentElement.style.setProperty('--bg0', BG);
  document.documentElement.style.setProperty('--bull', BULL);
  document.documentElement.style.setProperty('--bear', BEAR);

  const canvas = document.createElement('canvas');
  const wrap = document.createElement('div');
  const gutter = document.createElement('div');
  Object.defineProperty(wrap, 'clientWidth', { value: W, configurable: true });
  Object.defineProperty(wrap, 'clientHeight', { value: H, configurable: true });
  document.body.append(wrap, canvas, gutter);

  const rec = new Recorder();
  // Shadows the prototype stub `src/test/setup.ts` installs, for this canvas only,
  // so no other test's context changes.
  canvas.getContext = ((id: string) =>
    id === '2d' ? rec : null) as typeof canvas.getContext;

  const engine = new ChartEngine({ canvas, wrap, gutter, raf: noopRaf });
  live = engine;
  engine.setSeeded(true);
  engine.setChartType('candles');
  engine.setBars(bars);
  engine.draw();
  return rec.calls;
}

/**
 * The three predicates below all read the PAINTED BAND rather than the rect the call
 * carries, and that distinction is the whole of their sensitivity. A stroke is centred
 * on its path, so it paints half a line width outside the rect on every side and half
 * inside. An arm reading the rect alone is therefore blind to the line width: it passes
 * a 3 px outline that has swallowed the interior of a doji whose body clamps to 1.2 px,
 * and it passes a neighbour bleed at a 2.5 to 3.0 px pitch, where the rect clears the
 * next bar and the band does not.
 */

/**
 * Tangency is the intended result rather than a coincidence, since the outline is offset
 * outward by exactly half its own line width, so `encloses` compares with a tolerance.
 * `(y1 - 0.5) + (h + 1) - 0.5` and `y1 + h` are the same number and not the same double,
 * and an arm that fails on that is pinning how the arithmetic associates instead of where
 * the ink goes. Every mutant these arms exist to kill is out by 0.45 px or more.
 */
const EPS = 1e-9;

/** Whether `outline`'s painted band encloses `body`'s fill without overlapping it. */
function encloses(outline: DrawCall, body: DrawCall): boolean {
  const s = outline.rect;
  const r = body.rect;
  if (!s || !r) return false;
  const pad = outline.lineWidth / 2;
  return (
    s.x + pad <= r.x + EPS
    && s.y + pad <= r.y + EPS
    && s.x + s.w - pad >= r.x + r.w - EPS
    && s.y + s.h - pad >= r.y + r.h - EPS
  );
}

/** Ground outlines whose band lands in a candle body that is not their own. */
function countBleeds(
  outlines: DrawCall[],
  bodies: DrawCall[],
): { count: number; first: string } {
  let count = 0;
  let first = '';
  for (const o of outlines) {
    const s = o.rect;
    if (!s) continue;
    const pad = o.lineWidth / 2;
    const own = s.x + s.w / 2;
    for (const body of bodies) {
      const r = body.rect;
      if (!r) continue;
      if (Math.abs(r.x + r.w / 2 - own) < 1e-6) continue;
      const hit =
        s.x - pad < r.x + r.w
        && s.x + s.w + pad > r.x
        && s.y - pad < r.y + r.h
        && s.y + s.h + pad > r.y;
      if (!hit) continue;
      count += 1;
      if (!first) {
        first = `outline x=${s.x.toFixed(3)} w=${s.w.toFixed(3)} lineWidth=${o.lineWidth} over body x=${r.x.toFixed(3)} w=${r.w.toFixed(3)}`;
      }
    }
  }
  return { count, first };
}

/**
 * Neighbouring wick casings whose painted bands touch. They cannot overwrite ink, being
 * drawn before all of it, so this is the other failure the same threshold prevents: once
 * the bands meet, the halos stop being one per candle and become a continuous ground slab
 * over the heatmap, which is the device D555 measured and rejected as option B.
 */
function countMerges(calls: DrawCall[]): number {
  const halos: { x: number; pad: number }[] = [];
  for (const c of calls) {
    if (c.op !== 'stroke' || c.style !== BG) continue;
    for (const s of c.segs ?? []) {
      if (s.x0 !== s.x1) continue;
      halos.push({ x: s.x0, pad: c.lineWidth / 2 });
    }
  }
  let merges = 0;
  for (let a = 1; a < halos.length; a += 1) {
    const l = halos[a - 1];
    const r = halos[a];
    if (Math.abs(r.x - l.x) < 1e-6) continue;
    if (Math.abs(r.x - l.x) < l.pad + r.pad) merges += 1;
  }
  return merges;
}

describe('candle casing (D555 option A)', () => {
  it('encloses every candle body in a ground-coloured outline', () => {
    const calls = drawCandles();
    const bodies = calls.filter(
      (c) => c.op === 'fillRect' && (c.style === BULL || c.style === BEAR),
    );
    // Fixture check, so a wrong bar count reads as a fixture fault and not as a
    // missing casing.
    expect(bodies).toHaveLength(BARS.length);

    // BARS[2] opens and closes at the same price, so its body is the 1.2 px clamp and
    // not the 0 px the prices give. That clamp is what the outline's outward offset
    // exists for, and it is the case where an outline stroked on the body's own rect
    // consumes most of the candle, so the arm that pins the offset has to pin the
    // height it is measured against as well.
    const doji = bodies[2].rect;
    expect(doji).toBeDefined();
    expect(doji?.h, `the doji body is ${doji?.h} px, not the 1.2 px clamp`).toBe(1.2);

    const outlines = calls.filter((c) => c.op === 'strokeRect' && c.style === BG);
    for (const body of bodies) {
      const r = body.rect;
      expect(r).toBeDefined();
      if (!r) continue;
      const cased = outlines.some((o) => encloses(o, body));
      expect(
        cased,
        `body x=${r.x} y=${r.y} w=${r.w} h=${r.h} has no ground outline whose painted band clears it`,
      ).toBe(true);
    }
  });

  it('cases each wick in a wider ground stroke beneath it', () => {
    const calls = drawCandles();
    const wicks = calls.filter(
      (c) => c.op === 'stroke' && (c.style === BULL || c.style === BEAR),
    );
    expect(wicks).toHaveLength(BARS.length);

    // One batched path for the pane, carrying the wicks and NOTHING else. The pass opens
    // its own path, and without that it inherits whatever subpaths the axis-tick loop and
    // the four pre-price overlay calls left behind and strokes them in ground at 3 px,
    // which puts a 3 px ground line across the plot rather than a halo on a candle.
    const halos = calls.filter((c) => c.op === 'stroke' && c.style === BG);
    expect(halos).toHaveLength(1);
    expect(
      halos[0].segs,
      `the batched wick casing carries ${halos[0].segs?.length} segments for ${BARS.length} bars, so it is stroking paths that are not wicks`,
    ).toHaveLength(BARS.length);

    wicks.forEach((wick, i) => {
      const seg = wick.segs?.[0];
      expect(seg).toBeDefined();
      if (!seg) return;
      const at = calls.indexOf(wick);
      // Earlier in the pass, so it is UNDER the wick rather than over it, and wide enough
      // to show a full pixel of ground on EACH side of it, which is two more than the
      // wick and not merely more: a casing one pixel wider leaves half a pixel a side,
      // which antialiases into the ramp behind it and cases nothing. Any ground stroke
      // covering the segment satisfies this, batched with the other bars' casings or not.
      const cased = calls.some(
        (c, j) =>
          j < at
          && c.op === 'stroke'
          && c.style === BG
          && c.lineWidth >= wick.lineWidth + 2
          && (c.segs ?? []).some(
            (s) =>
              s.x0 === seg.x0
              && s.x1 === seg.x1
              && Math.min(s.y0, s.y1) <= Math.min(seg.y0, seg.y1)
              && Math.max(s.y0, s.y1) >= Math.max(seg.y0, seg.y1),
          ),
      );
      expect(cased, `wick ${i} at x=${seg.x0} is not cased`).toBe(true);
    });
  });

  it('sandwiches the coloured ink between the halo and the outlines', () => {
    const calls = drawCandles();
    const inkAt: number[] = [];
    const haloAt: number[] = [];
    const outlineAt: number[] = [];
    calls.forEach((c, i) => {
      const coloured = c.style === BULL || c.style === BEAR;
      if (coloured && (c.op === 'fillRect' || c.op === 'stroke')) inkAt.push(i);
      else if (c.style === BG && c.op === 'stroke') haloAt.push(i);
      else if (c.style === BG && c.op === 'strokeRect') outlineAt.push(i);
    });
    // One wick and one body per bar, one batched halo, one outline per bar. A fixture
    // check, so a pass that stopped drawing something fails here rather than making the
    // ordering vacuously true over an empty list.
    expect(inkAt).toHaveLength(2 * BARS.length);
    expect(haloAt).toHaveLength(1);
    expect(outlineAt).toHaveLength(BARS.length);

    expect(
      Math.max(...haloAt),
      `the wick casing is at call ${Math.max(...haloAt)}, inside the coloured ink that runs ${Math.min(...inkAt)} to ${Math.max(...inkAt)}`,
    ).toBeLessThan(Math.min(...inkAt));

    // The outlines have to be last, and the reordering is observable rather than a
    // preference. Pass 3's top edge is centred on `y1 - 0.5`, so it paints the row
    // `[y1 - 1, y1]` across `x` from `X - bw/2 - 1` to `X + bw/2 + 1`, which contains the
    // bar's centre for every `bw >= 2`: it therefore crosses the WICK exactly where the
    // wick leaves the body, and that 1 px ground band is the pass's stated purpose. Run
    // before the coloured wick, the wick paints over the band and it is gone.
    expect(
      Math.min(...outlineAt),
      `the first body outline is at call ${Math.min(...outlineAt)}, inside the coloured ink that runs ${Math.min(...inkAt)} to ${Math.max(...inkAt)}`,
    ).toBeGreaterThan(Math.max(...inkAt));
  });

  it('still cases every candle at the tightest pitch that fits', () => {
    const calls = drawCandles(TIGHT);
    const bodies = calls.filter(
      (c) => c.op === 'fillRect' && (c.style === BULL || c.style === BEAR),
    );
    expect(bodies).toHaveLength(TIGHT.length);

    // Measured off what was drawn, as the dense rows are, and bracketed on BOTH sides
    // here: above 3 px the casing must be on, and below 3.226 px `bw` is still floored at
    // 2, so this is the narrowest slot the floored width has to fit into. A view change
    // that moved the pitch out of that window would leave the row passing at a pitch
    // where the device is not under any pressure, so it fails as a fixture fault instead.
    const first = bodies[0].rect;
    const second = bodies[1].rect;
    expect(first).toBeDefined();
    expect(second).toBeDefined();
    if (!first || !second) return;
    const pitch = second.x - first.x;
    expect(pitch).toBeGreaterThan(3.0);
    expect(pitch).toBeLessThan(3.226);

    const outlines = calls.filter((c) => c.op === 'strokeRect' && c.style === BG);
    let uncased = 0;
    let firstUncased = '';
    for (const body of bodies) {
      if (outlines.some((o) => encloses(o, body))) continue;
      uncased += 1;
      const r = body.rect;
      if (!firstUncased && r) {
        firstUncased = `body x=${r.x.toFixed(3)} w=${r.w.toFixed(3)}`;
      }
    }
    expect(
      uncased,
      `${uncased} of ${bodies.length} bodies are uncased at ${pitch.toFixed(3)} px pitch, where the casing fits; first ${firstUncased}`,
    ).toBe(0);

    // And it does fit, on both of the failures the threshold exists to prevent, so this
    // one pitch pins the number from above and below at once.
    const bleed = countBleeds(outlines, bodies);
    expect(
      bleed.count,
      `${bleed.count} ground outlines land in a foreign candle body at ${pitch.toFixed(3)} px pitch; first ${bleed.first}`,
    ).toBe(0);
    const merges = countMerges(calls);
    expect(
      merges,
      `${merges} wick casings merge into their neighbour at ${pitch.toFixed(3)} px pitch`,
    ).toBe(0);
  });

  it.each([
    ['the 1M opening view', DENSE, 1.0, 1.5],
    ['just inside the threshold', NEAR, 2.5, 3.0],
  ])('keeps ground casing out of neighbouring ink at %s', (_name, bars, loPitch, hiPitch) => {
    const calls = drawCandles(bars);
    const bodies = calls.filter(
      (c) => c.op === 'fillRect' && (c.style === BULL || c.style === BEAR),
    );
    const wicks = calls.filter(
      (c) => c.op === 'stroke' && (c.style === BULL || c.style === BEAR),
    );
    // The candles themselves are unaffected by the gate: this arm is about where the
    // GROUND ink goes, so a pass that stopped drawing bars would be a different fault
    // and has to fail here rather than read as compliance.
    expect(bodies).toHaveLength(bars.length);
    expect(wicks).toHaveLength(bars.length);

    // Fixture check, measured off what was DRAWN rather than recomputed from the view
    // math: each row is only in the regime it names while the pitch stays in its band,
    // so a change to `rightEdgePad`, the chrome, or the fit-all rule fails here as a
    // fixture fault instead of leaving the arm passing on an untested pitch.
    const first = bodies[0].rect;
    const second = bodies[1].rect;
    expect(first).toBeDefined();
    expect(second).toBeDefined();
    if (!first || !second) return;
    const pitch = second.x - first.x;
    expect(pitch).toBeGreaterThan(loPitch);
    expect(pitch).toBeLessThan(hiPitch);

    // Nothing here asserts that a casing EXISTS, deliberately. Arms 1 and 2 pin the
    // casing at a pitch where it fits; these two pin that ground ink never lands
    // anywhere but its own bar's margin, and drawing no casing satisfies that. Where
    // the device cannot work, not running it is the correct outcome.
    const outlines = calls.filter((c) => c.op === 'strokeRect' && c.style === BG);
    const bleed = countBleeds(outlines, bodies);
    expect(
      bleed.count,
      `${bleed.count} ground outlines land in a foreign candle body at ${pitch.toFixed(3)} px pitch; first ${bleed.first}`,
    ).toBe(0);

    const merges = countMerges(calls);
    expect(
      merges,
      `${merges} wick casings merge into their neighbour at ${pitch.toFixed(3)} px pitch`,
    ).toBe(0);
  });
});
