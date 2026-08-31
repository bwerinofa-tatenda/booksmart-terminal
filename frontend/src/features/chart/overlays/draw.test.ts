import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import {
  defaultOverlayFlags,
  type ChartTokens,
  type DrawContext,
  type MinuteBar,
  type OverlayFlags,
} from '../engine/types';
import { makeLargeTradesOverlay, type LargeTradesState } from './largeTrades';
import { PROFILE_W, bands } from '../engine/bands';
import { drawLevelLines } from '../engine/levelsOverlay';
import { drawProfileBand, drawProfileTags } from '../engine/profileBand';
import type { BandEntry, GutterItem, LevelLine, LevelsData, MarkHit } from '../engine/types';
import { MAX_BAR, drawRestingBand } from '../engine/restingBand';
import { BIAS_H, BIAS_W, NEWS_H, NEWS_W, makePinsOverlay } from './pins';
import { circumradius, hitRadius, pickHit } from './hitIndex';
import { setHoveredMark } from '../hoveredMark';
import type { BiasPinLive, NewsPinLive } from './data';
import type { LargeTradesGear, PinsGear } from '../../../store/overlaySettings';

/**
 * Council minor 9. `hitIndex.ts` states the capsule's and the tablet's circumradius as a
 * ratio built from their pixel dimensions, and it cannot import those: `pins.ts` imports
 * IT, and the file is deliberately generic over the wire types. So the same four numbers
 * are written down twice, and re-proportioning a mark leaves the picker covering the
 * shape it used to be, which is a hit area that no longer matches any drawn pixel.
 */
describe('the band marks and the hit index agree on their proportions', () => {
  // The half-height is what every push passes as `r`, so the circumradius has to reach
  // the far corner from there: half a width across and half a height up.
  it('reaches the capsule corner from the half-height it is pushed at', () => {
    expect(circumradius('capsule', BIAS_H / 2)).toBeCloseTo(Math.hypot(BIAS_W / 2, BIAS_H / 2), 12);
  });

  it('reaches the tablet corner from the half-height it is pushed at', () => {
    expect(circumradius('tablet', NEWS_H / 2)).toBeCloseTo(Math.hypot(NEWS_W / 2, NEWS_H / 2), 12);
  });
});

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

/** Minimal canvas-2d spy capturing the calls the overlays make. */
function spyCtx() {
  const arcs: number[] = [];
  const texts: string[] = [];
  const textStyles: string[] = [];
  const textAt: { x: number; y: number }[] = [];
  const moves: { x: number; y: number }[] = [];
  // alpha captured at each fill() — the only way to see the D75 invalidated dim.
  const fillAlphas: number[] = [];
  // ...and the style at each fill, which is how "no accent, ever" is assertable.
  const fillStyles: string[] = [];
  const alphaStack: number[] = [];
  // The clip rect's own numbers, which is the only place the conviction a capsule was
  // drawn AT survives: the height IS the score. `rects` stays a count for the arms that
  // only ask whether one was drawn.
  type Rect = { x: number; y: number; w: number; h: number };
  const rectArgs: Rect[] = [];
  let rects = 0;
  // F3. The clip a fill was subject to, and the save depth. `clip() {}` with no stack
  // made every `restore()` closing one unfalsifiable: deleting it changed nothing
  // recorded here while on a real canvas the clip stays live for the rest of the frame.
  // Modelled as replacement rather than intersection, which is enough to see a leak and
  // less than a real context does.
  // budget: F3, and the model is only honest if the departure from the real thing is stated.
  const fillClips: (Rect | null)[] = [];
  // F5. The same record for the outline, because a clip that catches only the fill leaves
  // a full-height 1px outline standing where the shape was meant to end.
  const strokeClips: (Rect | null)[] = [];
  const clipStack: (Rect | null)[] = [];
  let clipRect: Rect | null = null;
  let depth = 0;
  // L4. A stroked path with its own segment and dash, which is what separates the tether
  // from the capsule outline drawn at the same x. The dash rides save/restore the way a
  // real context does, so an arm can pin that the tether does not dot everything after it.
  type Pt = { x: number; y: number };
  // F7. `alpha` rides along for the same reason `fillAlphas` exists: a stroke inside a
  // dimmed region carries the colour it asked for and lands at the product of the two.
  const strokes: {
    dash: number[];
    from: Pt;
    to: Pt;
    stroke: string;
    width: number;
    alpha: number;
  }[] = [];
  const dashStack: number[][] = [];
  const strokeStack: string[] = [];
  // F4. Same class as `strokeStyle` above and missed with it, which left the width
  // restated after a restore unpinned: nothing stacked it and no stroke recorded it.
  const widthStack: number[] = [];
  let dash: number[] = [];
  let from: Pt = { x: NaN, y: NaN };
  let to: Pt = { x: NaN, y: NaN };
  const ctx = {
    beginPath() {},
    save() {
      alphaStack.push((this as { globalAlpha?: number }).globalAlpha ?? 1);
      dashStack.push(dash);
      strokeStack.push((this as { strokeStyle?: string }).strokeStyle ?? '');
      widthStack.push((this as { lineWidth?: number }).lineWidth ?? 1);
      clipStack.push(clipRect);
      depth += 1;
    },
    restore() {
      (this as { globalAlpha: number }).globalAlpha = alphaStack.pop() ?? 1;
      dash = dashStack.pop() ?? [];
      // Restored like the real thing, or a colour set inside a save and read after one
      // looks right here and is gone on the canvas.
      (this as { strokeStyle: string }).strokeStyle = strokeStack.pop() ?? '';
      (this as { lineWidth: number }).lineWidth = widthStack.pop() ?? 1;
      clipRect = clipStack.pop() ?? null;
      depth -= 1;
    },
    arc(_x: number, _y: number, r: number) {
      arcs.push(r);
    },
    rect(x: number, y: number, w: number, h: number) {
      rectArgs.push({ x, y, w, h });
      rects += 1;
    },
    moveTo(x: number, y: number) {
      moves.push({ x, y });
      from = { x, y };
    },
    lineTo(x: number, y: number) {
      to = { x, y };
    },
    setLineDash(d: number[]) {
      dash = d;
    },
    closePath() {},
    fill() {
      fillAlphas.push((this as { globalAlpha?: number }).globalAlpha ?? 1);
      fillStyles.push((this as { fillStyle?: string }).fillStyle ?? '');
      fillClips.push(clipRect);
    },
    clip() {
      clipRect = rectArgs[rectArgs.length - 1] ?? null;
    },
    stroke() {
      strokeClips.push(clipRect);
      strokes.push({
        dash: [...dash],
        from,
        to,
        stroke: (this as { strokeStyle?: string }).strokeStyle ?? '',
        width: (this as { lineWidth?: number }).lineWidth ?? 1,
        alpha: (this as { globalAlpha?: number }).globalAlpha ?? 1,
      });
    },
    fillText(t: string, x: number, y: number) {
      texts.push(t);
      // The style a glyph was painted in, and where. `fillStyles` cannot answer for the
      // first, because `fillText` is not `fill()`, and the news tablet knocks its glyph
      // out in the background colour, which is a colour and not a shape.
      textStyles.push((this as { fillStyle?: string }).fillStyle ?? '');
      textAt.push({ x, y });
    },
    fillStyle: '',
    strokeStyle: '',
    // 1, which is the real context's default. 0 would let a width the code restates
    // after a restore go unnoticed, because the restored value would differ from 1 too.
    lineWidth: 1,
    globalAlpha: 1,
    font: '',
    textAlign: '',
  };
  return {
    ctx: ctx as unknown as CanvasRenderingContext2D,
    arcs,
    texts,
    textStyles,
    textAt,
    moves,
    fillAlphas,
    fillStyles,
    rectArgs,
    strokes,
    fillClips,
    strokeClips,
    get alpha() {
      return ctx.globalAlpha;
    },
    get depth() {
      return depth;
    },
    get rects() {
      return rects;
    },
  };
}

function dc(
  ctx: CanvasRenderingContext2D,
  ov: Partial<OverlayFlags>,
  colorOverrides: Partial<ChartTokens> = {},
  over: Partial<DrawContext> = {},
): DrawContext {
  return {
    ctx,
    W: 800,
    H: 400,
    gut: bands(800, false).chrome,
    bands: bands(800, false),
    padT: 18,
    padB: 26,
    FS: 9.5,
    hi: 3000,
    lo: 2000,
    px2y: (v) => v,
    i2x: (i) => i * 10,
    y2px: (y) => y,
    x2i: (px) => px / 10,
    vb: [bar(100), bar(200), bar(300)],
    vo: 0,
    lastPx: 2500,
    lastTs: 300,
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
      ...colorOverrides,
    },
    decimals: 1,
    levels: null,
    ov: { ...defaultOverlayFlags(), ...ov },
    mix: (hex, a) => `rgba(${hex},${a})`,
    fmt: (v) => String(v),
    pushGutter: () => {},
    pushHit: () => {},
    ...over,
  };
}

const ltGear = (over: Partial<LargeTradesGear> = {}): LargeTradesGear => ({
  minPrintSize: 0,
  sizeMode: 'relative',
  staticPx: 8,
  ftBadges: true,
  ...over,
});

/**
 * Production registers this overlay TWICE — `base` under the pins, `ft` over them
 * (D77) — so no single layer is what the operator looks at. Draw both into one spy,
 * in engine registration order, and assert the composite.
 */
function drawLt(
  state: LargeTradesState,
  ov: Partial<OverlayFlags>,
  colorOverrides: Partial<ChartTokens> = {},
  s = spyCtx(),
) {
  const get = () => state;
  makeLargeTradesOverlay(get, 'base').draw(dc(s.ctx, ov, colorOverrides));
  makeLargeTradesOverlay(get, 'ft').draw(dc(s.ctx, ov, colorOverrides));
  return s;
}

describe('largeTrades overlay (D10)', () => {
  it('respects the master toggle (ov.lt=false → no draw)', () => {
    const s = drawLt(
      {
        marks: [{ ts: 150, tradeId: 'a', price: 2650, volume: 100, side: 'B', threshold: 10 }],
        ftIds: new Set(),
        gear: ltGear(),
      },
      { lt: false },
    );
    expect(s.arcs).toHaveLength(0);
  });

  it('sizes bubbles relative-in-view (maxSameKindInView) + labels ≥3×threshold', () => {
    const s = drawLt(
      {
        marks: [
          { ts: 150, tradeId: 'a', price: 2650, volume: 100, side: 'B', threshold: 10 },
          { ts: 250, tradeId: 'b', price: 2651, volume: 25, side: 'S', threshold: 10 },
        ],
        ftIds: new Set(),
        gear: ltGear(),
      },
      { lt: true },
    );
    const radii = [...s.arcs].sort((x, y) => x - y);
    expect(radii[0]).toBeCloseTo(11, 5); // 22·sqrt(25/100)
    expect(radii[1]).toBe(22); // 22·sqrt(100/100)
    expect(s.texts).toContain('100'); // volume 100 ≥ 3×10 → size label
  });

  it('never labels a D383 tape row, whatever its volume', () => {
    // A tape row is minted with `threshold: Infinity`, by `hydrate.ts` applyTrades and by
    // the live TRADE parse, and that is not a placeholder: the row cleared no gate, so
    // there is no multiple of one for its size to be worth calling out. Copying
    // `applyLargeTrades`' own `finiteNumber(r.threshold) ?? 0` into the tape path is the
    // likely mistake, and it labels EVERY tape print, since `volume >= 3 * 0` is always
    // true. Found by mutation: nothing covered this until here.
    const s = drawLt(
      {
        marks: [
          { ts: 150, tradeId: 'a', price: 2650, volume: 100, side: 'B', threshold: 10 },
          { ts: 250, tradeId: 'GCQ6:250:1', price: 2651, volume: 90, side: 'S', threshold: Infinity },
        ],
        ftIds: new Set(),
        gear: ltGear(),
      },
      { lt: true },
    );
    // Exactly one label, not "no 90": that pins how many were drawn as well as which.
    expect(s.texts).toEqual(['100']);
  });

  it('static mode uses the gear px', () => {
    const s = drawLt(
      {
        marks: [{ ts: 150, tradeId: 'a', price: 2650, volume: 100, side: 'B', threshold: 10 }],
        ftIds: new Set(),
        gear: ltGear({ sizeMode: 'static', staticPx: 9 }),
      },
      { lt: true },
    );
    expect(s.arcs[0]).toBe(9);
  });

  describe('follow-through star (operator 2026-07-26)', () => {
    const ftMark = (volume: number, ts: number, id: string, side: 'B' | 'S' = 'B') => ({
      ts,
      tradeId: id,
      price: 2650,
      volume,
      side,
      threshold: 10,
    });

    /** Star radius for a bubble of radius `r` — the production ratio, restated so a
     *  change to it fails these tests loudly rather than silently re-deriving. */
    const starR = (bubbleR: number) => bubbleR * 0.7;

    /**
     * The x of every star's TOP vertex at the radius a bubble of `bubbleR` produces —
     * a 5-point star's path starts there, so it pins the centre and the radius at
     * once. Matched on y with a tolerance because `cos(-π/2)` is 2.6e-16 rather than
     * 0, which puts the x a hair off the centre.
     */
    const starTopXs = (s: ReturnType<typeof spyCtx>, bubbleR: number) =>
      s.moves.filter((p) => Math.abs(p.y - (2650 - starR(bubbleR))) < 1e-9).map((p) => p.x);

    /** Draw one FT mark and hand back the spy. `X = i2x(0) = 0`, `Y = px2y(2650)`.
     *  A lone mark is its own in-view max → bubble radius 22. */
    function drawOne(colorOverrides: Partial<ChartTokens> = {}, side: 'B' | 'S' = 'B') {
      return drawLt(
        { marks: [ftMark(100, 150, 'a', side)], ftIds: new Set(['a']), gear: ltGear() },
        { lt: true },
        colorOverrides,
      );
    }

    it('draws a star at the bubble CENTRE instead of the FT text below it', () => {
      const s = drawOne();
      // The old badge was `fillText('FT', X, Y + r + 8)` — outside the bubble, and at
      // 7.5px unreadable at the sizes these bubbles actually render.
      expect(s.texts).not.toContain('FT');
      expect(starTopXs(s, 22)).toHaveLength(1);
      expect(starTopXs(s, 22)[0]).toBeCloseTo(0, 6); // x = X, the bubble's own centre
    });

    it('SCALES the star with the bubble it annotates (operator 2026-07-26, revised)', () => {
      // Supersedes the flat 4.2px this shipped with earlier the same day: on the large
      // prints the operator actually cares about, a static star was lost inside the
      // bubble. Sized by its OWN bubble it adds no magnitude channel — it cannot say
      // anything the bubble does not already say.
      const s = drawLt(
        {
          marks: [ftMark(100, 150, 'big'), ftMark(25, 250, 'small')],
          ftIds: new Set(['big', 'small']),
          gear: ltGear(),
        },
        { lt: true },
      );
      expect([...s.arcs].sort((a, b) => a - b)).toEqual([11, 22]); // bubbles differ 2:1
      // big bubble (r 22) sits at x 0, small (r 11) at x 10 — each star at 0.7 of ITS own
      expect(starTopXs(s, 22)).toEqual([expect.closeTo(0, 6)]);
      expect(starTopXs(s, 11)).toEqual([expect.closeTo(10, 6)]);
    });

    it('keeps the star INSIDE the bubble at the smallest radius the sizer can return', () => {
      // `relativeRadius` floors at 6 and the bubble's fill ends at r−1 under its 2px
      // background stroke: 0.7×6 = 4.2 against a 5px fill edge. Any larger ratio and
      // the star's points would collide with the outline instead of sitting on the mark.
      const s = drawLt(
        {
          // volume 1 against an in-view max of 100 → 22·√0.01 = 2.2, clamped up to the floor 6
          marks: [ftMark(100, 150, 'big'), ftMark(1, 250, 'tiny')],
          ftIds: new Set(['tiny']),
          gear: ltGear(),
        },
        { lt: true },
      );
      expect(s.arcs).toContain(6);
      expect(starTopXs(s, 6)).toHaveLength(1); // 4.2 — exactly the size it had before D-U22
    });

    it('is WHITE on a dark theme (operator 2026-07-27)', () => {
      // Nothing else sets fillStyle after the star, so the trailing value is its
      // colour. Supersedes the side-hue shading of the day before.
      expect(drawOne({ bg: '#0A0B0D' }).ctx.fillStyle).toBe('#ffffff');
    });

    it('is BLACK on a light theme', () => {
      expect(drawOne({ bg: '#F4F4F1' }).ctx.fillStyle).toBe('#000000');
    });

    it('is the SAME colour on both sides — the bubble already carries the side', () => {
      // The star sits inside a saturated bubble, so it never has to be identifiable
      // on its own; one tone stops FT reading as two different marks.
      expect(drawOne({ bg: '#0A0B0D' }, 'S').ctx.fillStyle).toBe('#ffffff');
      expect(drawOne({ bg: '#F4F4F1' }, 'S').ctx.fillStyle).toBe('#000000');
    });

    it('degrades to the dark-theme star when the surface token is not hex', () => {
      // A missing custom property reads as '' — assume dark rather than emit
      // `rgb(NaN,...)`, which is what the retired shading did on a bad token.
      const s = drawOne({ bg: '' });
      expect(s.ctx.fillStyle).toBe('#ffffff');
      expect(starTopXs(s, 22)).toHaveLength(1);
    });

    it('never draws a star wider than the bubble it annotates', () => {
      // "Static size (px)" has min=0, so a 2px bubble is one keystroke away, where the
      // old flat 4.2px star was 2× the mark it annotated. A ratio below 1 makes that
      // impossible by construction — which is why the clamp that used to guard it is gone.
      const s = drawLt(
        {
          marks: [ftMark(100, 150, 'a')],
          ftIds: new Set(['a']),
          gear: ltGear({ sizeMode: 'static', staticPx: 2 }),
        },
        { lt: true },
      );
      expect(s.arcs[0]).toBe(2);
      expect(starTopXs(s, 2)).toHaveLength(1); // 1.4 — inside the 2px bubble
    });

    it('draws no star when the gear toggle is off', () => {
      const s = drawLt(
        {
          marks: [ftMark(100, 150, 'a')],
          ftIds: new Set(['a']),
          gear: ltGear({ ftBadges: false }),
        },
        { lt: true },
      );
      expect(s.arcs).toHaveLength(1); // the bubble is drawn exactly once, not zero or twice
      expect(starTopXs(s, 22)).toHaveLength(0);
    });

    it('draws no star on a bubble that is not a follow-through', () => {
      const s = drawLt(
        {
          marks: [ftMark(100, 150, 'a')],
          ftIds: new Set(['someone-else']),
          gear: ltGear(),
        },
        { lt: true },
      );
      expect(s.arcs).toHaveLength(1); // the bubble is still there
      expect(starTopXs(s, 22)).toHaveLength(0);
    });
  });

  describe('z-order split across the pins overlay (D77)', () => {
    const mark = (id: string, ts: number) => ({
      ts,
      tradeId: id,
      price: 2650,
      volume: 100,
      side: 'B' as const,
      threshold: 10,
    });
    const state = (): LargeTradesState => ({
      marks: [mark('plain', 150), mark('ft', 250)],
      ftIds: new Set(['ft']),
      gear: ltGear(),
    });

    /** Draw the real registration order into one spy and report, for each arc, whether
     *  it landed before or after the pins pass. `rects` counts absorption squares. */
    function stack() {
      const s = spyCtx();
      const get = state;
      const ctx = dc(s.ctx, { lt: true, pins: true });
      makeLargeTradesOverlay(get, 'base').draw(ctx);
      const beforePins = s.arcs.length;
      makePinsOverlay(() => ({
        absorption: [{ ts: 250, price: 2650, side: 'B', volume: 100 }],
        sweeps: [],
        reactions: [],
        signals: [],
        bias: [],
        news: [],
        gear: pinsGear(),
      })).draw(ctx);
      const afterPins = s.arcs.length;
      makeLargeTradesOverlay(get, 'ft').draw(ctx);
      return { s, beforePins, afterPins };
    }

    it('draws the follow-through bubble AFTER the pins and the plain one before', () => {
      // The operator's report: an absorption square landing on the same price and
      // minute was covering the follow-through print. Later registration = on top.
      const { s, beforePins, afterPins } = stack();
      expect(beforePins).toBe(1); // the plain bubble, under the pins
      expect(afterPins).toBe(1); // the pins pass drew no arcs of its own
      expect(s.arcs).toHaveLength(2); // the FT bubble arrived last
      expect(s.rects).toBe(1); // ...and the square it was losing to is beneath it
    });

    it('draws every print exactly once across the two layers', () => {
      // The split is z-order only: a mark belongs to one layer or the other, never
      // both, or the FT bubble would be stroked twice and read heavier than it is.
      const { s } = stack();
      expect(s.arcs).toEqual([22, 22]); // one per mark, both at the shared in-view max
    });
  });
});

const pinsGear = (over: Partial<PinsGear> = {}): PinsGear => ({
  absorption: true,
  sweeps: true,
  reactions: true,
  signals: true,
  bias: false,
  news: true,
  sizeMode: 'static',
  ...over,
});

describe('pins overlay (glyph map)', () => {
  it('ov.pins=false → nothing drawn', () => {
    const s = spyCtx();
    makePinsOverlay(() => ({
      absorption: [{ ts: 150, price: 2650, side: 'B', volume: 100 }],
      sweeps: [],
      reactions: [],
      signals: [],
      bias: [],
      news: [],
      gear: pinsGear(),
    })).draw(dc(s.ctx, { pins: false }));
    expect(s.rects).toBe(0);
    expect(s.arcs).toHaveLength(0);
  });

  it('absorption → square (rect), signal → arrow (triangle, no arc); per-type gating', () => {
    const s = spyCtx();
    makePinsOverlay(() => ({
      absorption: [{ ts: 150, price: 2650, side: 'B', volume: 100 }],
      sweeps: [],
      reactions: [],
      signals: [{ ts: 250, price: 2651, dir: 'B', invalidated: false }],
      bias: [],
      news: [],
      gear: pinsGear({ sweeps: false, reactions: false }),
    })).draw(dc(s.ctx, { pins: true }));
    expect(s.rects).toBe(1); // one absorption square
    expect(s.arcs).toHaveLength(0); // signals are arrows, not circles
    expect(s.moves).toHaveLength(1); // one signal-arrow triangle
  });

  it('signal glyph: BUY → up-arrow (apex above), SELL → down-arrow (apex below)', () => {
    // px2y = identity, so the apex y is price ± STATIC_PX(8).
    const buy = spyCtx();
    makePinsOverlay(() => ({
      absorption: [],
      sweeps: [],
      reactions: [],
      signals: [{ ts: 250, price: 2651, dir: 'B', invalidated: false }],
      bias: [],
      news: [],
      gear: pinsGear(),
    })).draw(dc(buy.ctx, { pins: true }));
    expect(buy.moves[0].y).toBe(2651 - 8); // up-arrow apex ABOVE the price

    const sell = spyCtx();
    makePinsOverlay(() => ({
      absorption: [],
      sweeps: [],
      reactions: [],
      signals: [{ ts: 250, price: 2651, dir: 'S', invalidated: false }],
      bias: [],
      news: [],
      gear: pinsGear(),
    })).draw(dc(sell.ctx, { pins: true }));
    expect(sell.moves[0].y).toBe(2651 + 8); // down-arrow apex BELOW the price
  });

  // D75 — an INVALIDATED signal is DIMMED, not hidden. Before this it was dropped in
  // useOverlayData, which left the chart with no renderable pin at all for weeks on end
  // (126 INVALIDATED vs 122 ACTIVE at the time of the ruling).
  describe('INVALIDATED signal pins (D75)', () => {
    const oneSignal = (invalidated: boolean) => ({
      absorption: [],
      sweeps: [],
      reactions: [],
      signals: [{ ts: 250, price: 2651, dir: 'B' as const, invalidated }],
      bias: [],
      news: [],
      gear: pinsGear(),
    });

    it('draws the SAME glyph at the same anchor — only the alpha differs', () => {
      const live = spyCtx();
      makePinsOverlay(() => oneSignal(false)).draw(dc(live.ctx, { pins: true }));
      const dead = spyCtx();
      makePinsOverlay(() => oneSignal(true)).draw(dc(dead.ctx, { pins: true }));

      expect(dead.moves).toEqual(live.moves); // same arrow, same apex
      expect(live.fillAlphas).toEqual([1]);
      expect(dead.fillAlphas).toEqual([0.35]);
    });

    it('restores alpha after each pin — a dead pin cannot dim what draws next', () => {
      const s = spyCtx();
      makePinsOverlay(() => ({
        absorption: [],
        sweeps: [],
        reactions: [],
        signals: [
          { ts: 250, price: 2651, dir: 'B', invalidated: true },
          { ts: 250, price: 2652, dir: 'S', invalidated: false },
        ],
        bias: [],
        news: [],
        gear: pinsGear(),
      })).draw(dc(s.ctx, { pins: true }));
      expect(s.fillAlphas).toEqual([0.35, 1]); // dim is per-pin, not sticky
      expect(s.alpha).toBe(1); // and the shared pass gets alpha=1 handed back
    });
  });

  /**
   * L3 step 10. The bias capsule, drawn in the bottom pad band at a time only.
   *
   * dc() puts H at 400 and padB at 26, so the band runs from y=374 and section 4.2
   * places the capsule's top at H - padB + 1 = 375. i2x is i * 10 and vb holds bars
   * at ts 100/200/300, so ts 200 is index 1 and x = 10.
   */
  describe('bias marks (L3 section 4.2)', () => {
    const mark = (over: Partial<BiasPinLive> = {}): BiasPinLive => ({
      ts: 200,
      code: 'BIAS-1',
      side: 'S',
      conviction: 0.5,
      threshold: 0.6,
      levelPrice: 3408,
      reasoning: 'short case 0.50, up from 0.41',
      ...over,
    });

    // `lineWidth` is a parameter because the overlay runs mid-frame: the pass before it
    // leaves a width set, and an arm that always starts at 1 cannot see a width the code
    // relies on inheriting.
    const drawBias = (marks: BiasPinLive[], gearOver: Partial<PinsGear> = {}, lineWidth = 1) => {
      const s = spyCtx();
      (s.ctx as unknown as { lineWidth: number }).lineWidth = lineWidth;
      makePinsOverlay(() => ({
        absorption: [],
        sweeps: [],
        reactions: [],
        signals: [],
        bias: marks,
        news: [],
        gear: pinsGear({ bias: true, ...gearOver }),
      })).draw(dc(s.ctx, { pins: true }));
      return s;
    };

    it('sits in the pad band at the bar, never at a price', () => {
      // The whole of section 4.1: an emission is a reading, so it has no price to be
      // drawn at, and a y derived from one would be the bug rather than a detail.
      const s = drawBias([mark()]);
      const tops = s.moves.filter((m) => m.y === 375);
      expect(tops.length).toBeGreaterThan(0);
      expect(tops.every((m) => m.x === 10 - 2.5)).toBe(true); // 2.5 = the straight run
      // The capsule outline's own moves, which start half a straight run left of the bar.
      // Narrowed at L4 because the TETHER is deliberately in the plot and has its own
      // arms; a capsule drawn at a price would still be at this x with a different y.
      const outline = s.moves.filter((m) => m.x === 10 - 2.5);
      expect(outline.every((m) => m.y >= 375)).toBe(true);
    });

    it('strokes at 1 whatever width the pass before it left behind', () => {
      // Council minor 6. Every stroke here sets its own width and none of them was
      // pinned, so an outline that started inheriting would be a hairline on some frames
      // and a 1.5 rim on others, decided by which marks happened to draw first.
      // The chevron is the exception and is meant to be heavier: it is 3.5px wide against
      // an 18px capsule, so at a hairline it reads as a smudge rather than as a direction.
      const s = drawBias([mark()], {}, 1.5);
      expect(s.strokes.map((k) => k.width)).toEqual([1, 1, 1.5]); // tether, outline, chevron
    });

    it('is 18 by 13 and never scales, whatever the conviction', () => {
      // The tell that makes it read as a different kind of object within seconds.
      // Every other mark on this chart is volume-sized; this one is not sized at all.
      for (const conviction of [0.05, 0.5, 0.95]) {
        const s = drawBias([mark({ conviction })]);
        expect(s.arcs.length).toBeGreaterThan(0);
        expect(s.arcs.every((r) => r === 6.5)).toBe(true);
      }
    });

    it('is side-coloured and never the accent', () => {
      // Gold is this palette's actionable. Withholding it is the single reason a bias
      // mark cannot be misread as a trade, so it is asserted rather than assumed.
      const sell = drawBias([mark({ side: 'S' })]);
      expect(sell.fillStyles.length).toBeGreaterThan(0);
      expect(sell.fillStyles.every((f) => f.includes('#ff0000'))).toBe(true);
      expect(sell.fillStyles.some((f) => f.includes('#ffaa00'))).toBe(false);
      const buy = drawBias([mark({ side: 'B' })]);
      expect(buy.fillStyles.every((f) => f.includes('#00ff00'))).toBe(true);
    });

    it('fills from the bottom to the conviction, and not at all without one', () => {
      // The row's meter rotated. A null conviction is a mark with no reading behind
      // it, which must draw as an empty outline rather than as a full one.
      const filled = drawBias([mark({ conviction: 0.5 })]);
      expect(filled.rects).toBe(1); // the clip that stops the fill squaring the ends
      const empty = drawBias([mark({ conviction: null })]);
      expect(empty.arcs.length).toBeGreaterThan(0); // still drawn
      expect(empty.rects).toBe(0); // but nothing filled
    });

    it('leaves no clip behind, so the NEXT mark draws whole rather than through it', () => {
      // The conviction fill is clipped to a rect the height of the score, and that rect
      // is one mark's own. Left live it would crop everything drawn after it to a 18 by
      // 6 window in the band, which on this chart is most of the frame.
      // Bars 0 and 2, which is 20px against an 18px capsule. Adjacent bars are 10px and
      // now cluster into one mark (G4), which would leave this arm with one fill to read.
      const s = drawBias([mark({ ts: 100, code: 'A' }), mark({ ts: 300, code: 'B' })]);
      expect(s.depth).toBe(0);
      // Ground, conviction, ground, conviction. Only the two conviction fills are inside
      // a clip, and the second ground fill is the one a leak would catch.
      expect(s.fillClips.map((c) => c !== null)).toEqual([false, true, false, true]);
    });

    it('honours its own gear key and culls a mark outside the view', () => {
      expect(drawBias([mark()], { bias: false }).arcs).toHaveLength(0);
      expect(drawBias([mark({ ts: 9_999 })]).arcs).toHaveLength(0);
    });

    /**
     * L3 step 12. The bars here are at 100/200/300, so 200, 250 and 299 all resolve to
     * index 1 and 300 does not. That is the whole of the collapse rule: same bar, one
     * capsule.
     */
    it('draws ONE capsule for two emissions on the same bar', () => {
      // Two capsules at the same x is not two marks, it is one mark drawn twice, and the
      // second stroke over the first is invisible while the hit index quietly holds two.
      const one = drawBias([mark()]);
      const two = drawBias([mark({ ts: 200, code: 'A' }), mark({ ts: 250, code: 'B' })]);
      expect(two.arcs.length).toBe(one.arcs.length);
      expect(two.rects).toBe(1);
    });

    it('draws the group at the LATEST score, not the first one it met', () => {
      // The fill height IS the conviction, so this is the assertion that the capsule
      // reports where the case stands NOW rather than where it stood at the first
      // emission of the burst. Iteration order is not the rule; time is.
      const older = mark({ ts: 200, code: 'A', conviction: 0.2 });
      const newer = mark({ ts: 250, code: 'B', conviction: 0.9 });
      for (const pair of [
        [older, newer],
        [newer, older],
      ]) {
        const s = drawBias(pair);
        expect(s.rectArgs).toHaveLength(1);
        expect(s.rectArgs[0].h).toBeCloseTo(13 * 0.9, 10);
      }
    });

    it('still draws one capsule each once the two clear on screen', () => {
      // The control. A rule that collapses everything is not a clustering rule. Bars 0
      // and 2, because G4 made the test overlap rather than bar identity and adjacent
      // bars overlap by 8px here.
      const s = drawBias([mark({ ts: 100, code: 'A' }), mark({ ts: 300, code: 'B' })]);
      expect(s.rects).toBe(2);
      expect(s.moves.filter((m) => m.y === 375).map((m) => m.x)).toContain(20 - 2.5);
    });

    /**
     * L4 steps 13 and 14. `px2y` is the identity in this `dc` and the drawn range is
     * 2000 to 3000, so a level of 2800 is in range and reads back as y 2800, while the
     * fixture's own 3408 is above `hi` and is the cull case for free.
     */
    describe('the hover tether (L4)', () => {
      /** The dotted stroke. Nothing else in this band carries a dash. */
      const tether = (s: ReturnType<typeof spyCtx>) => s.strokes.filter((k) => k.dash.length > 0);

      const STUB = 374 - 18; // the band's top edge, less section 4.2's 18px

      beforeEach(() => setHoveredMark(null));
      afterEach(() => setHoveredMark(null));

      it('is a dotted stub rising out of the band when nothing is hovered', () => {
        const s = drawBias([mark()]);
        const t = tether(s);
        expect(t).toHaveLength(1);
        expect(t[0].from).toEqual({ x: 10, y: 374 }); // H - padB, where the band ends
        expect(t[0].to).toEqual({ x: 10, y: STUB });
        // Side-coloured and never the accent, the same rule the capsule is held to.
        expect(t[0].stroke).toBe('#ff0000');
        // Reset with it, or the capsule outline and every overlay after it is dotted too.
        expect(s.strokes.some((k) => k.dash.length === 0)).toBe(true);
      });

      it('extends to the confirming level when the mark is hovered', () => {
        setHoveredMark('BIAS-1');
        expect(tether(drawBias([mark({ levelPrice: 2800 })]))[0].to).toEqual({ x: 10, y: 2800 });
      });

      it('does not extend to a level outside the drawn price range', () => {
        // `px2y` answers for an off-range price without complaint, so without the branch
        // the tether runs to the top of the plot or down into the axis.
        setHoveredMark('BIAS-1');
        for (const levelPrice of [3408, 1500]) {
          expect(tether(drawBias([mark({ levelPrice })]))[0].to.y).toBe(STUB);
        }
      });

      it('does not extend a mark that has no level at all', () => {
        setHoveredMark('BIAS-1');
        expect(tether(drawBias([mark({ levelPrice: null })]))[0].to.y).toBe(STUB);
      });

      it('extends the hovered mark only, and leaves its neighbours as stubs', () => {
        setHoveredMark('BIAS-2');
        // Bars 0 and 2. Neighbours are one cluster since G4, and a cluster has one tether.
        const s = drawBias([
          mark({ ts: 100, code: 'BIAS-1', levelPrice: 2800 }),
          mark({ ts: 300, code: 'BIAS-2', levelPrice: 2700 }),
        ]);
        expect(tether(s).map((k) => k.to.y)).toEqual([STUB, 2700]);
      });

      it('extends on the GROUP LEAD, which is the level the card prints', () => {
        // Step 12 made the payload a group, so the terminus is `mark[0].levelPrice` and
        // never the level of whichever member the loop happened to meet first.
        setHoveredMark('NEW');
        const s = drawBias([
          mark({ ts: 200, code: 'OLD', levelPrice: 2600 }),
          mark({ ts: 250, code: 'NEW', levelPrice: 2800 }),
        ]);
        expect(tether(s)).toHaveLength(1);
        expect(tether(s)[0].to.y).toBe(2800);
      });

      it('ends AT the level with a solid terminus, and only when it reached one', () => {
        // A dotted line that merely stops reads as an unfinished stroke. The tick is what
        // makes the tether end at a price, so it exists only where a price was reached.
        // Found at the tether's own tip rather than by a y range: `px2y` is the identity
        // here, so an in-range price is not a small number. The chevron is horizontal too
        // and sits inside the capsule, nowhere near a tip.
        const ticks = (s: ReturnType<typeof spyCtx>) => {
          const tips = new Set(s.strokes.filter((k) => k.dash.length > 0).map((k) => k.to.y));
          return s.strokes.filter(
            (k) => k.dash.length === 0 && k.from.y === k.to.y && tips.has(k.from.y),
          );
        };
        setHoveredMark('BIAS-1');
        const hit = ticks(drawBias([mark({ levelPrice: 2800 })]));
        expect(hit).toHaveLength(1);
        expect(hit[0].from.y).toBe(2800);
        expect(hit[0].to.x - hit[0].from.x).toBe(9);
        expect(hit[0].stroke).toBe('#ff0000');
        // A stub that ends in a tick claims a price it never reached.
        expect(ticks(drawBias([mark({ levelPrice: 3408 })]))).toHaveLength(0);
        setHoveredMark(null);
        expect(ticks(drawBias([mark({ levelPrice: 2800 })]))).toHaveLength(0);
      });

      it('draws both strokes at width 1, whatever width the frame arrived at', () => {
        // The save around the dashed run carries the width off with the dash, so the
        // terminus inherits whatever the pass before this one left set unless the width
        // is restated after the restore. A 4px tick is a different mark.
        setHoveredMark('BIAS-1');
        const s = drawBias([mark({ levelPrice: 2800 })], {}, 4);
        const tick = s.strokes.filter(
          (k) => k.dash.length === 0 && k.from.y === k.to.y && k.to.y === 2800,
        );
        expect(tick).toHaveLength(1);
        expect(tick[0].width).toBe(1);
        expect(tether(s)[0].width).toBe(1);
      });

      it('is culled with its mark, so gear off leaves no line behind', () => {
        setHoveredMark('BIAS-1');
        expect(tether(drawBias([mark()], { bias: false }))).toHaveLength(0);
        expect(tether(drawBias([mark({ ts: 9_999 })]))).toHaveLength(0);
      });
    });
  });

  /**
   * The news tablet (news-mark plan A.0). dc() puts H at 400 and padB at 26, so the
   * bias band's top is 375 and the tablet rises 2px above it to 373; it is 11 x 15, so
   * its centre is 380.5 and its bottom edge is 388, level with the capsule's.
   *
   * Bars sit at ts 100/200/300 with a spacing of 100, so ts 200 is index 1 at x 10 and
   * the last bar's window runs to 400. `Date.now` is stubbed rather than faked with
   * timers: the draw pass reads it once per frame and nothing here schedules.
   */
  describe('news marks (news-mark plan A.0)', () => {
    /** Inside the last bar's window, so that bar IS the live edge. */
    const NOW_S = 350;
    const GRACE_S = 30 * 60;
    const TOP = 373;
    const CY = 380.5;

    const at = (nowS: number) => vi.spyOn(Date, 'now').mockReturnValue(nowS * 1000);

    beforeEach(() => {
      setHoveredMark(null);
      at(NOW_S);
    });
    afterEach(() => {
      setHoveredMark(null);
      vi.restoreAllMocks();
    });

    const econ = (over: Partial<NewsPinLive> = {}): NewsPinLive => ({
      ts: 200,
      key: '2026-08-31|13:30|USD|Core CPI m/m',
      kind: 'econ',
      name: 'Core CPI m/m',
      country: 'USD',
      actual: null,
      forecast: '0.1%',
      previous: '0.1%',
      ...over,
    });

    const headline = (over: Partial<NewsPinLive> = {}): NewsPinLive => ({
      ts: 200,
      key: 'https://ff/news/1',
      kind: 'headline',
      name: 'Fed speaker crosses the wires',
      country: null,
      actual: null,
      forecast: null,
      previous: null,
      ...over,
    });

    const drawNews = (
      pins: NewsPinLive[],
      gearOver: Partial<PinsGear> = {},
      ov = { pins: true },
      over: Partial<DrawContext> = {},
    ) => {
      const s = spyCtx();
      makePinsOverlay(() => ({
        absorption: [],
        sweeps: [],
        reactions: [],
        signals: [],
        bias: [],
        news: pins,
        gear: pinsGear(gearOver),
      })).draw(dc(s.ctx, ov, {}, over));
      return s;
    };

    /** The tablet's own corners. Nothing else in this band arcs at 2. */
    const corners = (s: ReturnType<typeof spyCtx>) => s.arcs.filter((r) => r === 2);
    /** The dotted rise. The tablet outline is the only other stroke and carries no dash. */
    const tether = (s: ReturnType<typeof spyCtx>) => s.strokes.filter((k) => k.dash.length > 0);

    it('sits in the axis band at the bar, 11 by 15 and never at a price', () => {
      // A release is context, so it has no price to be drawn at. The tablet is also the
      // one mark here that protrudes into the plot, which is the pinned-to-the-axis cue.
      const s = drawNews([econ()]);
      expect(corners(s)).toHaveLength(4);
      expect(s.moves).toContainEqual({ x: 10 - 11 / 2 + 2, y: TOP });
      expect(s.rects).toBe(0); // nothing clipped: the tablet has no meter
    });

    it('renders a released print solid, with the glyph knocked out in the ground', () => {
      const s = drawNews([econ({ actual: '0.2%' })]);
      expect(s.fillStyles).toEqual(['#999999']);
      expect(s.texts).toEqual(['$']);
      expect(s.textStyles).toEqual(['#000000']);
    });

    it('renders a scheduled event hollow, at full opacity', () => {
      // Hollow says "nothing has printed"; full opacity says "and it still might".
      const s = drawNews([econ()]);
      expect(s.fillStyles).toEqual(['rgba(#999999,0.25)']);
      expect(s.fillAlphas).toEqual([1]);
      expect(s.textStyles).toEqual(['#999999']);
    });

    it('dims an event that aged out of its grace to no-print', () => {
      // The honest rendering of a feed that never delivered: the event happened and we
      // have no print for it. It is not the same statement as "not due yet".
      at(200 + GRACE_S + 1);
      const s = drawNews([econ()]);
      expect(s.fillStyles).toEqual(['rgba(#999999,0.25)']);
      expect(s.fillAlphas).toEqual([0.35]);
      expect(s.alpha).toBe(1); // and the shared pass gets alpha 1 handed back
    });

    it('flips to no-print at the grace boundary and not a second early', () => {
      // 30 minutes: the scrape's own retry gives up at 20, so anything shorter renders a
      // no-print for an event the fetcher is still working on.
      at(200 + GRACE_S - 1);
      expect(drawNews([econ()]).fillAlphas).toEqual([1]);
      at(200 + GRACE_S);
      expect(drawNews([econ()]).fillAlphas).toEqual([0.35]);
    });

    it('draws a headline solid with the alert glyph, whatever its age', () => {
      // A headline is its own print: there is nothing to wait for, so it never ages into
      // the no-print state the econ marks use.
      at(200 + GRACE_S * 10);
      const s = drawNews([headline()]);
      expect(s.fillStyles).toEqual(['#999999']);
      expect(s.texts).toEqual(['!']);
    });

    it('carries one glyph per currency and never the accent colour', () => {
      // Gold is this palette's actionable and news is context, the same rule the bias
      // capsule is held to.
      const glyphs = (['USD', 'EUR', 'GBP', 'JPY'] as const).map(
        (country) => drawNews([econ({ country })]).texts[0],
      );
      expect(glyphs).toEqual(['$', '€', '£', '¥']);
      const s = drawNews([econ({ actual: '0.2%' })]);
      expect(s.fillStyles.some((f) => f.includes('#ffaa00'))).toBe(false);
      expect(s.strokes.every((k) => !k.stroke.includes('#ffaa00'))).toBe(true);
    });

    it('draws no glyph for a currency it has no symbol for, and still draws the tablet', () => {
      // A mark with no glyph still says "something landed on this bar", which is the
      // whole of what the axis band claims. A wrong glyph would say more than that.
      const s = drawNews([econ({ country: 'CHF' })]);
      expect(corners(s)).toHaveLength(4);
      expect(s.texts).toEqual([]);
    });

    it('honours its own gear key, the pins master, and the view cull', () => {
      expect(corners(drawNews([econ()], { news: false }))).toHaveLength(0);
      expect(corners(drawNews([econ()], {}, { pins: false }))).toHaveLength(0);
      expect(corners(drawNews([econ({ ts: 50 })]))).toHaveLength(0);
    });

    it('draws ONE tablet for two releases on the same bar, badged with the count', () => {
      // Two tablets at one x is one mark drawn twice, and the second hides the first
      // while the hit index quietly holds both.
      const s = drawNews([econ({ ts: 200, key: 'A' }), econ({ ts: 250, key: 'B' })]);
      expect(corners(s)).toHaveLength(4);
      expect(s.texts).toContain('×2');
      const single = drawNews([econ()]);
      expect(single.texts.some((t) => t.startsWith('×'))).toBe(false);
    });

    it('merges tablets that OVERLAP, not merely releases on one bar', () => {
      // The same defect G4 found on the bias side, on the mark the news plan's own A.1
      // says mirrors it. Neighbouring bars are 10px apart here against an 11px tablet, so
      // two tablets draw one over the other while the badge counts one of them.
      const s = drawNews([econ({ ts: 200, key: 'A' }), econ({ ts: 300, key: 'B' })]);
      expect(corners(s)).toHaveLength(4);
      expect(s.texts).toContain('×2');
      expect(tether(s).map((k) => k.from.x)).toEqual([10]); // the cluster's leftmost bar
    });

    it('carries every member of a merged bar, not only the one leading it', () => {
      // This step's own defect one level in. A merge that takes the right bar's lead and
      // drops its tail undercounts the badge and loses a release off the card, which is
      // the thing bar-index grouping was doing across bars in the first place.
      const s = drawNews([
        econ({ ts: 200, key: 'A' }),
        econ({ ts: 300, key: 'B' }),
        econ({ ts: 300, key: 'C', name: 'Unemployment Claims' }),
      ]);
      expect(corners(s)).toHaveLength(4);
      expect(s.texts).toContain('×3');
    });

    it('keeps two bars apart once the tablets clear each other', () => {
      const s = drawNews([econ({ ts: 100, key: 'A' }), econ({ ts: 300, key: 'B' })]);
      expect(corners(s)).toHaveLength(8);
      expect(tether(s).map((k) => k.from.x)).toEqual([0, 20]);
      expect(s.texts.some((t) => t.startsWith('×'))).toBe(false);
    });

    it('bounds a cluster at one tablet, so a dense run does not chain into a smear', () => {
      // Every distance is measured from the ANCHOR. Neighbour-to-neighbour would merge all
      // three into one mark 20px wide and keep going for as long as the run does.
      const s = drawNews([
        econ({ ts: 100, key: 'A' }),
        econ({ ts: 200, key: 'B' }),
        econ({ ts: 300, key: 'C' }),
      ]);
      expect(corners(s)).toHaveLength(8);
      expect(tether(s).map((k) => k.from.x)).toEqual([0, 20]);
    });

    it('separates to the pixel, at exactly one tablet width and not one tablet height', () => {
      // 11 and not 15: the two constants sit next to each other and only a slot between
      // them tells the right one from the wrong one.
      const at11 = drawNews([econ({ ts: 200 }), econ({ ts: 300 })], {}, { pins: true }, {
        i2x: (i: number) => i * 11,
      });
      expect(corners(at11)).toHaveLength(8);
      const under = drawNews([econ({ ts: 200 }), econ({ ts: 300 })], {}, { pins: true }, {
        i2x: (i: number) => i * 10.9,
      });
      expect(corners(under)).toHaveLength(4);
    });

    it('re-leads a merged group, so the lead is the sort and not the leftmost bar', () => {
      // The merge appends the right bar's members onto the anchor's, so a group crossing
      // bars arrives in bar order. The tablet renders the LEAD, which is what makes this
      // bar read "CPI" rather than "a headline".
      const s = drawNews([headline({ ts: 200 }), econ({ ts: 300 })]);
      expect(corners(s)).toHaveLength(4);
      expect(s.texts[0]).toBe('$');
    });

    it('leads the group with the economic release, whichever order arrived', () => {
      // The tablet renders the LEAD's state and glyph, so the order is the difference
      // between a bar reading "CPI" and the same bar reading "a headline".
      for (const pair of [
        [headline({ ts: 200 }), econ({ ts: 250 })],
        [econ({ ts: 250 }), headline({ ts: 200 })],
      ]) {
        expect(drawNews(pair).texts[0]).toBe('$');
      }
    });

    it('leads on the earliest event when both are economic, then on the name', () => {
      // A total order, because the two are drawn from one snapshot whose row order is
      // the server's and not stable across a re-fetch.
      const early = econ({ ts: 200, key: 'A', name: 'CPI', actual: '0.2%' });
      const late = econ({ ts: 250, key: 'B', name: 'PPI' });
      expect(drawNews([late, early]).fillStyles).toEqual(['#999999']); // early leads: released
      const tie = econ({ ts: 200, key: 'C', name: 'AAA', actual: '0.2%' });
      expect(drawNews([econ({ ts: 200, key: 'D', name: 'ZZZ' }), tie]).fillStyles).toEqual([
        '#999999',
      ]);
    });

    it('clamps an event still in the future onto the live bar, as scheduled', () => {
      // The "CPI in 5 m" cue. The payload carries up to 24 hours ahead, which is past
      // every bar on the chart, so the cull would drop exactly the mark a trader most
      // wants to see.
      const s = drawNews([econ({ ts: 100_000 })]);
      expect(corners(s)).toHaveLength(4);
      expect(s.moves).toContainEqual({ x: 20 - 11 / 2 + 2, y: TOP }); // the rightmost bar
      expect(s.fillAlphas).toEqual([1]); // scheduled, not aged
    });

    it('does not clamp a future event onto a bar the view has scrolled back from', () => {
      // The control, and the reason the clamp is not simply "beyond the last bar". Once
      // the rightmost visible bar is history, pinning a future release to it would date
      // the release to hours ago. Scrolled back means the buffer holds a NEWER bar than
      // the view's last one, which is what lastTs carries.
      expect(corners(drawNews([econ({ ts: 100_000 })], {}, { pins: true }, { lastTs: 400 })))
        .toHaveLength(0);
    });

    it('still clamps when the tape has paused, because the view has not moved', () => {
      // The live edge is a VIEW question, not a clock one. Asking whether now falls inside
      // the last bar's own minute also answers false whenever no trade printed in that
      // minute, which on this tape is the daily CME break, every weekend, and any missed
      // print: the scheduled marks would vanish while the released ones stayed.
      at(NOW_S + 10_000);
      expect(corners(drawNews([econ({ ts: 100_000 })]))).toHaveLength(4);
    });

    it('clamps onto a one-bar buffer only when that bar is the newest', () => {
      // A cold start, before the second bar exists. Spacing is 0 there, so a spacing-based
      // live test cannot run at all and visibleIndexForTs returns the last bar regardless.
      const one = [bar(100)];
      expect(
        corners(drawNews([econ({ ts: 100_000 })], {}, { pins: true }, { vb: one, lastTs: 100 })),
      ).toHaveLength(4);
      expect(
        corners(drawNews([econ({ ts: 100_000 })], {}, { pins: true }, { vb: one, lastTs: 200 })),
      ).toHaveLength(0);
    });

    it('rises out of the band as a dotted stub when nothing is hovered', () => {
      const t = tether(drawNews([econ()]));
      expect(t).toHaveLength(1);
      expect(t[0].from).toEqual({ x: 10, y: TOP - 1 });
      expect(t[0].to).toEqual({ x: 10, y: TOP - 1 - 18 });
      expect(t[0].stroke).toBe('#999999');
      expect(t[0].alpha).toBe(1); // the dim belongs to no-print, not to every stub
      // Reset with it, or the tablet outline and every overlay after it is dotted too.
      expect(drawNews([econ()]).strokes.some((k) => k.dash.length === 0)).toBe(true);
    });

    it('extends to a full-height rule at reduced weight when the group lead is hovered', () => {
      // The engine has ONE post-price pass (D22), so the rule draws OVER the candles and
      // the reduced alpha is what keeps it from reading as a level.
      setHoveredMark('2026-08-31|13:30|USD|Core CPI m/m');
      const t = tether(drawNews([econ()]));
      expect(t).toHaveLength(1);
      expect(t[0].to).toEqual({ x: 10, y: 18 }); // padT: the top of the plot
      expect(t[0].stroke).toBe('rgba(#999999,0.35)');
    });

    it('rules a no-print mark at the hover alpha, not at the dim times the hover alpha', () => {
      // The rule is an interaction affordance, not part of the mark, so DECIDED 6's 0.35
      // stands whatever the state. Inside the dim it would land at 0.1225, which on a
      // 4px-per-100 chart is a rule nobody can follow to the mark it came from.
      at(200 + GRACE_S + 1);
      setHoveredMark('2026-08-31|13:30|USD|Core CPI m/m');
      const t = tether(drawNews([econ()]));
      expect(t).toHaveLength(1);
      expect(t[0].alpha).toBe(1);
      expect(t[0].stroke).toBe('rgba(#999999,0.35)');
    });

    it('leaves the unhovered stub of a no-print mark dimmed with the mark', () => {
      // The stub IS the mark's root rather than an affordance, so it dims with the tablet.
      at(200 + GRACE_S + 1);
      const t = tether(drawNews([econ()]));
      expect(t).toHaveLength(1);
      expect(t[0].alpha).toBe(0.35);
    });

    it('extends the hovered mark only, and on the group LEAD key', () => {
      // Hover identity is the LEAD's key, which is the row the card prints. Matching on a
      // member would raise a rule the card says nothing about.
      // 20px between bars 0 and 2, against an 11px tablet. Was ts 200/300, which is 10px
      // and overlaps by 1, so the old spacing asserted two marks the screen now merges.
      const three = () => [
        econ({ ts: 100, key: 'A' }),
        econ({ ts: 300, key: 'B' }),
        econ({ ts: 310, key: 'C' }),
      ];
      setHoveredMark('B');
      expect(tether(drawNews(three())).map((k) => k.to.y)).toEqual([TOP - 1 - 18, 18]);
      setHoveredMark('C');
      expect(tether(drawNews(three())).map((k) => k.to.y)).toEqual([TOP - 1 - 18, TOP - 1 - 18]);
    });

    it('draws under the bias capsule when both land on one bar', () => {
      // Bias is positional and actionable; news is context. The tablet is 2px taller, so
      // whichever draws last owns the overlap.
      const s = spyCtx();
      makePinsOverlay(() => ({
        absorption: [],
        sweeps: [],
        reactions: [],
        signals: [],
        bias: [
          {
            ts: 200,
            code: 'BIAS-1',
            side: 'S',
            conviction: 0.5,
            threshold: 0.6,
            levelPrice: 3408,
            reasoning: 'short case',
          },
        ],
        news: [econ()],
        gear: pinsGear({ bias: true }),
      })).draw(dc(s.ctx, { pins: true }));
      expect(s.arcs[0]).toBe(2); // the tablet's first corner
      expect(s.arcs[s.arcs.length - 1]).toBe(6.5); // the capsule's last end
    });

    it('centres the glyph in the tablet, not in the bias band below it', () => {
      // The number that looks right at a glance and is 7px low: the tablet rises above
      // the band the capsule sits in, so a y borrowed from the capsule leaves the glyph
      // hanging off the bottom edge.
      const [g] = drawNews([econ()]).textAt;
      expect(g.x).toBe(10);
      expect(g.y).toBeGreaterThan(TOP);
      expect(g.y).toBeLessThanOrEqual(TOP + 15);
      expect(Math.abs(g.y - CY)).toBeLessThanOrEqual(15 / 2);
    });

    it('puts the count badge outside the tablet, so it covers no glyph', () => {
      const badge = drawNews([econ({ key: 'A' }), econ({ ts: 250, key: 'B' })]);
      const i = badge.texts.indexOf('×2');
      expect(i).toBeGreaterThanOrEqual(0);
      expect(badge.textAt[i].x).toBeGreaterThan(10 + 11 / 2);
    });

    /**
     * A tablet a capsule covers whole gives up the band. D482, superseding D481.
     *
     * The band is full: the capsule holds offsets 1 to 13 and the time chip 14 to 28, so
     * there is no row left to move a covered tablet into. D481 shared the capsule's hit
     * centre, which made the picker consistent and left the mark itself invisible. This
     * keeps a lip, drops everything the capsule eats, and moves the release onto the
     * capsule's own entry and card.
     */
    describe('a tablet the capsule covers whole (D482)', () => {
      const bias = (over: Partial<BiasPinLive> = {}): BiasPinLive => ({
        ts: 200,
        code: 'BIAS-1',
        side: 'S',
        conviction: 0.5,
        threshold: 0.6,
        levelPrice: 3408,
        reasoning: 'short case',
        ...over,
      });

      const both = (
        newsPins: NewsPinLive[],
        biasPins: BiasPinLive[] = [bias()],
        gearOver: Partial<PinsGear> = { bias: true },
      ) => {
        const s = spyCtx();
        const hits: MarkHit[] = [];
        makePinsOverlay(() => ({
          absorption: [],
          sweeps: [],
          reactions: [],
          signals: [],
          bias: biasPins,
          news: newsPins,
          gear: pinsGear(gearOver),
        })).draw({ ...dc(s.ctx, { pins: true }), pushHit: (h: MarkHit) => hits.push(h) });
        return { s, hits };
      };

      it('keeps a 5px lip above the capsule and gives up the rest of the band', () => {
        // The capsule's top edge is band offset 1, so a rise of 5 leaves 5px of tablet
        // clear of it. At the rise of 2 an uncovered tablet uses, 2px clear a filled
        // capsule, and 2px is not a mark a trader finds.
        const { s } = both([econ()]);
        expect(corners(s)).toHaveLength(4);
        expect(s.moves).toContainEqual({ x: 10 - 11 / 2 + 2, y: TOP - 3 });
        expect(s.moves).not.toContainEqual({ x: 10 - 11 / 2 + 2, y: TOP });
      });

      // The lip as a clip: x is the tablet plus its 1px outline, and the bottom edge is
      // the capsule's top edge, so the 10px the capsule takes is cut rather than painted.
      const LIP = { x: 10 - 11 / 2 - 1, y: TOP - 3 - 1, w: 11 + 2, h: 5 + 1 };

      it('clips its body to the lip, so nothing of it paints under the capsule', () => {
        // F5. `hidden` gated the root, the glyph, the badge and the hit entry, and not the
        // body, so a covered tablet still filled and outlined its whole 15px behind a
        // capsule whose ground is 25% alpha. Clipped rather than shortened: a shorter path
        // would round the bottom corners and put a curve where the capsule's edge cuts a
        // straight line.
        const { s } = both([econ()]);
        expect(s.fillClips[0]).toEqual(LIP);
        expect(LIP.y + LIP.h).toBe(TOP + 2); // the capsule's top edge, band offset 1
      });

      it('clips the outline with the body, or a full-height box survives the cut', () => {
        // The outline is the half that shows. The ground under it is 25% alpha, so a fill
        // that stops at the lip and a stroke that does not leaves a 1px mid rectangle
        // drawn around the capsule, which reads as a border the capsule does not have.
        const { s } = both([econ()]);
        expect(s.strokeClips[0]).toEqual(LIP);
      });

      it('gives the clip back, or every mark drawn after it is cropped to the lip', () => {
        // The arm the F5 set was missing, found by the fixes review and confirmed by the
        // mutant it predicted: deleting the restore survived all 397 arms, because the two
        // above read index 0 and the control never takes the branch. Nothing wraps the
        // overlay loop (`ChartEngine.ts:1427`), so a leaked clip crops the capsule drawn
        // straight after, the flash ring, and the rest of the frame to 13 by 6 pixels.
        const { s } = both([econ()]);
        expect(s.depth).toBe(0);
        // The capsule's ground, drawn after this pass and owing the tablet nothing.
        expect(s.fillClips[1]).toBeNull();
      });

      it('leaves an uncovered tablet unclipped, so the lip is the capsule doing it', () => {
        const s = drawNews([econ()]);
        expect(s.fillClips).toEqual([null]);
        expect(new Set(s.strokeClips)).toEqual(new Set([null]));
      });

      it('drops the glyph, which is the half of the tablet the capsule eats', () => {
        expect(both([econ()]).s.texts).not.toContain('$');
        // The control is the same release with no capsule over it.
        expect(drawNews([econ()]).texts).toContain('$');
      });

      it('drops its own rise, leaving the capsule the only dotted root on the bar', () => {
        // 374 is the band's top edge less one, where the capsule's root starts. A covered
        // tablet's would start at 369, and two roots on one x read as one broken line.
        const { s } = both([econ()]);
        expect(tether(s).map((k) => k.from.y)).toEqual([374]);
      });

      it('drops the count badge, which would float beside a mark it cannot name', () => {
        const { s } = both([econ({ key: 'A' }), econ({ key: 'B', name: 'Unemployment' })]);
        expect(s.texts.some((t) => t.startsWith('×'))).toBe(false);
      });

      it('pushes no entry, so a covered bar carries exactly one and G1 cannot arise', () => {
        const { hits } = both([econ()]);
        expect(hits).toHaveLength(1);
        expect(hits[0].kind).toBe('bias');
      });

      it('hands the release to the capsule entry, so the card can still print it', () => {
        const { hits } = both([econ({ key: 'A' }), econ({ key: 'B', name: 'Unemployment' })]);
        const h = hits[0];
        if (h.kind !== 'bias') throw new Error(`expected bias, got ${h.kind}`);
        expect(h.under?.map((o) => o.key)).toEqual(['A', 'B']);
      });

      it('leaves a tablet the capsule only clips, which is still a mark on screen', () => {
        // The control that stops the fix becoming "suppress news wherever bias exists".
        // One bar over is 10px against a 3.5px cover, so the capsule overlaps this tablet
        // and hides neither its glyph nor its centre.
        const { s, hits } = both([econ({ ts: 300 })]);
        expect(s.moves).toContainEqual({ x: 20 - 11 / 2 + 2, y: TOP });
        expect(s.texts).toContain('$');
        expect(tether(s).map((k) => k.from.y)).toEqual([TOP - 1, 374]);
        expect(hits).toHaveLength(2);
      });

      it('leaves the tablet whole when the bias gear is off, capsule or not', () => {
        // The second control. Cover is a property of what is DRAWN, and a gated-off
        // capsule draws nothing, so the bar the trader sees carries the tablet alone.
        const { s, hits } = both([econ()], [bias()], { bias: false });
        expect(s.moves).toContainEqual({ x: 10 - 11 / 2 + 2, y: TOP });
        expect(s.texts).toContain('$');
        expect(hits).toHaveLength(1);
        expect(hits[0].kind).toBe('news');
      });
    });
  });
});

describe('drawLevelLines \u2014 measurement-anchored start x + per-line alpha (2026-07-19)', () => {
  const mkCtx = () => {
    const moves: { x: number; y: number }[] = [];
    const strokes: string[] = [];
    const ctx = {
      beginPath() {},
      moveTo(x: number, y: number) {
        moves.push({ x, y });
      },
      lineTo() {},
      stroke() {
        strokes.push(String((this as { strokeStyle?: unknown }).strokeStyle ?? ''));
      },
      save() {},
      restore() {},
      setLineDash() {},
      strokeStyle: '',
      lineWidth: 0,
    };
    return { ctx: ctx as unknown as CanvasRenderingContext2D, moves, strokes };
  };
  const lv = (kl: LevelLine[], gex: LevelLine[] = [], zg: LevelLine | null = null): LevelsData => ({
    kl,
    gex,
    zg,
    cob: [],
    lqm: [],
    lts: [],
  });

  // dc(): vb = [bar(100), bar(200), bar(300)], i2x = i * 10.
  it('anchors at the bucket containing fromTime; clamps left; skips right-of-window', () => {
    const s = mkCtx();
    const d = dc(s.ctx, { kl: true });
    d.levels = lv([
      { px: 2650, cls: 'res', d: 'A', fromTime: 200 }, // exact bar 1 -> x = 10
      { px: 2651, cls: 'res', d: 'B', fromTime: 250 }, // inside bucket 1 -> x = 10
      { px: 2652, cls: 'res', d: 'C', fromTime: 50 }, // before window -> clamp x = 0
      { px: 2653, cls: 'res', d: 'D' }, // no anchor -> full width x = 0
      { px: 2654, cls: 'res', d: 'E', fromTime: 999 }, // right of newest visible -> skipped
    ]);
    drawLevelLines(d);
    expect(s.moves.map((m) => m.x)).toEqual([10, 10, 0, 0]);
  });

  it('per-line alpha (liquidity brightness) reaches the stroke; default 0.55 otherwise', () => {
    const s = mkCtx();
    const d = dc(s.ctx, { kl: true });
    d.levels = lv([
      { px: 2650, cls: 'res', d: 'BRIGHT', alpha: 0.85 },
      { px: 2651, cls: 'res', d: 'DIM', alpha: 0.35 },
      { px: 2652, cls: 'res', d: 'DEFAULT' },
    ]);
    drawLevelLines(d);
    expect(s.strokes).toEqual(['rgba(#ff0000,0.85)', 'rgba(#ff0000,0.35)', 'rgba(#ff0000,0.55)']);
  });

  it('GEX walls + zero-\u03b3 honor fromTime (session-anchored options field)', () => {
    const s = mkCtx();
    const d = dc(s.ctx, { kl: false, gex: true });
    d.levels = lv(
      [],
      [{ px: 2670, cls: 'gex', d: 'CALL WALL', fromTime: 200 }],
      { px: 2652, cls: 'zg', d: 'ZG', fromTime: 250 },
    );
    drawLevelLines(d);
    expect(s.moves.map((m) => m.x)).toEqual([10, 10]);
  });
});

describe('drawLevelLines \u2014 heatline + history segments (2026-07-19)', () => {
  const mk = () => {
    const moves: { x: number; y: number }[] = [];
    const linesTo: { x: number; y: number }[] = [];
    const strokes: string[] = [];
    const texts: string[] = [];
    const ctx = {
      beginPath() {},
      moveTo(x: number, y: number) {
        moves.push({ x, y });
      },
      lineTo(x: number, y: number) {
        linesTo.push({ x, y });
      },
      stroke() {
        strokes.push(String((this as { strokeStyle?: unknown }).strokeStyle ?? ''));
      },
      fillText(t: string) {
        texts.push(t);
      },
      save() {},
      restore() {},
      setLineDash() {},
      strokeStyle: '',
      fillStyle: '',
      font: '',
      textAlign: '',
      lineWidth: 0,
    };
    return { ctx: ctx as unknown as CanvasRenderingContext2D, moves, linesTo, strokes, texts };
  };
  const lv = (kl: LevelLine[], hist: LevelLine[] = []): LevelsData => ({
    kl,
    hist,
    gex: [],
    zg: null,
    cob: [],
    lqm: [],
    lts: [],
  });

  it('heatline draws step segments with per-sample alphas (last holds to the axis)', () => {
    const s = mk();
    const d = dc(s.ctx, { kl: true });
    d.levels = lv([
      {
        px: 2650,
        cls: 'res',
        d: 'HEAT',
        fromTime: 100,
        alpha: 0.5,
        heat: [
          { t: 100, a: 0.4 },
          { t: 200, a: 0.6 },
          { t: 300, a: 0.8 },
        ],
      },
    ]);
    drawLevelLines(d);
    // vb = bars at 100/200/300, i2x = i*10 -> segment starts at x 0/10/20.
    expect(s.moves.map((m) => m.x)).toEqual([0, 10, 20]);
    expect(s.linesTo.map((m) => m.x)).toEqual([10, 20, bands(800, false).plotW]); // last runs to the axis
    expect(s.strokes).toEqual(['rgba(#ff0000,0.4)', 'rgba(#ff0000,0.6)', 'rgba(#ff0000,0.8)']);
  });

  it('history segments draw bounded [fromTime, toTime]; narrow segments skip the mini-label', () => {
    const s = mk();
    const d = dc(s.ctx, { kl: true });
    d.levels = lv([], [{ px: 2650, cls: 'sup', d: 'POC', alpha: 0.3, fromTime: 200, toTime: 300 }]);
    drawLevelLines(d);
    expect(s.moves.map((m) => m.x)).toEqual([10]);
    expect(s.linesTo.map((m) => m.x)).toEqual([20]); // bounded, NOT the axis
    expect(s.strokes).toEqual(['rgba(#00ff00,0.3)']);
    expect(s.texts).toHaveLength(0); // 10px wide < 60 -> no label
  });

  it('wide history segments render the left-end mini-label; hist pushes NO gutter chips', () => {
    const s = mk();
    const chips: unknown[] = [];
    const base = dc(s.ctx, { kl: true });
    const d = { ...base, i2x: (i: number) => i * 40, pushGutter: (g: unknown) => chips.push(g) };
    d.levels = lv([], [{ px: 2650, cls: 'res', d: 'S-HIGH', alpha: 0.3, fromTime: 100, toTime: 300 }]);
    drawLevelLines(d);
    expect(s.texts).toEqual(['S-HIGH']); // 0 -> 80px wide >= 60 -> labeled
    expect(chips).toHaveLength(0); // history segments never chip the axis
  });

  it('a history segment entirely left of the visible window is skipped', () => {
    const s = mk();
    const d = dc(s.ctx, { kl: true });
    d.levels = lv([], [{ px: 2650, cls: 'sup', d: 'POC', alpha: 0.3, fromTime: 10, toTime: 50 }]);
    drawLevelLines(d);
    expect(s.moves).toHaveLength(0);
  });
});

describe('drawLevelLines — time-anchored stack/pull marks + stroke width (2026-07-20)', () => {
  const mk = () => {
    const moves: { x: number; y: number }[] = [];
    const texts: string[] = [];
    const widths: number[] = [];
    const ctx = {
      beginPath() {},
      moveTo(x: number, y: number) {
        moves.push({ x, y });
      },
      lineTo() {},
      closePath() {},
      fill() {},
      stroke() {
        widths.push((this as { lineWidth?: number }).lineWidth ?? 0);
      },
      fillText(t: string) {
        texts.push(t);
      },
      save() {},
      restore() {},
      setLineDash() {},
      strokeStyle: '',
      fillStyle: '',
      font: '',
      textAlign: '',
      lineWidth: 0,
    };
    return { ctx: ctx as unknown as CanvasRenderingContext2D, moves, texts, widths };
  };
  const lvx = (over: Partial<LevelsData>): LevelsData => ({
    kl: [],
    gex: [],
    zg: null,
    cob: [],
    lqm: [],
    lts: [],
    ...over,
  });

  it('far-apart events render individually at their bars; off-window events cull', () => {
    const s = mk();
    const d = dc(s.ctx, { lqm: true });
    d.levels = lvx({
      lqm: [
        { px: 2650, side: 'stack', dv: 12, t: 200 }, // bar 1 (x 10) -> triangle from 5
        { px: 2900, side: 'pull', dv: -9, t: 350 }, // developing bucket -> bar 2, from 15
        { px: 2670, side: 'stack', dv: 5, t: 400 }, // at the next bucket start -> culled
        { px: 2680, side: 'pull', dv: -3, t: 50 }, // before the window -> culled
      ],
    });
    drawLevelLines(d);
    expect(s.moves.map((m) => m.x)).toEqual([5, 15]);
    expect(s.texts).toEqual(['+12', '−9']); // number only — the triangle encodes the side
  });

  it('a same-bar close-price burst clusters into ONE marker with the NET (weighted y)', () => {
    const s = mk();
    const d = dc(s.ctx, { lqm: true });
    d.levels = lvx({
      lqm: [
        { px: 2650, side: 'stack', dv: 30, t: 210 },
        { px: 2652, side: 'pull', dv: -10, t: 220 },
        { px: 2654, side: 'stack', dv: 20, t: 230 },
      ],
    });
    drawLevelLines(d);
    expect(s.moves).toHaveLength(1); // one triangle, not three
    expect(s.moves[0].x).toBe(5); // all in bar 1 -> anchored there
    // |dv|-weighted mean price = (2650*30 + 2652*10 + 2654*20) / 60 ≈ 2651.667; stack tri moveTo y+5.
    expect(s.moves[0].y).toBeCloseTo(2651.667 + 5, 2);
    expect(s.texts).toEqual(['+40']); // the net — same format as a single event
  });

  it('a net-negative mixed cluster renders as PULL with the net', () => {
    const s = mk();
    const d = dc(s.ctx, { lqm: true });
    d.levels = lvx({
      lqm: [
        { px: 2650, side: 'stack', dv: 10, t: 210 },
        { px: 2651, side: 'pull', dv: -25, t: 220 },
      ],
    });
    drawLevelLines(d);
    expect(s.texts).toEqual(['−15']);
    expect(s.moves).toHaveLength(1);
  });

  it('lqmMinSize drops clusters whose NET is below threshold (big offsetting pairs vanish)', () => {
    // operator 2026-07-21 "(net) min size": the threshold gates the displayed NET,
    // not raw events — a +50/−50 pair (each large) nets 0 and is dropped, while a
    // separate +40 cluster survives. Same-bar, far-apart prices → distinct clusters.
    const s = mk();
    const d = dc(s.ctx, { lqm: true });
    d.levels = lvx({
      lqmMinSize: 10,
      lqm: [
        { px: 2650, side: 'stack', dv: 50, t: 210 }, // ┐ same price/bar → one cluster,
        { px: 2650, side: 'pull', dv: -50, t: 220 }, // ┘ net 0 → below 10 → dropped
        { px: 2900, side: 'stack', dv: 40, t: 215 }, // far in price → own cluster, net 40 → kept
      ],
    });
    drawLevelLines(d);
    expect(s.texts).toEqual(['+40']); // only the above-threshold net renders
    expect(s.moves).toHaveLength(1);
  });

  it('lqmMaxMarks caps the DRAWN clusters to the newest N (tiny events cannot starve large marks)', () => {
    // cap is draw-side (post-cluster, post-net) so it counts what is displayed; the
    // oldest surviving cluster is dropped, the rest draw in creation order.
    const s = mk();
    const d = dc(s.ctx, { lqm: true });
    d.levels = lvx({
      lqmMaxMarks: 2,
      lqm: [
        { px: 2650, side: 'stack', dv: 30, t: 210 }, // oldest cluster → dropped by the cap
        { px: 2750, side: 'stack', dv: 40, t: 220 }, // kept
        { px: 2850, side: 'pull', dv: -50, t: 230 }, // newest → kept
      ],
    });
    drawLevelLines(d);
    expect(s.moves).toHaveLength(2); // only 2 of 3 clusters drawn
    expect(s.texts).toEqual(['+40', '−50']); // creation order among the kept; oldest (+30) dropped
  });

  it('LevelLine.w flows to the stroke width (thick high-liquidity lines)', () => {
    const s = mk();
    const d = dc(s.ctx, { kl: true });
    d.levels = lvx({
      kl: [
        { px: 2650, cls: 'res', d: 'A', w: 2 },
        { px: 2660, cls: 'sup', d: 'B' },
      ],
    });
    drawLevelLines(d);
    expect(s.widths).toEqual([2, 1]);
  });
});

/**
 * G7 of `docs/chart-gutter-redesign-plan.md` (`:696-706`), GD9 — the resting sizes leave
 * the label gutter. G6 put the size in the ruled band, so a `RESTING 640` chip in the
 * label column is the same number printed twice, and that column is the scarcest space on
 * the pane.
 *
 * Both halves are asserted in one test on purpose. The absence on its own would pass just
 * as well if COB data stopped reaching the draw pass at all, which is the opposite of what
 * G7 does; and the chip for the key level is asserted alongside it so a `pushGutter` that
 * had stopped working entirely could not read as a pass either.
 */
describe('drawLevelLines + drawRestingBand — resting sizes are out of the gutter (G7)', () => {
  const mk = () => {
    const bars: { x: number; y: number; w: number; h: number }[] = [];
    const texts: string[] = [];
    const ctx = {
      save() {},
      restore() {},
      beginPath() {},
      moveTo() {},
      lineTo() {},
      closePath() {},
      stroke() {},
      fill() {},
      setLineDash() {},
      fillRect(x: number, y: number, w: number, h: number) {
        bars.push({ x, y, w, h });
      },
      fillText(t: string) {
        texts.push(t);
      },
      fillStyle: '',
      strokeStyle: '',
      lineWidth: 0,
      font: '',
      textAlign: '',
    };
    return { ctx: ctx as unknown as CanvasRenderingContext2D, bars, texts };
  };

  it('chips the key level but not the resting blocks, which the band still draws', () => {
    const s = mk();
    const chips: GutterItem[] = [];
    // dc(): hi = 3000, lo = 2000, px2y = identity, so all three levels are in range.
    const d = { ...dc(s.ctx, { kl: true, cob: true }), pushGutter: (g: GutterItem) => chips.push(g) };
    d.levels = {
      kl: [{ px: 2600, cls: 'sup', d: 'A LEVEL' }],
      gex: [],
      zg: null,
      cob: [
        { px: 2650, size: 640 },
        { px: 2700, size: 480 },
      ],
      lqm: [],
      lts: [],
    };
    drawLevelLines(d);
    drawRestingBand(d);
    expect(chips.map((c) => c.cls)).toEqual(['sup']);
    expect(s.bars).toHaveLength(2);
    expect(s.texts).toEqual(['640', '480']);
  });
});

/**
 * The gutter side of DE-42. The compose pass decides, because that is where the gear
 * lives; the draw pass reads one boolean and never learns what a category is. `chip`
 * suppresses the CHIP only, so a suppressed level keeps its line, which is what makes
 * this different from clearing the master toggle.
 */
describe('drawLevelLines — chip: false suppresses the gutter item, not the line', () => {
  const run = (kl: LevelLine[], gex: LevelLine[] = [], zg: LevelLine | null = null) => {
    let strokes = 0;
    const ctx = {
      save() {}, restore() {}, beginPath() {}, moveTo() {}, lineTo() {}, closePath() {},
      fill() {}, fillRect() {}, fillText() {}, setLineDash() {},
      stroke() { strokes += 1; },
      fillStyle: '', strokeStyle: '', lineWidth: 0, font: '', textAlign: '',
    } as unknown as CanvasRenderingContext2D;
    const chips: GutterItem[] = [];
    const d = { ...dc(ctx, { kl: true, gex: true }), pushGutter: (g: GutterItem) => chips.push(g) };
    d.levels = { kl, gex, zg, cob: [], lqm: [], lts: [], vpBand: null };
    drawLevelLines(d);
    return { chips, strokes };
  };

  it('drops a chip: false level from the gutter and keeps every other chip', () => {
    const { chips } = run([
      { px: 2600, cls: 'sup', d: 'SUPPRESSED', chip: false },
      { px: 2700, cls: 'res', d: 'KEPT' },
    ]);
    expect(chips.map((c) => c.d)).toEqual(['KEPT']);
  });

  it('still strokes the suppressed level, so this is not a second master toggle', () => {
    const one = run([{ px: 2600, cls: 'sup', d: 'SUPPRESSED', chip: false }]);
    const two = run([{ px: 2600, cls: 'sup', d: 'SHOWN' }]);
    expect(one.chips).toHaveLength(0);
    expect(one.strokes).toBe(two.strokes);
  });

  it('applies to the GEX walls and to zero-gamma on the same rule', () => {
    const { chips } = run(
      [],
      [{ px: 2670, cls: 'gex', d: 'CALL WALL', chip: false }],
      { px: 2652, cls: 'zg', d: 'ZERO-G', chip: false },
    );
    expect(chips).toHaveLength(0);
  });
});

describe('drawLevelLines — the value-area trio draws dashed (G13)', () => {
  /** Records one entry per stroked line: the dash it was set to and the price it ran at.
   *  `hline` sets the dash, moves to the price's y, then strokes, so pairing them at the
   *  stroke is what ties a dash to the level that asked for it. */
  const dashSpy = () => {
    const lines: { dash: number[]; y: number; stroke: string }[] = [];
    let dash: number[] = [];
    let y = 0;
    const ctx = {
      save() {}, restore() {}, beginPath() {}, lineTo() {}, closePath() {}, fill() {},
      fillRect() {}, fillText() {},
      setLineDash(d: number[]) { dash = d; },
      moveTo(_x: number, yy: number) { y = yy; },
      stroke() { lines.push({ dash, y, stroke: (this as { strokeStyle: string }).strokeStyle }); },
      fillStyle: '', strokeStyle: '', lineWidth: 0, font: '', textAlign: '',
    };
    return { ctx: ctx as unknown as CanvasRenderingContext2D, lines };
  };

  it('dashes POC, VAH and VAL at [4, 4] with NO profile band composed', () => {
    const s = dashSpy();
    const d = dc(s.ctx, { kl: true, gex: true });
    // `vpBand` is absent on purpose: section 7.3 rules the dash unconditional, so this
    // is the case a later deduplication into `vpBand` would break.
    d.levels = {
      kl: [
        { px: 2700, cls: 'res', d: 'VAH', va: 'vah' },
        { px: 2600, cls: 'sup', d: 'POC', va: 'poc' },
        { px: 2500, cls: 'sup', d: 'VAL', va: 'val' },
        { px: 2400, cls: 'sup', d: 'PDL' },
      ],
      gex: [{ px: 2800, cls: 'gex', d: 'CALL WALL' }],
      zg: null,
      cob: [],
      lqm: [],
      lts: [],
    };
    expect(d.levels.vpBand).toBeUndefined();
    drawLevelLines(d);
    // px2y is the identity in `dc()`, so the y IS the price.
    const at = (px: number) => s.lines.find((l) => l.y === px)?.dash;
    expect(at(2700)).toEqual([4, 4]);
    expect(at(2600)).toEqual([4, 4]);
    expect(at(2500)).toEqual([4, 4]);
    // Everything else keeps what it had: key levels solid, GEX at its own [6, 4].
    expect(at(2400)).toEqual([]);
    expect(at(2800)).toEqual([6, 4]);
  });

  it('POC strokes at 0.95 and the two value-area edges stay at 0.55', () => {
    const s = dashSpy();
    const d = dc(s.ctx, { kl: true });
    d.levels = {
      kl: [
        { px: 2700, cls: 'res', d: 'VAH', va: 'vah' },
        { px: 2600, cls: 'sup', d: 'POC', va: 'poc' },
        { px: 2500, cls: 'sup', d: 'VAL', va: 'val' },
        // A liquidity zone that carries its own resting-size alpha keeps it.
        { px: 2450, cls: 'sup', d: '86% · 234', alpha: 0.4 },
      ],
      gex: [], zg: null, cob: [], lqm: [], lts: [],
    };
    drawLevelLines(d);
    // `mix` in `dc()` renders as `rgba(<hex>,<alpha>)`, so the alpha is readable off the
    // stroke style the line was painted with.
    const alphaAt = (px: number) => s.lines.find((l) => l.y === px)?.stroke.split(',').pop();
    expect(alphaAt(2600)).toBe('0.95)');
    expect(alphaAt(2700)).toBe('0.55)');
    expect(alphaAt(2500)).toBe('0.55)');
    expect(alphaAt(2450)).toBe('0.4)');
  });

  it('strokes the trio in the study colours, not in support-against-resistance', () => {
    // Ruling 3 of 2026-08-18. The study gives VAH and VAL `--plot-ink` and POC `--heat-mid`
    // (`gutter-contention.html:1148-1171`), so the trio reads as one object with a centre
    // rather than as two opposing levels. VD13's `cls` colouring is withdrawn with it, and
    // the two prices below prove that: VAL and the plain level share `cls: 'sup'` and must
    // now part company, while VAH sits on the opposite `cls` and joins VAL.
    const s = dashSpy();
    const d = dc(s.ctx, { kl: true });
    d.levels = {
      kl: [
        { px: 2700, cls: 'res', d: 'VAH', va: 'vah' },
        { px: 2600, cls: 'sup', d: 'POC', va: 'poc' },
        { px: 2500, cls: 'sup', d: 'VAL', va: 'val' },
        { px: 2450, cls: 'sup', d: 'PDL' },
      ],
      gex: [], zg: null, cob: [], lqm: [], lts: [],
    };
    drawLevelLines(d);
    // `mix(hex, a)` renders `rgba(<hex>,<alpha>)` here, so the hue is the head of it.
    const hueAt = (px: number) => s.lines.find((l) => l.y === px)?.stroke.split(',')[0].slice(5);
    expect(hueAt(2700)).toBe('#ffffff'); // ink
    expect(hueAt(2600)).toBe('#ffaa00'); // acc
    expect(hueAt(2500)).toBe('#ffffff'); // ink
    expect(hueAt(2450)).toBe('#00ff00'); // bull, untouched: only `va` levels move
  });
});

/**
 * V9 of `docs/vp-dp-sprint-plan.md` (`:583-614`): VAH, POC and VAL are named inside the
 * profile band and give up their label-gutter chips, which leaves that column to GEX HI,
 * PDH, PDL and the session extremes.
 *
 * The exclusion is CONDITIONAL and that is the whole risk in the item. Written
 * unconditionally it passes the first case here and silently loses all three names
 * whenever the band gear is off, since nothing else on the pane says which dashed line is
 * which. That is what the second case is for.
 *
 * Both halves of the first case are asserted together, for the same reason G7's are: the
 * absence alone would pass just as well for a draw pass that had stopped chipping
 * anything, and the tag list alone would pass for one that named them in both places.
 */
describe('drawLevelLines + drawProfileBand: the trio is named in the band (V9)', () => {
  /** Records the fill each name was painted in, the full geometry of every rect, and an
   *  ORDERED op log. The tag is four ruled things and not one: the name, its colour, the
   *  solid backing that punches the hole the dashed line reads through, and the fact that
   *  the name lands on top of that line rather than under it. Only an ordered log can see
   *  the fourth, and only the rect's coordinates can see that the backing is the right
   *  size and in the right place rather than merely present. */
  const tagSpy = () => {
    const texts: string[] = [];
    const inks: string[] = [];
    const rects: { x: number; y: number; w: number; h: number; fill: string }[] = [];
    const ops: string[] = [];
    const ctx = {
      save() {}, restore() {}, beginPath() {}, moveTo() {}, lineTo() {}, closePath() {},
      fill() {}, setLineDash() {}, arc() {},
      stroke() { ops.push('stroke'); },
      fillRect(x: number, y: number, w: number, h: number) {
        rects.push({ x, y, w, h, fill: ctx.fillStyle });
        ops.push('rect');
      },
      fillText(t: string) { texts.push(t); inks.push(ctx.fillStyle); ops.push(`text:${t}`); },
      measureText: (t: string) => ({ width: t.length * 5 }),
      fillStyle: '', strokeStyle: '', lineWidth: 0, font: '', textAlign: '',
    };
    return { ctx: ctx as unknown as CanvasRenderingContext2D, texts, inks, rects, ops };
  };

  const trio = (): LevelLine[] => [
    { px: 2700, cls: 'res', d: 'VAH', va: 'vah' },
    { px: 2650, cls: 'sup', d: 'POC', va: 'poc' },
    { px: 2600, cls: 'sup', d: 'VAL', va: 'val' },
    { px: 2400, cls: 'sup', d: 'PDL' },
  ];

  /** One bin at the POC carrying volume. `profileBandLayout` returns before it builds any
   *  tag when nothing is visible, so the band has to genuinely draw for the first case to
   *  mean anything. `dc()` puts hi and lo at 3000 and 2000, so every price here is in
   *  range on both sides. */
  const band = (): NonNullable<LevelsData['vpBand']> => ({
    bins: [{ price: 2650, volume: 10, delta: 0 }],
    binSize: 10,
    poc: 2650,
    vah: 2700,
    val: 2600,
    tags: true,
  });

  /** Production's own order, which is what `ChartEngine.draw` runs: the band's bars go
   *  under the candles (VD12), the level lines go over them, and the names go last. Calling
   *  these in any other order here would test a pane that does not exist. */
  const run = (vpBand: LevelsData['vpBand']) => {
    const s = tagSpy();
    const chips: GutterItem[] = [];
    const d = { ...dc(s.ctx, { kl: true }), pushGutter: (g: GutterItem) => chips.push(g) };
    d.levels = { kl: trio(), gex: [], zg: null, cob: [], lqm: [], lts: [], vpBand };
    const offered = drawProfileBand(d);
    drawLevelLines(d);
    const tags = drawProfileTags(d, offered);
    return { chips, tags, texts: s.texts, inks: s.inks, rects: s.rects, ops: s.ops };
  };

  it('names them in the band and drops their chips, keeping every other chip', () => {
    const { chips, texts } = run(band());
    expect(chips.map((c) => c.d)).toEqual(['PDL']);
    // Top-down, which is VAL first here and VAH first on a real pane: `dc()` gives an
    // IDENTITY `px2y`, where a higher price is a higher y, and the draw pass sorts by y so
    // that the separation below works whichever way the caller's mapping runs.
    expect(texts).toEqual(['VAL', 'POC', 'VAH']);
  });

  it('gives POC the accent and the other two the plot ink, at full strength', () => {
    // Ruling 3 of 2026-08-18: follow the study. `.ptag` there is `--plot-ink` for VAH and
    // VAL and `--heat-mid` for POC, at full strength, and it applies the 0.55/0.95 to the
    // LINE only (`gutter-contention.html:1160` sets `line.style.opacity`, `:1167` sets only
    // `tag.style.color`). That withdraws VD13's departure, which put the names on `--mid`
    // and coloured them by support-against-resistance. The lines underneath stroke by `va`
    // now, not by `cls`, so the two agree rather than crossing.
    const { inks } = run(band());
    expect(inks).toEqual(['#ffffff', '#ffaa00', '#ffffff']);
  });

  it('paints the backing centred on the name, wider than the text', () => {
    // Not decoration: the backing is what punches the hole the dashed line reads through,
    // which is why the study gives the tag no border. `dc()` is the INLINE arm, where the
    // backing is `bg`, the plot's own ground: there is no band ground on this arm for a hole
    // to be punched in, so the colour that matches what the name sits on is the pane
    // background. Identified by that colour, which no bar can take because every bar fill
    // goes through `mix` and comes back `rgba(...)`, and which the band's own ground cannot
    // take here either because this arm draws no ground at all. Geometry, not presence: a
    // zero-size rect, an uncentred one, or a backing narrower than the name would satisfy a
    // count.
    const { rects, tags } = run(band());
    const backs = rects.filter((r) => r.fill === '#000000');
    expect(backs).toHaveLength(3);
    backs.forEach((r, i) => {
      expect(r.w).toBeGreaterThan(tags[i].text.length * 5); // text width plus the padding
      expect(r.h).toBeGreaterThan(9); // the 9 px face plus a pixel of padding each side
      expect(r.y + r.h / 2).toBeCloseTo(tags[i].y, 5); // centred on the line, per the study
      expect(r.x).toBe(tags[i].x);
    });
  });

  it('paints the backing in the band ground on the reserved arm, which is now the pane ground', () => {
    // The other half of the pair, and D273's arm split is GONE from it. That decision was
    // "the backing matches whichever ground it sits on", and the two arms had two grounds:
    // `bg3` in the reserved column, nothing (so `bg`) in the plot. The operator's ruling puts
    // the column on the chart's own background, so both arms have one ground and the rule
    // that produced two colours now produces one. The rule is unchanged; only its input is.
    //
    // What the case still has to prove is the rule and not the constant, so it asserts the
    // ground and the backings share a fill and that `bg3` is painted NOWHERE. Separated from
    // the ground by WIDTH, exactly as before: the ground spans the band and a backing spans a
    // three-letter name.
    const s = tagSpy();
    const d = { ...dc(s.ctx, { kl: true }), W: 1384, bands: bands(1384, true) };
    d.levels = { kl: trio(), gex: [], zg: null, cob: [], lqm: [], lts: [], vpBand: band() };
    const tags = drawProfileTags(d, drawProfileBand(d));
    const pane = s.rects.filter((r) => r.fill === '#000000');
    expect(pane.filter((r) => r.w === PROFILE_W)).toHaveLength(1); // the band ground
    const backs = pane.filter((r) => r.w < PROFILE_W);
    expect(backs).toHaveLength(3);
    backs.forEach((r, i) => expect(r.x).toBe(tags[i].x));
    expect(s.rects.some((r) => r.fill === '#222222')).toBe(false);
  });

  it('paints the names AFTER the dashed lines, not under them', () => {
    // The study's z-order (`.ptag` z-index 2 over `.pline` z-index 1), and the reason the
    // backing exists at all. The trio's line runs to `profileX1`, which is past the tag on
    // both arms, and it is dashed at the tag's own centre y, so a tag drawn inside the
    // band pass is struck through by the very line it names.
    const { ops } = run(band());
    expect(ops.indexOf('text:POC')).toBeGreaterThan(ops.lastIndexOf('stroke'));
  });

  it('separates two names that would overprint, rather than losing one', () => {
    // The backings are opaque and share one x, so two prices within a tag height destroy
    // one name completely, last drawn wins. VAH and VAL converge on a tight value area at
    // wide vertical ranges, which is exactly what the 24H and 72H lookbacks produce.
    const s = tagSpy();
    const d = { ...dc(s.ctx, { kl: true }), pushGutter: () => {} };
    d.levels = {
      kl: trio(), gex: [], zg: null, cob: [], lqm: [], lts: [],
      vpBand: { ...band(), poc: 2652, vah: 2654, val: 2650, bins: [{ price: 2652, volume: 10, delta: 0 }] },
    };
    const tags = drawProfileTags(d, drawProfileBand(d));
    expect([...tags.map((t) => t.text)].sort()).toEqual(['POC', 'VAH', 'VAL']); // none dropped
    const ys = tags.map((t) => t.y).sort((a, b) => a - b);
    expect(ys[1] - ys[0]).toBeGreaterThanOrEqual(11);
    expect(ys[2] - ys[1]).toBeGreaterThanOrEqual(11);
  });

  it('drops their chips with the band off too, leaving the trio drawn and unnamed', () => {
    // Ruling 6 of 2026-08-18: the trio leaves the label gutter unconditionally, so the
    // exclusion no longer reads the band at all. That makes a state where the three lines
    // are drawn and named nowhere reachable, and it is accepted rather than guarded
    // (`docs/chart-gutter-redesign-plan.md:413` at `0de3030`, was `:407` at `6e0f4be`):
    // it takes two deliberate settings, and the
    // alternative is the column silently refilling behind the operator's own choice.
    const { chips, texts } = run(null);
    expect(chips.map((c) => c.d)).toEqual(['PDL']);
    expect(texts).toEqual([]);
  });

  it('draws no name when the tag toggle is off, and does not give the chips back', () => {
    // R8, the second half of ruling 4. The toggle hides the names the band draws; it is not
    // a route back to the gutter, which ruling 6 closed on its own axis. This is the second
    // of the two deliberate settings the case above names.
    const { chips, texts } = run({ ...band(), tags: false });
    expect(chips.map((c) => c.d)).toEqual(['PDL']);
    expect(texts).toEqual([]);
  });
});

/**
 * The hit index the hover card reads (MH1b, D453). One entry per DRAWN mark — a mark
 * that was culled, gated off or filtered out pushes nothing, so the index and the pixels
 * cannot disagree about what is on screen.
 */
describe('hit index pushes (MH1b)', () => {
  /** A DrawContext whose `pushHit` collects, sharing one array across both LT layers. */
  function withHits(ov: Partial<OverlayFlags>) {
    const s = spyCtx();
    const hits: MarkHit[] = [];
    const d = { ...dc(s.ctx, ov), pushHit: (h: MarkHit) => hits.push(h) };
    return { d, hits, s };
  }

  it('pushes one entry per drawn large-trade bubble, at its centre and drawn radius', () => {
    const { d, hits, s } = withHits({ lt: true });
    const state: LargeTradesState = {
      marks: [
        { ts: 150, tradeId: 'a', price: 2650, volume: 100, side: 'B', threshold: 10 },
        { ts: 250, tradeId: 'b', price: 2651, volume: 25, side: 'S', threshold: 10 },
      ],
      ftIds: new Set(),
      gear: ltGear(),
    };
    makeLargeTradesOverlay(() => state, 'base').draw(d);
    expect(hits).toHaveLength(2);
    expect(hits.map((h) => h.kind)).toEqual(['largeTrade', 'largeTrade']);
    // The pushed radius is the radius that DREW, not a constant: D10 sizes in-pass and
    // a card anchored on a nominal radius would sit off the bubble it describes.
    expect(hits.map((h) => h.r).sort((a, b) => a - b)).toEqual([...s.arcs].sort((a, b) => a - b));
    // A bubble is a disc, so its circumradius IS the radius it drew at and declaring
    // anything larger would steal picks from a neighbouring mark (D468).
    for (const h of hits) expect(h.hitR).toBeCloseTo(h.r, 10);
    expect(hits[0].mark).toBe(state.marks[0]);
  });

  it('pushes NOTHING for a print the gear filtered out', () => {
    const { d, hits } = withHits({ lt: true });
    const state: LargeTradesState = {
      marks: [{ ts: 150, tradeId: 'a', price: 2650, volume: 5, side: 'B', threshold: 10 }],
      ftIds: new Set(),
      gear: ltGear({ minPrintSize: 20 }),
    };
    makeLargeTradesOverlay(() => state, 'base').draw(d);
    expect(hits).toHaveLength(0);
  });

  it('pushes NOTHING when the master toggle is off', () => {
    const { d, hits } = withHits({ lt: false, pins: false });
    const state: LargeTradesState = {
      marks: [{ ts: 150, tradeId: 'a', price: 2650, volume: 100, side: 'B', threshold: 10 }],
      ftIds: new Set(),
      gear: ltGear(),
    };
    makeLargeTradesOverlay(() => state, 'base').draw(d);
    expect(hits).toHaveLength(0);
  });

  it('names each pin kind, so the card can tell an absorption from a sweep', () => {
    const { d, hits } = withHits({ pins: true });
    makePinsOverlay(() => ({
      absorption: [{ ts: 150, price: 2650, side: 'B', volume: 10 }],
      sweeps: [{ ts: 250, price: 2651, side: 'S', volume: 20 }],
      reactions: [{ ts: 150, price: 2652, tier: 'A', role: 'support', state: 'S1_CONFIRMED' }],
      signals: [{ ts: 250, price: 2653, dir: 'B', invalidated: false }],
      bias: [],
      news: [],
      gear: { absorption: true, sweeps: true, reactions: true, signals: true, bias: false, news: true, sizeMode: 'static' },
    })).draw(d);
    expect(hits.map((h) => h.kind)).toEqual(['absorption', 'sweep', 'reaction', 'signal']);
  });

  // MH9 C7, widened at D468. The picker is a disc, so a shape whose corners escape its
  // own radius is unreachable there: a square at r 8 has corners 11.31 out against a hit
  // radius of 11, and in relative mode r reaches 22, where the dead band is 6.11px.
  // EVERY shape declares its circumradius now, not only the ones that escape the slop as
  // well, because the slop is forgiveness OUTSIDE the drawn shape rather than budget for
  // covering it.
  it('declares a hit circumradius for every pin shape, not only the escaping ones', () => {
    const { d, hits } = withHits({ pins: true });
    makePinsOverlay(() => ({
      absorption: [{ ts: 150, price: 2650, side: 'B', volume: 10 }],
      sweeps: [{ ts: 250, price: 2651, side: 'S', volume: 20 }],
      reactions: [{ ts: 150, price: 2652, tier: 'A', role: 'support', state: 'S1_CONFIRMED' }],
      signals: [{ ts: 250, price: 2653, dir: 'B', invalidated: false }],
      bias: [],
      news: [],
      gear: { absorption: true, sweeps: true, reactions: true, signals: true, bias: false, news: true, sizeMode: 'static' },
    })).draw(d);
    const by = Object.fromEntries(hits.map((h) => [h.kind, h.hitR]));
    // STATIC_PX is 8, so the square's corner and the arrow's base corner are both 8√2.
    expect(by.absorption).toBeCloseTo(11.3137, 4);
    expect(by.signal).toBeCloseTo(11.3137, 4);
    // The flag's pennant tip is at (s, s/2), so 8√1.25. It declared nothing under the old
    // rule, because 8.94 already sat inside a hit radius of 11 - which left it 2.06px of
    // forgiveness where every other mark has 3.
    expect(by.reaction).toBeCloseTo(8.9443, 4);
    // Not a control - it fails today too, and it is the arm that pins DECLARED rather
    // than merely correct. The diamond's vertices sit at exactly r, so its circumradius
    // IS r and no hit radius moves; what changes is that the number is stated, because an
    // omission cannot be told apart from a shape nobody thought about.
    expect(by.sweep).toBeCloseTo(8, 4);
  });

  it('keeps an INVALIDATED signal hittable — D75 draws it, so it must be readable', () => {
    const { d, hits } = withHits({ pins: true });
    makePinsOverlay(() => ({
      absorption: [],
      sweeps: [],
      reactions: [],
      signals: [{ ts: 250, price: 2653, dir: 'S', invalidated: true }],
      bias: [],
      news: [],
      gear: { absorption: true, sweeps: true, reactions: true, signals: true, bias: false, news: true, sizeMode: 'static' },
    })).draw(d);
    expect(hits).toHaveLength(1);
    expect(hits[0].kind).toBe('signal');
  });

  /**
   * L3 step 11. Between step 10 and this one the capsule was drawn and unhoverable,
   * which is a sequence rather than a defect: the draw had no hit entry at all.
   *
   * dc() puts H at 400 and padB at 26, so section 4.2's top is 375 and the centre is
   * 375 + 6.5. i2x is i * 10 and ts 200 is the middle of the three bars, so x is 10.
   */
  describe('bias capsules', () => {
    const biasMark: BiasPinLive = {
      ts: 200,
      code: 'BIAS-1',
      side: 'S',
      conviction: 0.71,
      threshold: 0.6,
      levelPrice: 3408,
      reasoning: 'short case 0.71, up from 0.58',
    };

    const drawn = (marks: BiasPinLive[] = [biasMark], gear: Partial<PinsGear> = {}) => {
      const { d, hits } = withHits({ pins: true });
      makePinsOverlay(() => ({
        absorption: [],
        sweeps: [],
        reactions: [],
        signals: [],
        bias: marks,
        news: [],
        gear: pinsGear({ bias: true, ...gear }),
      })).draw(d);
      return hits;
    };

    /** Narrowed, because `MarkHit.mark` is a union and only this member is a group. */
    const groups = (marks: BiasPinLive[] = [biasMark], gear: Partial<PinsGear> = {}) =>
      drawn(marks, gear).flatMap((h) => (h.kind === 'bias' ? [h.mark] : []));

    it('pushes one entry at the capsule, which is a time and never a price', () => {
      const hits = drawn();
      expect(hits).toHaveLength(1);
      expect(hits[0].kind).toBe('bias');
      expect(hits[0].x).toBe(10);
      // 3408 is on the mark and `px2y` here is the identity, so a y read from the level
      // would be 3408. The band is the assertion that the level never becomes a position.
      expect(hits[0].y).toBe(381.5);
    });

    it('states the drawn half-height and the circumradius as two different numbers', () => {
      // D468 split them because `placeCard` reads `r` as the DRAWN size and measures the
      // card gap off the flat edge, while the picker slops outward from `hitR`. One field
      // carrying both is how the old form reached 28px by accident.
      const [h] = drawn();
      expect(h.r).toBe(6.5);
      expect(h.hitR).toBeCloseTo(Math.hypot(9, 6.5), 10);
      // Section 4.2 asks for a 28px target on an 18 x 13 glyph.
      expect(hitRadius(h.hitR ?? h.r) * 2).toBeCloseTo(28.2036, 4);
    });

    it('carries the mark itself, so the card reads the narrative and not a copy of it', () => {
      expect(groups()[0][0]).toBe(biasMark);
    });

    it('pushes NOTHING when the bias gear is off', () => {
      expect(drawn([biasMark], { bias: false })).toHaveLength(0);
    });

    /** L3 step 12. One hit for the group, and the group in the order the card reads. */
    it('pushes ONE entry for a bar, carrying every member newest first', () => {
      // The half a count cannot catch: two hits at one x means the picker returns
      // whichever the loop pushed last, so the card silently describes an emission the
      // trader is not pointing at.
      const older = { ...biasMark, ts: 200, code: 'A' };
      const newer = { ...biasMark, ts: 250, code: 'B' };
      const g = groups([older, newer]);
      expect(g).toHaveLength(1);
      expect(g[0].map((m) => m.code)).toEqual(['B', 'A']);
      // Pushed in the other order, the answer is the same one: time orders the group.
      expect(groups([newer, older])[0].map((m) => m.code)).toEqual(['B', 'A']);
    });

    it('leads the LATER emission when two share a second, whichever order arrives', () => {
      // The producer appends `issued + 1` (`build_signal_code`), so the higher trailing
      // sequence is the later emission, and the lead decides side, colour, conviction,
      // the tether target and the card headline.
      const first = { ...biasMark, ts: 200, code: 'EP280826NY1' };
      const second = { ...biasMark, ts: 200, code: 'EP280826NY2' };
      const lead = ['EP280826NY2', 'EP280826NY1'];

      expect(groups([first, second])[0].map((m) => m.code)).toEqual(lead);
      expect(groups([second, first])[0].map((m) => m.code)).toEqual(lead);
    });

    it('compares the sequence numerically, so a session past nine still orders', () => {
      // Green before the fix too, by luck: ascending lexicographic already puts NY10
      // first. This arm separates a NUMERIC compare from a flipped lexicographic one,
      // which is the mutation this fix invites, and it goes red under that.
      const second = { ...biasMark, ts: 200, code: 'EP280826NY2' };
      const tenth = { ...biasMark, ts: 200, code: 'EP280826NY10' };

      expect(groups([second, tenth])[0].map((m) => m.code)).toEqual([
        'EP280826NY10',
        'EP280826NY2',
      ]);
    });

    it('keeps two bars apart once the capsules clear each other', () => {
      // 20px between bars 0 and 2, against an 18px capsule, so nothing overlaps and each
      // entry holds only its own members. Was ts 200/300 before G4, which is 10px and
      // overlaps by 8: the old spacing asserted separation the screen does not have.
      const marks = [
        { ...biasMark, ts: 100, code: 'A' },
        { ...biasMark, ts: 300, code: 'B' },
      ];
      const hits = drawn(marks);
      expect(hits).toHaveLength(2);
      expect(hits.map((h) => h.x)).toEqual([0, 20]);
      expect(groups(marks).every((g) => g.length === 1)).toBe(true);
    });

    it('merges emissions whose capsules OVERLAP, not merely emissions on one bar', () => {
      // Bar-quantised grouping only sees an exact-bar collision. Neighbouring bars are
      // 10px apart here and 18px capsules cover each other by 8, and at the 1M range a
      // slot is about 1.4px, so a burst is one column hiding several invisible marks and
      // several hit entries the picker cannot tell apart.
      const marks = [
        { ...biasMark, ts: 200, code: 'EP280826NY1' },
        { ...biasMark, ts: 300, code: 'EP280826NY2' },
      ];
      const hits = drawn(marks);
      expect(hits).toHaveLength(1);
      expect(hits[0].x).toBe(10); // the leftmost bar of the cluster, which anchors it
      expect(groups(marks)[0].map((m) => m.code)).toEqual(['EP280826NY2', 'EP280826NY1']);
    });

    it('bounds a cluster at one capsule, so a dense run does not chain into a smear', () => {
      // Every distance is measured from the ANCHOR. Neighbour-to-neighbour would merge
      // bars 0, 1 and 2 into a single mark 20px wide and keep going for as long as the
      // run does; from the anchor, bar 2 clears bar 0 and starts its own.
      const marks = [
        { ...biasMark, ts: 100, code: 'A' },
        { ...biasMark, ts: 200, code: 'B' },
        { ...biasMark, ts: 300, code: 'C' },
      ];
      const hits = drawn(marks);
      expect(hits).toHaveLength(2);
      expect(hits.map((h) => h.x)).toEqual([0, 20]);
      expect(groups(marks).map((g) => g.map((m) => m.code))).toEqual([['B', 'A'], ['C']]);
    });
  });

  /**
   * The news tablet, 11 x 15 in the axis band. Section A.0 of the news-mark plan; the
   * same geometry the draw arms above use, so the centre is 380.5 at x 10.
   */
  describe('news tablets', () => {
    const newsMark: NewsPinLive = {
      ts: 200,
      key: '2026-08-31|13:30|USD|Core CPI m/m',
      kind: 'econ',
      name: 'Core CPI m/m',
      country: 'USD',
      actual: '0.2%',
      forecast: '0.1%',
      previous: '0.1%',
    };

    beforeEach(() => vi.spyOn(Date, 'now').mockReturnValue(350 * 1000));
    afterEach(() => vi.restoreAllMocks());

    const drawn = (pins: NewsPinLive[] = [newsMark], gear: Partial<PinsGear> = {}) => {
      const { d, hits } = withHits({ pins: true });
      makePinsOverlay(() => ({
        absorption: [],
        sweeps: [],
        reactions: [],
        signals: [],
        bias: [],
        news: pins,
        gear: pinsGear(gear),
      })).draw(d);
      return hits;
    };

    /** Narrowed, because `MarkHit.mark` is a union and this member carries a group. */
    const groups = (pins: NewsPinLive[] = [newsMark]) =>
      drawn(pins).flatMap((h) => (h.kind === 'news' ? [h.mark] : []));

    it('pushes one entry at the tablet, which is a time and never a price', () => {
      const hits = drawn();
      expect(hits).toHaveLength(1);
      expect(hits[0].kind).toBe('news');
      expect(hits[0].x).toBe(10);
      // The band's shared hit centre, not the tablet's own 380.5: the two have to agree
      // to a pixel or the overlap resolves on distance instead of on paint order (G1).
      expect(hits[0].y).toBe(381.5);
    });

    it('states the drawn half-height and the tablet circumradius separately', () => {
      // D468. `placeCard` gaps off `r`, the picker slops outward from `hitR`, and an
      // 11 x 15 rect's corners escape its half-height by 1.8px.
      const [h] = drawn();
      expect(h.r).toBe(7.5);
      expect(h.hitR).toBeCloseTo(Math.hypot(5.5, 7.5), 10);
      expect(hitRadius(h.hitR ?? h.r) * 2).toBeCloseTo(24.6011, 4);
    });

    it('carries the group itself, so the card reads the rows and not a copy', () => {
      expect(groups()[0][0]).toBe(newsMark);
    });

    it('pushes NOTHING when the news gear is off', () => {
      expect(drawn([newsMark], { news: false })).toHaveLength(0);
    });

    it('pushes ONE entry for a bar, carrying every member in the drawn order', () => {
      // Two hits at one x means the picker returns whichever was pushed last, so the
      // card silently describes a release the trader is not pointing at.
      const lead = { ...newsMark, ts: 200, key: 'A' };
      const other = { ...newsMark, ts: 250, key: 'B' };
      const g = groups([other, lead]);
      expect(g).toHaveLength(1);
      expect(g[0].map((m) => m.key)).toEqual(['A', 'B']);
    });
  });

  /**
   * Both band marks near enough to cover each other. The tablet draws first and the capsule
   * over it, so the only mark a trader can see across the covered rows is the capsule, and
   * the picker has to return what the paint shows. The marks are a fixed pixel size and the
   * bars are not, so "near enough" is a screen distance and one bar over is inside it at any
   * range a trader actually reads a burst at.
   */
  describe('a tablet and a capsule close enough to cover each other', () => {
    const news: NewsPinLive = {
      ts: 200,
      key: '2026-08-31|13:30|USD|Core CPI m/m',
      kind: 'econ',
      name: 'Core CPI m/m',
      country: 'USD',
      actual: '0.2%',
      forecast: '0.1%',
      previous: '0.1%',
    };
    const bias: BiasPinLive = {
      ts: 200,
      code: 'BIAS-1',
      side: 'S',
      conviction: 0.71,
      threshold: 0.6,
      levelPrice: 3408,
      reasoning: 'short case 0.71, up from 0.58',
    };

    beforeEach(() => vi.spyOn(Date, 'now').mockReturnValue(350 * 1000));
    afterEach(() => vi.restoreAllMocks());

    const both = () => {
      const { d, hits } = withHits({ pins: true });
      makePinsOverlay(() => ({
        absorption: [],
        sweeps: [],
        reactions: [],
        signals: [],
        bias: [bias],
        news: [news],
        gear: pinsGear({ bias: true }),
      })).draw(d);
      return hits;
    };

    it('resolves to the capsule down the whole overlap, not to the tablet under it', () => {
      // 375 is the capsule's top edge, 388 its bottom, 381.5 its centre. D481 answered
      // this by handing the tablet the capsule's centre, so the pair tied and paint order
      // broke the tie; D482 has the covered tablet push nothing at all, which is why the
      // count is 1. The outcome the arm pins is the same one and is now structural.
      const hits = both();
      expect(hits).toHaveLength(1);
      for (const y of [375, 378, 381, 385]) {
        expect(pickHit(hits, 10, y)?.kind).toBe('bias');
      }
    });

    it('still returns the tablet on a bar the capsule does not share', () => {
      // The control. Suppressing news whenever bias exists would pass the arm above and
      // is the wrong fix; the tablet stays reachable wherever it is the only mark.
      const { d, hits } = withHits({ pins: true });
      makePinsOverlay(() => ({
        absorption: [],
        sweeps: [],
        reactions: [],
        signals: [],
        bias: [bias],
        news: [{ ...news, ts: 300 }],
        gear: pinsGear({ bias: true }),
      })).draw(d);
      expect(pickHit(hits, 20, 380)?.kind).toBe('news');
      expect(pickHit(hits, 10, 380)?.kind).toBe('bias');
    });

    /** The same pair with the slot width chosen, which is the thing that decides whether
     *  the capsule covers the tablet. The bias sits on bar 1, the release wherever asked. */
    const atSlot = (px: number, newsTs: number) => {
      const { d, hits } = withHits({ pins: true });
      makePinsOverlay(() => ({
        absorption: [],
        sweeps: [],
        reactions: [],
        signals: [],
        bias: [bias],
        news: [{ ...news, ts: newsTs }],
        gear: pinsGear({ bias: true }),
      })).draw({ ...d, i2x: (i: number) => i * px });
      return hits;
    };

    it('resolves to the capsule one bar over, where it still covers the tablet whole', () => {
      // Stage 6. `bandHitY` equalised the two centres in Y ALONE, so the fix held only for
      // marks sharing a bar. At the 1M range a slot is about 1.4px: the tablet next door is
      // covered to the pixel and still holds the nearer centre, so the right half of a
      // capsule the trader can see opened the card of a release they cannot.
      const hits = atSlot(1.4, 300);
      expect(hits).toHaveLength(1);
      // The capsule spans 1.4 +/- 9 and the tablet 2.8 +/- 5.5, so no part of the tablet is
      // visible. Read at the tablet's own centre, which is where the old rule was worst.
      expect(pickHit(hits, 2.8, 381.5)?.kind).toBe('bias');
      expect(pickHit(hits, 4, 381.5)?.kind).toBe('bias');
    });

    it('leaves a PARTLY covered tablet on its own centre, so the rule is cover not overlap', () => {
      // The control that separates the fix from the obvious over-reach. 5px apart, the
      // capsule reaches 14 and the tablet 15.5, so a sliver of it is visible and it is a
      // mark in its own right. Snapping on any overlap at all would take this arm.
      expect(pickHit(atSlot(5, 300), 15, 381.5)?.kind).toBe('news');
    });

    it('covers to the pixel, so the tablet whose edges MEET the capsule is still under it', () => {
      // The boundary. 3.5px apart is half the difference in the two widths, so the tablet's
      // right edge lands exactly on the capsule's and not one pixel past it. Nothing of the
      // tablet is showing, so nothing of the capsule's span belongs to it.
      expect(pickHit(atSlot(3.5, 300), 7, 381.5)?.kind).toBe('bias');
    });

    it('covers a tablet on EITHER side, because cover is a distance and not a direction', () => {
      // The release before the bias reads the same on screen as the release after it. A rule
      // written on the signed gap would take the bar on one side and leave the other, which
      // is the harder half to notice: the arm above would stay green.
      expect(pickHit(atSlot(1.4, 100), 0, 381.5)?.kind).toBe('bias');
    });

    it('hands a release one bar over to the capsule, not just the one sharing its bar', () => {
      // F2 of the phase review. Cover is keyed by the CAPSULE's bar, because that is the
      // entry the release has to ride out on; keying it by the tablet's leaves the tablet
      // hidden and the capsule empty, so a cross-bar release is invisible AND absent from
      // the card, which is the state before D482 with 3px more lip.
      // budget: the arm exists because the count-and-kind arms above cannot see this.
      const hit = atSlot(1.4, 300)[0];
      if (hit.kind !== 'bias') throw new Error(`expected a bias hit, got ${hit.kind}`);
      expect(hit.under?.map((o) => o.key)).toEqual([news.key]);
    });

    it('leaves the tablet alone when the capsule is not drawn at all', () => {
      // The other control. A centre is only worth hiding under if something is painted
      // there, so the rule has to read the DRAWN capsules and not the wire rows: with the
      // gear off there is one mark in the band and it answers wherever it is pointed.
      const { d, hits } = withHits({ pins: true });
      makePinsOverlay(() => ({
        absorption: [],
        sweeps: [],
        reactions: [],
        signals: [],
        bias: [bias],
        news: [{ ...news, ts: 300 }],
        gear: pinsGear({ bias: false }),
      })).draw({ ...d, i2x: (i: number) => i * 1.4 });
      expect(hits).toHaveLength(1);
      expect(hits[0].kind).toBe('news');
      expect(hits[0].x).toBe(2.8);
    });
  });

  it('pushes one entry per DRAWN stack/pull cluster, carrying the cluster itself', () => {
    const { d, hits } = withHits({ kl: false, gex: false, lqm: true });
    d.levels = {
      kl: [], gex: [], zg: null, cob: [], lts: [],
      // Two events on one bar and one price merge into ONE cluster (screen-space).
      lqm: [
        { px: 2650, side: 'stack', dv: 40, t: 150 },
        { px: 2650, side: 'pull', dv: -10, t: 150 },
        { px: 2900, side: 'stack', dv: 70, t: 250 },
      ],
    };
    drawLevelLines(d);
    expect(hits).toHaveLength(2);
    expect(hits.every((h) => h.kind === 'lqm')).toBe(true);
    const nets = hits.map((h) => (h.kind === 'lqm' ? h.mark.net : NaN)).sort((a, b) => a - b);
    expect(nets).toEqual([30, 70]);
  });

  // D468. The one push site outside `pins.ts`, and it had no reasoning about its shape at
  // all: the triangle's base corners are at (5, 5) against a pushed r of 5, so the 3px
  // slop was covering 2.07px of the mark's own body and leaving 0.93px of forgiveness.
  it('declares the stack/pull triangle circumradius, so its corners keep the full slop', () => {
    const { d, hits } = withHits({ kl: false, gex: false, lqm: true });
    d.levels = {
      kl: [], gex: [], zg: null, cob: [], lts: [],
      lqm: [{ px: 2650, side: 'stack', dv: 40, t: 150 }],
    };
    drawLevelLines(d);
    expect(hits).toHaveLength(1);
    expect(hits[0].hitR).toBeCloseTo(7.0711, 4);
  });

  it('pushes NOTHING for a cluster MIN SIZE dropped', () => {
    const { d, hits } = withHits({ kl: false, gex: false, lqm: true });
    d.levels = {
      kl: [], gex: [], zg: null, cob: [], lts: [],
      // +50/-50 nets to zero: drawn as nothing, so hittable as nothing.
      lqm: [
        { px: 2650, side: 'stack', dv: 50, t: 150 },
        { px: 2650, side: 'pull', dv: -50, t: 150 },
      ],
      lqmMinSize: 10,
    };
    drawLevelLines(d);
    expect(hits).toHaveLength(0);
  });

  // MH4. The clustering is screen-space and happens here, so the pass is the only place
  // the composition exists at all: `net` is a running sum and a finished cluster cannot
  // say whether +140 was one event or thirty offsetting ones.
  const marks = (hits: MarkHit[]) => hits.map((h) => (h.kind === 'lqm' ? h.mark : null));

  it('splits the merged net into the two sides it was built from', () => {
    const { d, hits } = withHits({ kl: false, gex: false, lqm: true });
    d.levels = {
      kl: [], gex: [], zg: null, cob: [], lts: [],
      lqm: [
        { px: 2650, side: 'stack', dv: 40, t: 150 },
        { px: 2650, side: 'pull', dv: -10, t: 150 },
        { px: 2650, side: 'stack', dv: 5, t: 150 },
      ],
    };
    drawLevelLines(d);
    expect(hits).toHaveLength(1);
    expect(marks(hits)[0]).toMatchObject({ net: 35, stackSum: 45, pullSum: -10, count: 3 });
  });

  it('counts per cluster, not across the pass', () => {
    const { d, hits } = withHits({ kl: false, gex: false, lqm: true });
    d.levels = {
      kl: [], gex: [], zg: null, cob: [], lts: [],
      lqm: [
        { px: 2650, side: 'stack', dv: 40, t: 150 },
        { px: 2650, side: 'stack', dv: 40, t: 150 },
        { px: 2900, side: 'pull', dv: -70, t: 150 },
      ],
    };
    drawLevelLines(d);
    expect(marks(hits).map((c) => c?.count)).toEqual([2, 1]);
  });

  // The merge loop takes events in ARRIVAL order, and `composeStackPull` walks its source
  // backwards, so the first event to reach a cluster is not the earliest one in it.
  it('records the earliest and the latest event time, not the first and last to arrive', () => {
    const { d, hits } = withHits({ kl: false, gex: false, lqm: true });
    d.levels = {
      kl: [], gex: [], zg: null, cob: [], lts: [],
      // All three land on bar 1, so they merge; the times are deliberately out of order.
      lqm: [
        { px: 2650, side: 'stack', dv: 40, t: 230 },
        { px: 2650, side: 'stack', dv: 10, t: 210 },
        { px: 2650, side: 'pull', dv: -5, t: 220 },
      ],
    };
    drawLevelLines(d);
    expect(marks(hits)[0]).toMatchObject({ firstT: 210, lastT: 230 });
  });

  // `dynamics.py:443` couples the two — `dominant = "STACKING" if net_impact > 0` — so on
  // real data the sign and the side always agree. Partitioning on the SIGN anyway is what
  // makes `stackSum + pullSum === net` an invariant of this loop rather than a promise the
  // producer keeps: the card shows all three numbers and would otherwise print arithmetic
  // that does not add up.
  it('partitions on the sign of dv, so the two halves always add back to the net', () => {
    const { d, hits } = withHits({ kl: false, gex: false, lqm: true });
    d.levels = {
      kl: [], gex: [], zg: null, cob: [], lts: [],
      lqm: [{ px: 2650, side: 'stack', dv: -10, t: 150 }],
    };
    drawLevelLines(d);
    expect(marks(hits)[0]).toMatchObject({ net: -10, stackSum: 0, pullSum: -10 });
  });
});

/**
 * MH7d, the producers for the band tier. What is pinned is the DRAWN extent, not the
 * level's price: a key level ends at the price axis, a value-area line ends at the
 * profile band's edge, and a resting block is a small rect in the ruled column. A band
 * whose geometry does not match the pixels is a card that opens where nothing is drawn.
 */
describe('band index pushes (MH7d)', () => {
  const B = bands(800, false);
  const AXIS_X = 800 - B.chrome;
  /** Past `PROFILE_MIN_W`, so the profile takes a column of its own. */
  const WIDE_W = 1400;
  /** Deliberately NOT the identity `dc()` hands the rest of this file, and inverted the
   *  way the real one is. With price and pixel equal, a band anchored at the level's
   *  price instead of at its y is indistinguishable from a correct one. Divides by 5 so
   *  every price used here lands on an exact integer. */
  const Y = (v: number) => (3000 - v) / 5;

  /**
   * A DrawContext whose `pushBand` collects. Its own spy rather than `spyCtx`, which
   * records no `setLineDash`: the MH1b arms above never reach `hline` because they run
   * with `kl` and `gex` off, and every arm here is about a line.
   */
  function withBands(ov: Partial<OverlayFlags>, wide = false) {
    const strokes: { x0: number; y0: number; x1: number; y1: number }[] = [];
    const pushed: BandEntry[] = [];
    let at = { x: 0, y: 0 };
    const ctx = {
      save() {},
      restore() {},
      beginPath() {},
      setLineDash() {},
      moveTo(x: number, y: number) {
        at = { x, y };
      },
      lineTo(x: number, y: number) {
        strokes.push({ x0: at.x, y0: at.y, x1: x, y1: y });
      },
      stroke() {},
      fillText() {},
      fillStyle: '',
      strokeStyle: '',
      lineWidth: 0,
      font: '',
      textAlign: '',
    } as unknown as CanvasRenderingContext2D;
    // The wide arm is the only one where a value-area band differs from a plain one:
    // with the profile collapsed inline, `profileX1` IS the plot's right edge, so the
    // two ends coincide and an arm run at 800 px cannot tell them apart.
    const B2 = bands(WIDE_W, true);
    const d = {
      ...dc(ctx, ov),
      ...(wide ? { W: WIDE_W, gut: B2.chrome, bands: B2 } : {}),
      px2y: Y,
      pushBand: (b: BandEntry) => pushed.push(b),
    };
    return { d, pushed, strokes };
  }

  const noLevels = { kl: [], gex: [], zg: null, cob: [], lqm: [], lts: [] } satisfies LevelsData;

  it('pushes one horizontal band per drawn key level, over the line it drew', () => {
    const { d, pushed, strokes } = withBands({ kl: true, gex: false, lqm: false });
    // Measured from mid-window, so the line starts at the bucket holding `fromTime`
    // rather than at the plot edge: a band anchored at 0 would be hoverable across a
    // stretch of chart the level was never drawn on.
    const kl: LevelLine[] = [{ px: 2650, cls: 'sup', d: '86% - 234', fromTime: 200 }];
    d.levels = { ...noLevels, kl };

    drawLevelLines(d);

    // Asserted against the stroke as well as against the numbers, because the two
    // agreeing is the whole property: a band off its pixels cards empty chart.
    expect(strokes).toEqual([{ x0: 10, y0: Y(2650), x1: AXIS_X, y1: Y(2650) }]);
    expect(strokes[0].x0).toBeGreaterThan(0); // premise: the span does start inside
    expect(pushed).toEqual([
      { x0: 10, x1: AXIS_X, y0: Y(2650), y1: Y(2650), axis: 'h', kind: 'level', mark: kl[0] },
    ]);
  });

  it('carries the level row by reference, so the card reads the descriptor the chip prints', () => {
    const { d, pushed } = withBands({ kl: true, gex: false, lqm: false });
    const kl: LevelLine[] = [{ px: 2650, cls: 'res', d: '91% - 80' }];
    d.levels = { ...noLevels, kl };

    drawLevelLines(d);

    expect(pushed[0].mark).toBe(kl[0]);
  });

  it('pushes NOTHING for a level the range culled', () => {
    // Operator order A/D1: outside the candles-fit range a level renders nothing at
    // all, so it must be hittable by nothing.
    const { d, pushed, strokes } = withBands({ kl: true, gex: false, lqm: false });
    d.levels = { ...noLevels, kl: [{ px: 3500, cls: 'sup', d: '' }] };

    drawLevelLines(d);

    expect(strokes).toEqual([]); // premise: nothing drew
    expect(pushed).toEqual([]);
  });

  it('pushes NOTHING for a level whose measured span starts right of the window', () => {
    // `startX` returns null there and the line is skipped while the gutter chip still
    // renders, which is the one case where a chip has no line behind it.
    const { d, pushed, strokes } = withBands({ kl: true, gex: false, lqm: false });
    d.levels = { ...noLevels, kl: [{ px: 2650, cls: 'sup', d: '', fromTime: 400 }] };

    drawLevelLines(d);

    expect(strokes).toEqual([]); // premise: nothing drew
    expect(pushed).toEqual([]);
  });

  it('ends a value-area band at the profile edge, where its line ends', () => {
    // V8: the trio runs across the profile band rather than to the price axis, so a
    // band drawn to `AXIS_X` would card the empty gutter right of the bars.
    const { d, pushed, strokes } = withBands({ kl: true, gex: false, lqm: false }, true);
    d.levels = { ...noLevels, kl: [{ px: 2650, cls: 'sup', d: 'POC', va: 'poc' }] };
    const W = bands(WIDE_W, true);

    drawLevelLines(d);

    expect(W.profileX1).toBeGreaterThan(WIDE_W - W.chrome); // premise: the two ends differ
    expect(strokes[0].x1).toBe(W.profileX1);
    expect(pushed[0]).toMatchObject({ x0: 0, x1: W.profileX1 });
  });

  it('pushes ONE band for a heatline, which draws as many segments', () => {
    const { d, pushed, strokes } = withBands({ kl: true, gex: false, lqm: false });
    d.levels = {
      ...noLevels,
      kl: [
        {
          px: 2650,
          cls: 'sup',
          d: '',
          heat: [
            { t: 100, a: 0.2 },
            { t: 200, a: 0.6 },
            { t: 300, a: 0.9 },
          ],
        },
      ],
    };

    drawLevelLines(d);

    // The level is one thing on screen however many strokes drew it, and three bands
    // stacked on one line would make the nearest-centre tie-break decide at random.
    expect(strokes.length).toBeGreaterThan(1); // premise: this path drew segments
    expect(pushed).toHaveLength(1);
    expect(pushed[0]).toMatchObject({ x0: 0, x1: AXIS_X, y0: Y(2650), y1: Y(2650) });
  });

  it('pushes the GEX walls and the zero gamma line', () => {
    const { d, pushed } = withBands({ kl: false, gex: true, lqm: false });
    const gex: LevelLine[] = [{ px: 2700, cls: 'gex', d: 'CALL WALL' }];
    const zg: LevelLine = { px: 2600, cls: 'zg', d: '' };
    d.levels = { ...noLevels, gex, zg };

    drawLevelLines(d);

    expect(pushed.map((b) => b.mark)).toEqual([gex[0], zg]);
    expect(pushed.map((b) => b.y0)).toEqual([Y(2700), Y(2600)]);
  });

  it('pushes NOTHING when the master toggles are off', () => {
    const { d, pushed, strokes } = withBands({ kl: false, gex: false, lqm: false });
    d.levels = {
      ...noLevels,
      kl: [{ px: 2650, cls: 'sup', d: '' }],
      gex: [{ px: 2700, cls: 'gex', d: '' }],
      zg: { px: 2600, cls: 'zg', d: '' },
    };

    drawLevelLines(d);

    expect(strokes).toEqual([]); // premise: nothing drew
    expect(pushed).toEqual([]);
  });

  it('does NOT push the dimmed history layer, which the spec does not enumerate', () => {
    // A chip-less segment at 0.3 alpha behind the live levels. Carding it would put a
    // hover target on top of every current level the history happens to cross.
    const { d, pushed, strokes } = withBands({ kl: true, gex: false, lqm: false });
    d.levels = {
      ...noLevels,
      hist: [{ px: 2650, cls: 'sup', d: 'OLD', fromTime: 100, toTime: 300 }],
    };

    drawLevelLines(d);

    expect(strokes).toHaveLength(1); // premise: the segment DID draw
    expect(pushed).toEqual([]);
  });

  /** `spyCtx` records `rect`, and the band fills with `fillRect`, so the resting arms
   *  need a spy that captures the rect the draw pass ACTUALLY filled. The band is
   *  asserted against that rect and not against a recomputation of it: the bar's length
   *  is relative to the largest resting size in view and moves every frame. */
  function withRestingBars(cob: { px: number; size: number }[], on = true) {
    const filled: { x: number; y: number; w: number; h: number }[] = [];
    const pushed: BandEntry[] = [];
    const ctx = {
      save() {},
      restore() {},
      fillRect(x: number, y: number, w: number, h: number) {
        filled.push({ x, y, w, h });
      },
      fillText() {},
      fillStyle: '',
      font: '',
      textAlign: '',
    } as unknown as CanvasRenderingContext2D;
    const d = {
      ...dc(ctx, { kl: false, gex: false, lqm: false, cob: on }),
      pushBand: (b: BandEntry) => pushed.push(b),
    };
    d.levels = { ...noLevels, cob };
    drawRestingBand(d);
    return { filled, pushed };
  }

  it('pushes one band per drawn resting block, over the bar it filled', () => {
    const cob = [{ px: 2650, size: 640 }];
    const { filled, pushed } = withRestingBars(cob);

    expect(filled).toHaveLength(1);
    expect(pushed).toHaveLength(1);
    expect(pushed[0]).toMatchObject({
      x0: filled[0].x,
      x1: filled[0].x + filled[0].w,
      y0: filled[0].y,
      y1: filled[0].y + filled[0].h,
      axis: 'h',
      kind: 'cob',
      mark: cob[0],
    });
    // The premise the arm above rests on, stated rather than assumed: the largest size
    // in view gets `MAX_BAR`, right-anchored `RIGHT_INSET` clear of the label gutter.
    expect(filled[0].w).toBe(MAX_BAR);
    expect(filled[0].x + filled[0].w).toBe(B.restX1 - 4);
  });

  it('gives each resting block its own bar and its own row', () => {
    // One block could not pin either half. The largest size in view is the one that
    // gets `MAX_BAR`, so a band taking that constant instead of the bar it drew still
    // lands on it; and the first row is every row when there is only one.
    const cob = [
      { px: 2650, size: 640 },
      { px: 2620, size: 160 },
    ];
    const { filled, pushed } = withRestingBars(cob);

    expect(filled).toHaveLength(2);
    expect(filled[1].w).toBeLessThan(filled[0].w); // premise: the two bars differ
    expect(pushed.map((b) => [b.x0, b.x1])).toEqual([
      [filled[0].x, filled[0].x + filled[0].w],
      [filled[1].x, filled[1].x + filled[1].w],
    ]);
    expect(pushed.map((b) => b.mark)).toEqual(cob);
  });

  it('pushes NOTHING for a resting block the range culled', () => {
    const { filled, pushed } = withRestingBars([{ px: 3500, size: 640 }]);

    expect(filled).toEqual([]);
    expect(pushed).toEqual([]);
  });

  it('pushes NOTHING for the resting blocks when their toggle is off', () => {
    const { pushed } = withRestingBars([{ px: 2650, size: 640 }], false);

    expect(pushed).toEqual([]);
  });
});
