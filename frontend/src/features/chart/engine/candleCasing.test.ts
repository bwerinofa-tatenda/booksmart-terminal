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
 * Both arms assert the PROPERTY and not the call sequence: that some ground
 * stroke encloses the body, and that some earlier, wider ground stroke covers
 * the wick. Batching the casings differently, or reordering them among
 * themselves, leaves both arms green; removing the casing is what fails them.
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

describe('candle casing (D555 option A)', () => {
  it('encloses every candle body in a ground-coloured outline', () => {
    const calls = drawCandles();
    const bodies = calls.filter(
      (c) => c.op === 'fillRect' && (c.style === BULL || c.style === BEAR),
    );
    // Fixture check, so a wrong bar count reads as a fixture fault and not as a
    // missing casing.
    expect(bodies).toHaveLength(BARS.length);

    const outlines = calls.filter((c) => c.op === 'strokeRect' && c.style === BG);
    for (const body of bodies) {
      const r = body.rect;
      expect(r).toBeDefined();
      if (!r) continue;
      // STRICTLY encloses: an outline stroked on the body's own rect straddles the
      // edge and eats half its line width off a doji, so the arm pins the outline
      // sitting outside the fill rather than merely existing.
      const cased = outlines.some((o) => {
        const s = o.rect;
        return (
          !!s
          && s.x < r.x
          && s.y < r.y
          && s.x + s.w > r.x + r.w
          && s.y + s.h > r.y + r.h
        );
      });
      expect(
        cased,
        `body x=${r.x} y=${r.y} w=${r.w} h=${r.h} has no enclosing ground outline`,
      ).toBe(true);
    }
  });

  it('cases each wick in a wider ground stroke beneath it', () => {
    const calls = drawCandles();
    const wicks = calls.filter(
      (c) => c.op === 'stroke' && (c.style === BULL || c.style === BEAR),
    );
    expect(wicks).toHaveLength(BARS.length);

    wicks.forEach((wick, i) => {
      const seg = wick.segs?.[0];
      expect(seg).toBeDefined();
      if (!seg) return;
      const at = calls.indexOf(wick);
      // Earlier in the pass, so it is UNDER the wick rather than over it, and wider,
      // so the ground shows either side. Any ground stroke covering the segment
      // satisfies this, batched with the other bars' casings or not.
      const cased = calls.some(
        (c, j) =>
          j < at
          && c.op === 'stroke'
          && c.style === BG
          && c.lineWidth > wick.lineWidth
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
    let bleeds = 0;
    let firstBleed = '';
    for (const o of outlines) {
      const s = o.rect;
      if (!s) continue;
      // The stroke is centred on the rect path, so it paints half a line width outside
      // it on every side. That half is the whole of the defect: at this pitch the rect
      // alone clears the neighbour and the painted band does not.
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
        bleeds += 1;
        if (!firstBleed) {
          firstBleed = `outline x=${s.x.toFixed(3)} w=${s.w.toFixed(3)} lineWidth=${o.lineWidth} over body x=${r.x.toFixed(3)} w=${r.w.toFixed(3)}`;
        }
      }
    }
    expect(
      bleeds,
      `${bleeds} ground outlines land in a foreign candle body at ${pitch.toFixed(3)} px pitch; first ${firstBleed}`,
    ).toBe(0);

    // The wick casings are the other half of the same threshold and they fail
    // differently: they cannot overwrite ink, since they are all drawn before it, but
    // once their painted bands touch each other they stop being a halo per candle and
    // become one continuous ground slab over the heatmap, which is the option D555
    // rejected as B. Merged casings are the observable form of that.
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
    expect(
      merges,
      `${merges} wick casings merge into their neighbour at ${pitch.toFixed(3)} px pitch`,
    ).toBe(0);
  });
});
