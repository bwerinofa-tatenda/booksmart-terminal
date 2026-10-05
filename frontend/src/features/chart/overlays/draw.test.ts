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
import { NEWS_H, NEWS_W, makePinsOverlay } from './pins';
import { circumradius, hitRadius, pickHit } from './hitIndex';
import { setHoveredMark } from '../hoveredMark';
import type { NewsPinLive } from './data';
import type { LargeTradesGear, PinsGear } from '../../../store/overlaySettings';

/**
 * Council minor 9. `hitIndex.ts` states the tablet's circumradius as a ratio built from
 * its pixel dimensions, and it cannot import those: `pins.ts` imports IT, and the file is
 * deliberately generic over the wire types. So the same two numbers are written down
 * twice, and re-proportioning the mark leaves the picker covering the shape it used to
 * be, which is a hit area that no longer matches any drawn pixel.
 */
describe('the band marks and the hit index agree on their proportions', () => {
  // The half-height is what every push passes as `r`, so the circumradius has to reach
  // the far corner from there: half a width across and half a height up.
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
  // Every lineTo, which is the only place a path's far edge survives: `moves` holds
  // where a path starts, and a stroke keeps only its last segment.
  const lineTos: { x: number; y: number }[] = [];
  // alpha captured at each fill() — the only way to see the D75 invalidated dim.
  const fillAlphas: number[] = [];
  // ...and the style at each fill, which is how "no accent, ever" is assertable.
  const fillStyles: string[] = [];
  const alphaStack: number[] = [];
  // The clip rect's own numbers. `rects` stays a count for the arms that only ask whether
  // one was drawn.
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
  // L4. A stroked path with its own segment and dash, which is what separates the root stub
  // from the tablet outline drawn at the same x. The dash rides save/restore the way a
  // real context does, so an arm can pin that the stub does not dot everything after it.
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
      lineTos.push({ x, y });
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
    lineTos,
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
    tickSize: 0.1,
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
  ...over,
});

/** One registration, one pass. It was two until 2026-09-04 (`base` under the pins,
 *  `ft` over them, D77), which went with the follow-through star it existed to keep
 *  visible. */
function drawLt(
  state: LargeTradesState,
  ov: Partial<OverlayFlags>,
  colorOverrides: Partial<ChartTokens> = {},
  s = spyCtx(),
) {
  makeLargeTradesOverlay(() => state).draw(dc(s.ctx, ov, colorOverrides));
  return s;
}

describe('largeTrades overlay (D10)', () => {
  it('respects the master toggle (ov.lt=false → no draw)', () => {
    const s = drawLt(
      {
        marks: [{ ts: 150, tradeId: 'a', price: 2650, volume: 100, side: 'B', threshold: 10 }],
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
        gear: ltGear({ sizeMode: 'static', staticPx: 9 }),
      },
      { lt: true },
    );
    expect(s.arcs[0]).toBe(9);
  });

  it('draws NO star on any print — the bubble is the whole mark (operator 2026-09-04)', () => {
    // Ledger 2.41: anchored where the star could first be seen, follow-through carries no
    // forward edge on any product, and it names the first print of a burst rather than the
    // largest. So the overlay emits no path of its own, for any print.
    const s = drawLt(
      {
        marks: [{ ts: 150, tradeId: 'a', price: 2650, volume: 100, side: 'B', threshold: 10 }],
        gear: ltGear(),
      },
      { lt: true },
    );
    expect(s.arcs).toEqual([22]); // the bubble, drawn exactly once
    expect(s.moves).toHaveLength(0); // no star path
  });

  // The z-order this overlay lands in is NOT asserted here. D77's two-layer split went
  // with the follow-through star (2026-09-04), and what replaced it is a registration
  // ORDER in `useOverlayData.ts`, which a test composing its own draw calls cannot see:
  // it would assert the order it just chose. The seam test lives in
  // `useOverlayData.hydrate.test.tsx`, driven through the hook's own `registerOverlay`.
});

const pinsGear = (over: Partial<PinsGear> = {}): PinsGear => ({
  absorption: true,
  sweeps: true,
  reactions: true,
  bias: false,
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
      news: [],
      gear: pinsGear(),
    })).draw(dc(s.ctx, { pins: false }));
    expect(s.rects).toBe(0);
    expect(s.arcs).toHaveLength(0);
  });

  it('absorption → square (rect); per-type gating', () => {
    const s = spyCtx();
    makePinsOverlay(() => ({
      absorption: [{ ts: 150, price: 2650, side: 'B', volume: 100 }],
      sweeps: [{ ts: 250, price: 2651, side: 'S', volume: 20 }],
      reactions: [],
      news: [],
      gear: pinsGear({ sweeps: false, reactions: false }),
    })).draw(dc(s.ctx, { pins: true }));
    expect(s.rects).toBe(1); // one absorption square
    expect(s.arcs).toHaveLength(0); // no pin here is a circle
    expect(s.moves).toHaveLength(0); // the gated-off sweep draws no diamond
  });

  /**
   * The news tablet (news-mark plan A.0). dc() puts H at 400 and padB at 26, so the
   * band row's top is 375 and the tablet rises 2px above it to 373; it is 11 x 15, so
   * its centre is 380.5 and its bottom edge is 388, the row's own bottom.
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
      ov: Partial<OverlayFlags> = { pins: true },
      over: Partial<DrawContext> = {},
    ) => {
      const s = spyCtx();
      makePinsOverlay(() => ({
        absorption: [],
        sweeps: [],
        reactions: [],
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
      // Gold is this palette's actionable and news is context.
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

    it('honours its own switch and the view cull, and ignores the pins master', () => {
      expect(corners(drawNews([econ()], {}, { pins: true, news: false }))).toHaveLength(0);
      // News is context on the time axis, so it draws with the price pins switched off.
      expect(corners(drawNews([econ()], {}, { pins: false }))).toHaveLength(4);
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
      // Neighbouring bars are 10px apart here against an 11px tablet, so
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

    it('centres the glyph in the tablet, not in the band row below it', () => {
      // The tablet rises above the band row, so the glyph is centred on the tablet's own box
      // and not on the row.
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
     * A Medium release, stored for the chart only. Nothing checks it for a print, so the
     * mark is smaller and hollow, carries no glyph, and has no root until it is hovered.
     */
    describe('a Medium release draws the lesser mark', () => {
      const LESSER_TOP = 380;
      const medium = (over: Partial<NewsPinLive> = {}): NewsPinLive =>
        econ({ key: 'M', name: 'Trade Balance', medium: true, ...over });

      it('is 11 by 8 and ends on the edge a tablet ends on', () => {
        // Top at 380 and the right edge running down to 386, two short of the bottom at
        // 388 for the corner. A tablet starts at 373 and runs down to the same 386.
        const s = drawNews([medium()]);
        expect(corners(s)).toHaveLength(4);
        expect(s.moves).toContainEqual({ x: 10 - 11 / 2 + 2, y: LESSER_TOP });
        expect(s.lineTos).toContainEqual({ x: 10 + 11 / 2, y: 388 - 2 });
        expect(drawNews([econ()]).lineTos).toContainEqual({ x: 10 + 11 / 2, y: 388 - 2 });
      });

      it('is hollow at full opacity whatever its age, and carries no glyph', () => {
        // Past the grace a High release with no print dims. This one was never due.
        at(200 + GRACE_S + 1);
        const s = drawNews([medium()]);
        expect(s.fillStyles).toEqual(['rgba(#999999,0.25)']);
        expect(s.fillAlphas).toEqual([1]);
        expect(s.texts).toEqual([]);
      });

      it('has no root at rest, and raises the full rule when hovered', () => {
        expect(tether(drawNews([medium()]))).toHaveLength(0);
        setHoveredMark('M');
        const t = tether(drawNews([medium()]));
        expect(t).toHaveLength(1);
        expect(t[0].from).toEqual({ x: 10, y: LESSER_TOP - 1 });
        expect(t[0].to).toEqual({ x: 10, y: 18 }); // padT: the top of the plot
      });

      it('badges a bar of two with the count and nothing else', () => {
        const s = drawNews([medium(), medium({ ts: 250, key: 'M2' })]);
        expect(corners(s)).toHaveLength(4);
        expect(s.texts).toEqual(['×2']);
      });

      it('stays hoverable, at the centre every band mark shares', () => {
        const hits: MarkHit[] = [];
        drawNews([medium()], {}, { pins: true }, { pushHit: (h: MarkHit) => hits.push(h) });
        expect(hits.map((h) => [h.kind, h.x, h.y])).toEqual([['news', 10, 381.5]]);
      });

      it('gives the bar to a High release that shares it, whichever is earlier', () => {
        // The mark renders the lead, so a Medium lead would shrink a High release's tablet.
        for (const pair of [
          [medium({ ts: 200 }), econ({ ts: 250 })],
          [econ({ ts: 250 }), medium({ ts: 200 })],
        ]) {
          const s = drawNews(pair);
          expect(s.moves).toContainEqual({ x: 10 - 11 / 2 + 2, y: TOP });
          expect(s.texts[0]).toBe('$');
        }
      });

      it('gives the bar to a headline that shares it', () => {
        const s = drawNews([medium({ ts: 200 }), headline({ ts: 250 })]);
        expect(s.moves).toContainEqual({ x: 10 - 11 / 2 + 2, y: TOP });
        expect(s.texts[0]).toBe('!');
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

  it('per-line alpha reaches the stroke; default 0.55 otherwise', () => {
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

describe('drawLevelLines \u2014 history segments (2026-07-19)', () => {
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
        // A line carrying its own alpha keeps it against the value-area defaults.
        { px: 2450, cls: 'sup', d: 'PDL', alpha: 0.4 },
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
  /** A DrawContext whose `pushHit` collects into one array. */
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
      gear: ltGear(),
    };
    makeLargeTradesOverlay(() => state).draw(d);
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
      gear: ltGear({ minPrintSize: 20 }),
    };
    makeLargeTradesOverlay(() => state).draw(d);
    expect(hits).toHaveLength(0);
  });

  it('pushes NOTHING when the master toggle is off', () => {
    const { d, hits } = withHits({ lt: false, pins: false });
    const state: LargeTradesState = {
      marks: [{ ts: 150, tradeId: 'a', price: 2650, volume: 100, side: 'B', threshold: 10 }],
      gear: ltGear(),
    };
    makeLargeTradesOverlay(() => state).draw(d);
    expect(hits).toHaveLength(0);
  });

  it('names each pin kind, so the card can tell an absorption from a sweep', () => {
    const { d, hits } = withHits({ pins: true });
    makePinsOverlay(() => ({
      absorption: [{ ts: 150, price: 2650, side: 'B', volume: 10 }],
      sweeps: [{ ts: 250, price: 2651, side: 'S', volume: 20 }],
      reactions: [{ ts: 150, price: 2652, tier: 'A', role: 'support', state: 'S1_CONFIRMED' }],
      news: [],
      gear: { absorption: true, sweeps: true, reactions: true, bias: false, sizeMode: 'static' },
    })).draw(d);
    expect(hits.map((h) => h.kind)).toEqual(['absorption', 'sweep', 'reaction']);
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
      news: [],
      gear: { absorption: true, sweeps: true, reactions: true, bias: false, sizeMode: 'static' },
    })).draw(d);
    const by = Object.fromEntries(hits.map((h) => [h.kind, h.hitR]));
    // STATIC_PX is 8, so the square's corner is 8√2.
    expect(by.absorption).toBeCloseTo(11.3137, 4);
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

    it('pushes NOTHING when the news master is off', () => {
      const { d, hits } = withHits({ pins: true, news: false });
      makePinsOverlay(() => ({
        absorption: [],
        sweeps: [],
        reactions: [],
        news: [newsMark],
        gear: pinsGear(),
      })).draw(d);
      expect(hits).toHaveLength(0);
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
