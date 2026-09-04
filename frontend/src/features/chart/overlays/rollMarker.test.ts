/**
 * D13: the roll marker, a vertical line at the epoch the confirmed contract
 * moved (`docs/gc-roll-volume-crossover-plan-2026-07-23.md`, phase 5).
 *
 * The epoch arrives on HELLO as `roll_epoch` and is the SERVER's, not this
 * browser's: the gate fires on a 21:15 UTC cron with nobody watching, so a
 * client-side "when did I see the contract change" would render almost never.
 *
 * What the guards below are really about is the anchor map. `tsToFracIndex`
 * never returns -1 and extrapolates past both ends, which is right for a moment
 * in time and means the culling has to be done here, against the plot bounds,
 * rather than read off a sentinel the way the pin overlays do.
 */

import { describe, expect, it } from 'vitest';
import { bands } from '../engine/bands';
import {
  defaultOverlayFlags,
  type BandEntry,
  type DrawContext,
  type MinuteBar,
} from '../engine/types';
import { makeRollMarkerOverlay } from './rollMarker';

const bar = (time: number): MinuteBar => ({
  time,
  open: 1,
  high: 1,
  low: 1,
  close: 1,
  volume: 0,
  bidVolume: 0,
  askVolume: 0,
});

/** Canvas-2d spy narrowed to what a vertical line + caption touches. */
function spyCtx() {
  const moves: { x: number; y: number }[] = [];
  const lines: { x: number; y: number }[] = [];
  const texts: { t: string; x: number; y: number }[] = [];
  const dashes: number[][] = [];
  let strokes = 0;
  const ctx = {
    save() {},
    restore() {},
    beginPath() {},
    moveTo(x: number, y: number) {
      moves.push({ x, y });
    },
    lineTo(x: number, y: number) {
      lines.push({ x, y });
    },
    stroke() {
      strokes += 1;
    },
    setLineDash(d: number[]) {
      dashes.push(d);
    },
    fillText(t: string, x: number, y: number) {
      texts.push({ t, x, y });
    },
    measureText: (t: string) => ({ width: t.length * 5 }),
    fillStyle: '',
    strokeStyle: '',
    lineWidth: 0,
    font: '',
    textAlign: '',
  };
  return {
    ctx: ctx as unknown as CanvasRenderingContext2D,
    moves,
    lines,
    texts,
    dashes,
    get strokes() {
      return strokes;
    },
  };
}

const W = 800;
const H = 400;
const PAD_T = 18;
const PAD_B = 26;

/** `i2x` is `i * 10` so a fractional index reads straight off the pixel.
 *
 *  `vb` is a parameter because WHERE the bars sit decides whether the null guard
 *  is testable at all; see the first guard below. */
function dc(
  ctx: CanvasRenderingContext2D,
  vb: MinuteBar[] = [bar(100), bar(200), bar(300)],
): DrawContext {
  return {
    ctx,
    W,
    H,
    gut: bands(W, false).chrome,
    bands: bands(W, false),
    padT: PAD_T,
    padB: PAD_B,
    FS: 9.5,
    hi: 3000,
    lo: 2000,
    px2y: (v) => v,
    i2x: (i) => i * 10,
    y2px: (y) => y,
    x2i: (px) => px / 10,
    vb,
    vo: 0,
    lastPx: 2500,
    lastTs: vb.length > 0 ? vb[vb.length - 1].time : 0,
    colors: {
      bg: '#000000',
      line: '#111111',
      ink: '#ffffff',
      mid: '#999999',
      low: '#555555',
      bull: '#00ff00',
      bear: '#ff0000',
      acc: '#ffaa00',
      bg3: '#222222',
      warn: '#cc8800',
    },
    decimals: 1,
    tickSize: 0.1,
    levels: null,
    ov: defaultOverlayFlags(),
    mix: (hex, a) => `rgba(${hex},${a})`,
    fmt: (v) => String(v),
    pushGutter: () => {},
    pushHit: () => {},
  };
}

describe('roll marker', () => {
  it('draws nothing before anything has rolled', () => {
    const spy = spyCtx();
    // The bars start AT epoch 0 on purpose, and that is the whole guard. Drop the
    // null check and `tsToFracIndex` still gets a value, because null coerces to 0
    // in its arithmetic; with the bars at 100/200/300 that extrapolates far left
    // and the plot-bound cull swallows it, so the assertions below pass either
    // way. Measured: the mutant survived until the window moved onto 0. Here a
    // coerced 0 maps to index 0 and x to 0, which is INSIDE the plot, so nothing
    // but the null check stops the line.
    makeRollMarkerOverlay(() => null).draw(
      dc(spy.ctx, [bar(0), bar(100), bar(200)]),
    );

    expect(spy.strokes).toBe(0);
    expect(spy.texts).toEqual([]);
  });

  it('draws one full-height line at the roll epoch', () => {
    const spy = spyCtx();
    // 250 sits halfway between the bars at 200 and 300, so the fractional index
    // is 1.5 and `i2x` puts it at 15. A whole-bar snap would land it at 10.
    makeRollMarkerOverlay(() => 250).draw(dc(spy.ctx));

    expect(spy.strokes).toBe(1);
    expect(spy.moves).toEqual([{ x: 15, y: PAD_T }]);
    expect(spy.lines).toEqual([{ x: 15, y: H - PAD_B }]);
  });

  it('names the line', () => {
    const spy = spyCtx();
    makeRollMarkerOverlay(() => 250).draw(dc(spy.ctx));

    // An unlabelled vertical line is not distinguishable from the Locate flash
    // or from a drawing the trader placed, and the whole point of the marker is
    // to explain a discontinuity in the tape.
    expect(spy.texts.map((t) => t.t)).toEqual(['ROLL']);
    expect(spy.texts[0].y).toBeLessThan(PAD_T + 20);
  });

  it('culls an epoch left of the loaded window', () => {
    const spy = spyCtx();
    // `tsToFracIndex` extrapolates rather than returning a sentinel, so 50 maps
    // to -0.5 and x to -5. Nothing rejects that but the plot bound here.
    makeRollMarkerOverlay(() => 50).draw(dc(spy.ctx));

    expect(spy.strokes).toBe(0);
    expect(spy.texts).toEqual([]);
  });

  it('culls an epoch right of the plot', () => {
    const spy = spyCtx();
    // The scrolled-back case: the roll is newer than anything in view. Drawing
    // it would paint the line over the price axis chrome.
    makeRollMarkerOverlay(() => 10_000).draw(dc(spy.ctx));

    expect(spy.strokes).toBe(0);
  });

  it('reads the epoch on every draw rather than capturing it', () => {
    const spy = spyCtx();
    let epoch: number | null = null;
    const overlay = makeRollMarkerOverlay(() => epoch);

    overlay.draw(dc(spy.ctx));
    epoch = 250;
    overlay.draw(dc(spy.ctx));

    // A roll arrives mid-session on a HELLO the client did not ask for, and the
    // overlay is registered once per controller, so a captured epoch would show
    // the marker only after a remount.
    expect(spy.strokes).toBe(1);
  });

  it('leaves the dash it set behind it', () => {
    const spy = spyCtx();
    makeRollMarkerOverlay(() => 250).draw(dc(spy.ctx));

    // The engine runs every registered overlay over ONE canvas in one pass, so
    // a dash left set is inherited by whatever draws next.
    expect(spy.dashes[spy.dashes.length - 1]).toEqual([]);
  });
});

/**
 * MH7d. The roll is the only VERTICAL band in the index, and it is the only one that
 * is a moment rather than a price: everything else the tier carries is an hline or a
 * block. What the card can say is bounded by what arrived, and only the epoch did.
 */
describe('roll marker band index (MH7d)', () => {
  const withBands = (epoch: number | null, vb?: MinuteBar[]) => {
    const spy = spyCtx();
    const pushed: BandEntry[] = [];
    const d = { ...dc(spy.ctx, vb), pushBand: (b: BandEntry) => pushed.push(b) };
    makeRollMarkerOverlay(() => epoch).draw(d);
    return { spy, pushed };
  };

  it('pushes one vertical band down the line it drew', () => {
    const { spy, pushed } = withBands(250);

    expect(pushed).toHaveLength(1);
    expect(pushed[0]).toMatchObject({
      x0: spy.moves[0].x,
      x1: spy.moves[0].x,
      y0: spy.moves[0].y,
      y1: spy.lines[0].y,
      axis: 'v',
      kind: 'roll',
    });
  });

  it('carries the epoch, which is the whole of what the card can say', () => {
    // `getEpoch` is the overlay's only input. Which contract the front month rolled
    // FROM is not on the wire, so a card naming the pair would be inventing it.
    const { pushed } = withBands(250);

    expect(pushed[0].mark).toEqual({ t: 250 });
  });

  it('pushes NOTHING before anything has rolled', () => {
    const { pushed } = withBands(null, [bar(0), bar(100), bar(200)]);

    expect(pushed).toEqual([]);
  });

  it('pushes NOTHING for an epoch the plot bound culled', () => {
    expect(withBands(50).pushed).toEqual([]);
    expect(withBands(10_000).pushed).toEqual([]);
  });
});
