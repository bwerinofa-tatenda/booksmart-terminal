/**
 * Event + signal pins overlay (§5 P4b "Pins"). A registered draw fn in the
 * engine's SINGLE post-price pass (D22 seam — a second synced canvas is
 * FORBIDDEN). Glyph map LOCKED: absorption = square, sweep = diamond, level
 * reaction = flag-triangle (`var(--warn)`), signal = up/down arrow — a BUY is an
 * up-arrow (▲, bull color), a SELL a down-arrow (▼, bear color).
 * Absorption/sweep are side-colored and D10-sizable by volume; reactions/signals
 * have no wire volume → static size. Every drawn pin pushes one entry into the
 * frame's hit index, which is what the hover card reads (MH1b) — this REVERSES the
 * v2.0 rule of no hover tooltips on a canvas mark, per D453; the crosshair and the
 * OHLC readout are unaffected and the card is additive to both.
 * Signal pins ACTIVATE in P9 (SIGNAL_CREATED carries no price;
 * the P9 signal store supplies `entry_price`) — the `signals` array is empty here.
 *
 * D10 is computed IN-PASS from the visible slice (`dc.vb`); zero React/pixel state.
 */

import type { PinsGear, SizeMode } from '../../../store/overlaySettings';
import type { DrawContext, Overlay } from '../engine/types';
import type {
  BiasGroup,
  BiasPinLive,
  EventPinLive,
  NewsGroup,
  NewsPinLive,
  ReactionPinLive,
  SignalPinLive,
} from './data';
import { relativeRadius, visibleIndexForTs } from './format';
import { circumradius } from './hitIndex';
import { getHoveredMark } from '../hoveredMark';

export interface PinsState {
  absorption: readonly EventPinLive[];
  sweeps: readonly EventPinLive[];
  reactions: readonly ReactionPinLive[];
  signals: readonly SignalPinLive[];
  /** Drawn in the bottom pad band at a time only, never at a price. */
  bias: readonly BiasPinLive[];
  /** Also a time and never a price: a release is context, not a level. */
  news: readonly NewsPinLive[];
  gear: PinsGear;
}

const STATIC_PX = 8;
/** The bias capsule, 18 x 13 and FIXED: on a chart where every other mark is sized by
 *  volume, the one that never moves reads as a different kind of object within
 *  seconds. Section 4.2 of the bias-surface plan. */
export const BIAS_W = 18;
export const BIAS_H = 13;
/**
 * The capsule's row within the bottom axis band: under the axis line, over the 3px ticks
 * (F17). Exported for the collision arm in `ChartEngine.test.ts`, which is the only place
 * this row and the crosshair chip's `TIME_CHIP_ROW` are visible at the same time.
 */
export const BIAS_ROW = { offset: 1, height: BIAS_H } as const;
/**
 * The hit centre EVERY mark in the band pushes, whatever its own drawn centre.
 *
 * `pickHit` takes the nearest covering centre and only breaks an exact tie on paint
 * order, so two centres a pixel apart hand the upper rows of the top mark to the one
 * underneath it. Identical centres put the whole overlap on the tie, which is the draw
 * order this file already states: news under, bias over (G1).
 */
function bandHitY(H: number, padB: number): number {
  return H - padB + BIAS_ROW.offset + BIAS_H / 2;
}
/**
 * How near two capsules may sit before they are one mark. The capsule's own width, so
 * the test is exactly whether they overlap. Slot spacing is not fixed the way the mark
 * is: at the 1M range it is about 1.4px, and a bar index cannot see that (G4).
 */
const BIAS_CLUSTER_PX = BIAS_W;
/** The unfilled part of the capsule, behind the conviction fill. */
const BIAS_GROUND_ALPHA = 0.25;
/** The tether at rest: 1px dotted, 18px, rising out of the band (section 4.2). It is the
 *  only part of a bias mark allowed above `H - padB`. */
const BIAS_TETHER = 18;
const BIAS_DASH = [1, 2];
/** The tick where an extended tether ends, so it stops AT a price and not in mid-plot. */
const BIAS_TERMINUS = 9;
/** Alpha for an INVALIDATED signal arrow (D75). Same glyph, same anchor, same
 *  color — only the opacity says "this call is dead". */
const INVALID_ALPHA = 0.35;

/** The news tablet, 11 x 15 in the same axis band as the bias capsule. Taller than wide,
 *  where the capsule is wider than tall, so the two are separable at a glance. */
export const NEWS_W = 11;
export const NEWS_H = 15;
/** The lesser mark's height, for a Medium release: about half a tablet and bottom-aligned
 *  with it, so it stays inside the capsule's rows and never rises into the plot. */
const NEWS_H_LESSER = 8;
/** How far the tablet rises above the band's top edge. Its bottom then aligns with the
 *  capsule's, and the 2px that protrude into the plot are the pinned-to-the-axis cue. */
const NEWS_RISE = 2;
/** The rise a COVERED tablet takes instead, which is the whole of what it keeps. The band
 *  has no spare row (D473 took 14 to 28 for the time chip), so a capsule over a tablet
 *  leaves only the strip above the capsule's own top edge at offset 1. D482. */
const NEWS_LIP = 5;
/** How near a tablet's anchor comes to a capsule's before the capsule covers it whole:
 *  half the difference in their widths, since both are centred on their own anchor. */
const NEWS_COVERED_PX = (BIAS_W - NEWS_W) / 2;
/** How near two tablets may sit before they are one mark. `BIAS_CLUSTER_PX` on the news
 *  mark's own width, so the test is again exactly whether they overlap. */
const NEWS_CLUSTER_PX = NEWS_W;
const NEWS_RADIUS = 2;
const NEWS_GLYPH_PX = 9;
/** The extended hover rule's alpha. Numerically `INVALID_ALPHA` and kept apart from it:
 *  that one says a call is dead, this one keeps a rule over live candles from reading as
 *  a level. The engine has one post-price pass (D22), so the rule cannot draw under them. */
const NEWS_HOVER_RULE_ALPHA = 0.35;
/** Minutes after an event before a missing actual renders as no-print. The scrape's own
 *  retry gives up at 20, so anything shorter calls a print missing while the fetcher is
 *  still working on it. */
const NEWS_NOPRINT_GRACE_MIN = 30;

export type NewsState = 'scheduled' | 'released' | 'noprint' | 'unwatched';

/**
 * What a mark says about its lead: due, printed, never seen, or not watched.
 *
 * Derived per frame from one clock read rather than carried on the wire, because the
 * middle state expires on its own and a snapshot would show a stale one until the next
 * poll landed.
 */
export function newsStateAt(p: NewsPinLive, nowS: number): NewsState {
  // Nothing checks a Medium release for its print (S41), so it is never due or missing.
  if (p.medium === true) return 'unwatched';
  // A headline IS its own print; there is nothing outstanding for it to age out of.
  if (p.kind === 'headline' || p.actual !== null) return 'released';
  return nowS < p.ts + NEWS_NOPRINT_GRACE_MIN * 60 ? 'scheduled' : 'noprint';
}

/** The currency a release belongs to, and the alert glyph for a headline. A currency with
 *  no entry draws no glyph rather than a nearest one: the bare tablet claims only that
 *  something landed on this bar, which is true, and a wrong symbol claims more. */
const NEWS_GLYPHS: Record<string, string> = { USD: '$', EUR: '€', GBP: '£', JPY: '¥' };

function newsGlyph(p: NewsPinLive): string | null {
  if (p.kind === 'headline') return '!';
  if (p.country === null) return null;
  return NEWS_GLYPHS[p.country] ?? null;
}

export function makePinsOverlay(getState: () => PinsState): Overlay {
  return {
    draw(dc) {
      const { absorption, sweeps, reactions, signals, bias, news, gear } = getState();
      // The pins master gates the price pins and the bias capsule. News has its own
      // master, so the tablets draw with this one off.
      const pins = dc.ov.pins;
      if (pins) {
        if (gear.absorption) drawEventPins(dc, absorption, gear.sizeMode, 'absorption');
        if (gear.sweeps) drawEventPins(dc, sweeps, gear.sizeMode, 'sweep');
        if (gear.reactions) drawReactionPins(dc, reactions);
        if (gear.signals) drawSignalPins(dc, signals);
      }
      // The last two are the ones drawn outside the price field, so they compete with
      // none of the pins above for a pixel. They do compete with each other, on any bar
      // carrying both: bias is positional and actionable, news is context, so news goes
      // under and bias draws over it.
      // Both sides are clustered before either one draws, and the pairing is resolved
      // once from the two results: the news pass reads it to know which tablet keeps only
      // a lip, and the bias pass reads it to carry that tablet's release. Neither pass can
      // see the other's clustering, so neither can work it out alone. D482.
      const capsules = pins && gear.bias ? biasGroups(dc.vb, dc.i2x, bias) : null;
      const tablets = dc.ov.news ? newsGroups(dc.vb, dc.i2x, news, dc.lastTs) : null;
      const covered =
        capsules === null || tablets === null ? null : coveredGroups(dc.i2x, capsules, tablets);
      if (tablets !== null) drawNewsPins(dc, tablets, new Set(covered?.values() ?? []));
      if (capsules !== null) drawBiasPins(dc, capsules, covered);
    },
  };
}

/** absorption (square) / sweep (diamond) — side color, D10 by volume. */
function drawEventPins(
  dc: DrawContext,
  pins: readonly EventPinLive[],
  sizeMode: SizeMode,
  kind: 'absorption' | 'sweep',
): void {
  const { ctx: x, vb, colors: C, px2y, i2x, pushHit } = dc;
  const inView: { idx: number; p: EventPinLive }[] = [];
  for (const p of pins) {
    const idx = visibleIndexForTs(vb, p.ts);
    if (idx < 0) continue;
    inView.push({ idx, p });
  }
  if (inView.length === 0) return;
  let maxVol = 1;
  for (const e of inView) if (e.p.volume > maxVol) maxVol = e.p.volume;

  for (const { idx, p } of inView) {
    const X = i2x(idx);
    const Y = px2y(p.price);
    const r = sizeMode === 'relative' ? relativeRadius(p.volume, maxVol) : STATIC_PX;
    x.fillStyle = p.side === 'B' ? C.bull : C.bear;
    x.strokeStyle = C.bg;
    x.lineWidth = 1.5;
    if (kind === 'absorption') {
      x.beginPath();
      x.rect(X - r, Y - r, r * 2, r * 2);
    } else {
      x.beginPath();
      x.moveTo(X, Y - r);
      x.lineTo(X + r, Y);
      x.lineTo(X, Y + r);
      x.lineTo(X - r, Y);
      x.closePath();
    }
    x.fill();
    x.stroke();
    // The square's corner sits at r * SQRT2, outside hitRadius(r) once r passes 7.243.
    // The diamond's vertices are at exactly r, so its circumradius IS r and the number
    // does not move; it is stated anyway, per D468 (MH9 C7).
    const shape = kind === 'absorption' ? 'square' : 'diamond';
    pushHit?.({ x: X, y: Y, r, hitR: circumradius(shape, r), kind, mark: p });
  }
}

/** level reaction — warn flag-triangle (no wire volume → static). */
function drawReactionPins(dc: DrawContext, pins: readonly ReactionPinLive[]): void {
  const { ctx: x, vb, colors: C, px2y, i2x, pushHit } = dc;
  for (const p of pins) {
    const idx = visibleIndexForTs(vb, p.ts);
    if (idx < 0) continue;
    const X = i2x(idx);
    const Y = px2y(p.price);
    const s = STATIC_PX;
    // flag: a pole with a right-pointing pennant.
    x.strokeStyle = C.warn;
    x.lineWidth = 1.5;
    x.beginPath();
    x.moveTo(X, Y - s);
    x.lineTo(X, Y + s);
    x.stroke();
    x.beginPath();
    x.moveTo(X, Y - s);
    x.lineTo(X + s, Y - s / 2);
    x.lineTo(X, Y);
    x.closePath();
    x.fillStyle = C.warn;
    x.fill();
    // The flag hangs to the right of its anchor, but the anchor IS the price, so the
    // hit disc centres there rather than on the pennant's own middle. The pennant tip is
    // the far corner, at s * sqrt(1.25) (D468).
    pushHit?.({ x: X, y: Y, r: s, hitR: circumradius('flag', s), kind: 'reaction', mark: p });
  }
}

/** signal — direction arrow: BUY = up-arrow (▲, bull), SELL = down-arrow (▼, bear).
 *  Same STATIC_PX size + centered (X,Y) anchor + bg-stroke as the retired circle,
 *  so hit-testing / positioning is unchanged (P9 supplies the price).
 *  An INVALIDATED signal draws the SAME arrow at INVALID_ALPHA (D75) — save/restore
 *  around it so the shared post-price pass hands the next overlay alpha=1 back. */
function drawSignalPins(dc: DrawContext, pins: readonly SignalPinLive[]): void {
  const { ctx: x, vb, colors: C, px2y, i2x, pushHit } = dc;
  const s = STATIC_PX;
  for (const p of pins) {
    const idx = visibleIndexForTs(vb, p.ts);
    if (idx < 0) continue;
    const X = i2x(idx);
    const Y = px2y(p.price);
    if (p.invalidated) {
      x.save();
      x.globalAlpha = INVALID_ALPHA;
    }
    x.beginPath();
    if (p.dir === 'B') {
      // up arrow (▲) — apex up, base down.
      x.moveTo(X, Y - s);
      x.lineTo(X + s, Y + s);
      x.lineTo(X - s, Y + s);
    } else {
      // down arrow (▼) — apex down, base up.
      x.moveTo(X, Y + s);
      x.lineTo(X + s, Y - s);
      x.lineTo(X - s, Y - s);
    }
    x.closePath();
    x.fillStyle = p.dir === 'B' ? C.bull : C.bear;
    x.fill();
    x.lineWidth = 1.5;
    x.strokeStyle = C.bg;
    x.stroke();
    if (p.invalidated) x.restore();
    // An invalidated call is dimmed, not erased (D75), so it stays hittable: the card
    // is where the chart says WHY the arrow is dim.
    // Base corners at (+/-s, +/-s), so the arrow escapes its own hit disc exactly as the
    // square does. `s` is STATIC_PX and never volume-sized, so this is always the
    // narrow 0.31px case rather than the square's 6.11px at full size (MH9 C7).
    pushHit?.({ x: X, y: Y, r: s, hitR: circumradius('triangle', s), kind: 'signal', mark: p });
  }
}

/** The stadium outline, centred on (cx, cy). Built from arcs and lines rather than
 *  `roundRect` so the two ends are the same circle the hit circumradius is derived
 *  from, and so the path is one shape for fill, clip and stroke alike. */
function capsulePath(x: CanvasRenderingContext2D, cx: number, cy: number, r: number): void {
  const run = BIAS_W / 2 - r; // the straight section each side of centre
  x.beginPath();
  x.moveTo(cx - run, cy - r);
  x.lineTo(cx + run, cy - r);
  x.arc(cx + run, cy, r, -Math.PI / 2, Math.PI / 2);
  x.lineTo(cx - run, cy + r);
  x.arc(cx - run, cy, r, Math.PI / 2, -Math.PI / 2);
  x.closePath();
}

/**
 * The episode-emission bias mark: a fixed capsule in the bottom pad band, bottom-filled
 * to the conviction, with a side chevron inside.
 *
 * Drawn at a time and never at a price, because an emission is a reading of where the
 * book stands and not a tradeable call (section 4.1). It is never given the accent
 * colour either: gold is this palette's actionable, and withholding it is the single
 * reason a bias mark cannot be misread as a trade.
 */
function drawBiasPins(
  dc: DrawContext,
  capsules: Map<number, BiasGroup>,
  covered: Map<number, NewsGroup> | null,
): void {
  const { ctx: x, colors: C, H, padB, hi, lo, i2x, px2y, mix, pushHit } = dc;
  const r = BIAS_H / 2;
  const top = H - padB + BIAS_ROW.offset;
  const cy = top + r;
  const hovered = getHoveredMark();
  for (const [idx, group] of capsules) {
    const p = group[0];
    const X = i2x(idx);
    const col = p.side === 'B' ? C.bull : C.bear;
    // The level is read off the GROUP LEAD, which is the one the card prints. Culled on
    // the drawn range because `px2y` answers for an off-range price without complaint,
    // and the tether would then run into the axis or off the top of the plot.
    const level = p.code === hovered ? p.levelPrice : null;
    const onScreen = level !== null && level >= lo && level <= hi;
    const tipY = onScreen ? px2y(level) : top - 1 - BIAS_TETHER;
    // Drawn first, so the capsule sits over its own root. Saved and restored around,
    // because a leaked dash would dot every overlay that draws after this pass.
    x.save();
    x.setLineDash(BIAS_DASH);
    x.beginPath();
    x.moveTo(X, top - 1);
    x.lineTo(X, tipY);
    x.strokeStyle = col;
    x.lineWidth = 1;
    x.stroke();
    x.restore();
    if (onScreen) {
      // Solid, so the tether ends AT a price rather than merely stopping in the plot.
      // Restated after the restore rather than inherited: the save that carries the dash
      // carries the stroke style with it, so the colour is gone by here.
      x.strokeStyle = col;
      x.lineWidth = 1;
      x.beginPath();
      x.moveTo(X - BIAS_TERMINUS / 2, tipY);
      x.lineTo(X + BIAS_TERMINUS / 2, tipY);
      x.stroke();
    }
    capsulePath(x, X, cy, r);
    x.fillStyle = mix(col, BIAS_GROUND_ALPHA);
    x.fill();
    if (p.conviction !== null) {
      // Clipped rather than drawn as a rect: a rect would square off the rounded ends
      // at whatever height the conviction lands on.
      const h = BIAS_H * Math.min(Math.max(p.conviction, 0), 1);
      x.save();
      x.beginPath();
      x.rect(X - BIAS_W / 2, top + BIAS_H - h, BIAS_W, h);
      x.clip();
      capsulePath(x, X, cy, r);
      x.fillStyle = col;
      x.fill();
      x.restore();
    }
    capsulePath(x, X, cy, r);
    x.strokeStyle = col;
    x.lineWidth = 1;
    x.stroke();
    drawBiasChevron(x, X, cy, p.side, C.bg);
    // `r` is the half-height and the circumradius reaches the flat end's far corner, so
    // the two differ here more than on any other mark: the capsule is the only one wider
    // than it is tall. D468 keeps them apart because `placeCard` reads `r`.
    const under = covered?.get(idx);
    pushHit?.({
      x: X,
      y: bandHitY(H, padB),
      r,
      hitR: circumradius('capsule', r),
      kind: 'bias',
      mark: group,
      // A tablet this capsule covers pushes no entry of its own, so the card reached
      // from here is the only place that release is legible at all.
      ...(under === undefined ? {} : { under }),
    });
  }
}

/**
 * Emissions in view, gathered by where they DRAW and ordered newest first.
 *
 * The collapse rule for L3 step 12, and it has no precedent in this file: nothing else
 * here clusters. It has to exist because the x axis is bar-quantised, so a burst that a
 * trader reads as three readings minutes apart is one pixel column, drawn as three
 * capsules stacked invisibly and pushed as three hit entries the picker cannot separate.
 */
function biasGroups(
  vb: DrawContext['vb'],
  i2x: DrawContext['i2x'],
  pins: readonly BiasPinLive[],
): Map<number, BiasGroup> {
  const byBar = new Map<number, [BiasPinLive, ...BiasPinLive[]]>();
  for (const p of pins) {
    const idx = visibleIndexForTs(vb, p.ts);
    if (idx < 0) continue;
    const g = byBar.get(idx);
    if (g === undefined) byBar.set(idx, [p]);
    else g.push(p);
  }
  // Then merged in screen space, because a bar index only ever catches an EXACT collision
  // and the capsule is 18px wide against a slot that is not. Measured from the anchor and
  // not from the previous member, which chains for as long as a dense run does; the
  // anchors are then a capsule apart by construction, and each keeps its own leftmost bar.
  // budget: the rule is three decisions and every one of them reads as arbitrary alone.
  const out = new Map<number, [BiasPinLive, ...BiasPinLive[]]>();
  let anchor = 0;
  let cluster: [BiasPinLive, ...BiasPinLive[]] | null = null;
  for (const [idx, g] of [...byBar].sort((a, b) => a[0] - b[0])) {
    if (cluster === null || i2x(idx) - i2x(anchor) >= BIAS_CLUSTER_PX) {
      anchor = idx;
      cluster = g;
      out.set(idx, g);
    } else cluster.push(...g);
  }
  // Sorted, not assumed: the store's order is arrival order, and a hydrate can deliver an
  // older emission after a newer one. The same-second tie breaks on the code's trailing
  // sequence, descending, so the tie agrees with `b.ts - a.ts` instead of opposing it (G3).
  for (const g of out.values()) {
    g.sort((a, b) => b.ts - a.ts || compareCodesNewestFirst(a.code, b.code));
  }
  return out;
}

/** The trailing digit run in an emission code, or null when it ends in none. */
function trailingSeq(code: string): number | null {
  const m = /(\d+)$/.exec(code);
  return m === null ? null : Number(m[1]);
}

/**
 * Emission codes newest first.
 *
 * `build_signal_code` appends `issued + 1`, so the trailing digits rise with issue order
 * and a lexicographic compare would put NY10 ahead of NY2. Falls back to the whole code,
 * still descending, so the order stays total when the digits match or are absent.
 */
function compareCodesNewestFirst(a: string, b: string): number {
  const sa = trailingSeq(a);
  const sb = trailingSeq(b);
  if (sa !== null && sb !== null && sa !== sb) return sb - sa;
  return a < b ? 1 : a > b ? -1 : 0;
}

/** Up for a long case, down for a short one. Stroked in the background colour so it
 *  reads against both the filled and the unfilled part of the capsule. */
function drawBiasChevron(
  x: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  side: 'B' | 'S',
  stroke: string,
): void {
  const w = 3.5;
  const h = side === 'B' ? -2.5 : 2.5;
  x.beginPath();
  x.moveTo(cx - w, cy - h / 2);
  x.lineTo(cx, cy + h / 2);
  x.lineTo(cx + w, cy - h / 2);
  x.strokeStyle = stroke;
  x.lineWidth = 1.5;
  x.stroke();
}

/** The rounded rect, built from lines and arcs rather than `roundRect` for the same
 *  reason `capsulePath` is: one path serves fill and stroke, and the corners are the
 *  ones the `tablet` circumradius is derived from. */
function tabletPath(x: CanvasRenderingContext2D, cx: number, top: number, h: number): void {
  const l = cx - NEWS_W / 2;
  const r = l + NEWS_W;
  const b = top + h;
  const k = NEWS_RADIUS;
  x.beginPath();
  x.moveTo(l + k, top);
  x.lineTo(r - k, top);
  x.arc(r - k, top + k, k, -Math.PI / 2, 0);
  x.lineTo(r, b - k);
  x.arc(r - k, b - k, k, 0, Math.PI / 2);
  x.lineTo(l + k, b);
  x.arc(l + k, b - k, k, Math.PI / 2, Math.PI);
  x.lineTo(l, top + k);
  x.arc(l + k, top + k, k, Math.PI, -Math.PI / 2);
  x.closePath();
}

/**
 * The news mark: a tablet in the time-axis band carrying the lead release's currency.
 *
 * Drawn at a time and never at a price, like the bias capsule, and for a related reason:
 * a release is context for what the book then does, not a level to trade off. It is
 * never given the accent colour either, which is this palette's actionable.
 */
function drawNewsPins(
  dc: DrawContext,
  tablets: Map<number, NewsGroup>,
  covered: ReadonlySet<NewsGroup>,
): void {
  const { ctx: x, colors: C, H, padB, padT, i2x, mix, pushHit } = dc;
  // One clock read per frame, so every mark in the pass agrees about the grace boundary.
  const nowS = Date.now() / 1000;
  const hovered = getHoveredMark();
  for (const [idx, group] of tablets) {
    const p = group[0];
    const X = i2x(idx);
    // A capsule over this tablet takes the band from it: the tablet keeps a lip and gives
    // up its glyph, its badge, its root and its hit entry, and the release rides on the
    // capsule instead. Per-mark rather than per-pass, so the rise moves with it. D482.
    const hidden = covered.has(group);
    // Medium sorts last (`newsKindRank`), so a Medium lead means a bar of Medium only.
    const lesser = p.medium === true;
    // Bottom-aligned and 8px tall, it has no lip above a capsule: covered, it draws nothing.
    if (lesser && hidden) continue;
    const h = lesser ? NEWS_H_LESSER : NEWS_H;
    const top = lesser
      ? H - padB + BIAS_ROW.offset + BIAS_H - h
      : H - padB + BIAS_ROW.offset - (hidden ? NEWS_LIP : NEWS_RISE);
    const cy = top + NEWS_H / 2;
    const state = newsStateAt(p, nowS);
    // The LEAD's key, which is the row the card prints. Matching a member would raise a
    // rule for a release the card says nothing about.
    const isHovered = p.key === hovered;
    // First, so the tablet sits over its own root. The dash is saved and restored around
    // or it would dot every overlay drawing after this pass.
    // The lesser mark has no root at rest. The hover rule is an affordance and stays.
    if (!hidden && (!lesser || isHovered)) {
      x.save();
      x.setLineDash(BIAS_DASH);
      // The rule is an interaction affordance rather than part of the mark, so DECIDED 6's
      // alpha stands whatever the state. The stub IS the root, so it dims with the tablet.
      if (state === 'noprint' && !isHovered) x.globalAlpha = INVALID_ALPHA;
      x.beginPath();
      x.moveTo(X, top - 1);
      x.lineTo(X, isHovered ? padT : top - 1 - BIAS_TETHER);
      x.strokeStyle = isHovered ? mix(C.mid, NEWS_HOVER_RULE_ALPHA) : C.mid;
      x.lineWidth = 1;
      x.stroke();
      x.restore();
    }
    // Saved and restored around the rest of the mark, so the shared pass gets alpha 1 back.
    if (state === 'noprint') {
      x.save();
      x.globalAlpha = INVALID_ALPHA;
    }
    // A covered tablet gets the lip and nothing else, cut rather than painted: the capsule's
    // ground is 25% alpha, so an unclipped one reads as a border around it. Clipped and not
    // shortened, or the bottom corners round where the capsule's edge should cut. D482.
    if (hidden) {
      x.save();
      x.beginPath();
      x.rect(X - NEWS_W / 2 - 1, top - 1, NEWS_W + 2, NEWS_LIP + 1);
      x.clip();
    }
    // One path for both, because a second `tabletPath` would draw the corners twice and
    // the outline is the same shape as the ground.
    tabletPath(x, X, top, h);
    x.fillStyle = state === 'released' ? C.mid : mix(C.mid, BIAS_GROUND_ALPHA);
    x.fill();
    x.strokeStyle = C.mid;
    x.lineWidth = 1;
    x.stroke();
    if (hidden) x.restore();
    // Everything below the lip is the capsule's when one covers this tablet, so a covered
    // tablet draws no glyph and no badge, and pushes nothing the picker could return.
    if (!hidden) {
      const glyph = lesser ? null : newsGlyph(p);
      if (glyph !== null) {
        // Knocked out of a solid tablet, drawn in the ink of a hollow one.
        x.fillStyle = state === 'released' ? C.bg : C.mid;
        x.font = `${NEWS_GLYPH_PX}px ui-monospace, monospace`;
        x.textAlign = 'center';
        // A third of the size below the centre, which is where an alphabetic baseline puts
        // a cap-height glyph's middle. `textBaseline` is left alone: nothing else in this
        // pass sets it, so changing it here would leak into every text drawn after.
        x.fillText(glyph, X, cy + NEWS_GLYPH_PX / 3);
      }
      if (group.length > 1) {
        // Outside the tablet, so it covers no glyph.
        x.fillStyle = C.mid;
        x.font = '8px ui-monospace, monospace';
        x.textAlign = 'left';
        x.fillText(`×${group.length}`, X + NEWS_W / 2 + 1, top + 4);
      }
      // Half-height and circumradius stated separately (D468): `placeCard` gaps the card
      // off the drawn `r`, and the tablet's corners escape that by 1.8px.
      pushHit?.({
        x: X,
        y: bandHitY(H, padB),
        r: NEWS_H / 2,
        hitR: circumradius('tablet', NEWS_H / 2),
        kind: 'news',
        mark: group,
      });
    }
    if (state === 'noprint') x.restore();
  }
}

/**
 * Which capsule covers which tablet whole, keyed by the capsule's bar.
 *
 * One tablet per capsule and one capsule per tablet, which is a property of the two
 * clusterings rather than an assumption about the data: capsule anchors end up a capsule
 * apart and tablet anchors a tablet apart, while cover reaches `NEWS_COVERED_PX`, less
 * than half of either. So the release a capsule carries is a group and never a list.
 */
function coveredGroups(
  i2x: DrawContext['i2x'],
  capsules: Map<number, BiasGroup>,
  tablets: Map<number, NewsGroup>,
): Map<number, NewsGroup> {
  const out = new Map<number, NewsGroup>();
  for (const ci of capsules.keys()) {
    const cx = i2x(ci);
    for (const [ni, g] of tablets) {
      if (Math.abs(i2x(ni) - cx) <= NEWS_COVERED_PX) {
        out.set(ci, g);
        break;
      }
    }
  }
  return out;
}

/**
 * Releases in view, gathered by where they DRAW and ordered so the lead is deterministic.
 *
 * Two things happen here that `biasGroups` has no equivalent of. The order is econ first,
 * then EARLIEST, where bias is newest first: the tablet renders the lead, and on a bar
 * holding a print and the headline about it the print is the news. And an event still in
 * the future is clamped onto the live bar rather than culled, because the payload carries
 * 24 hours ahead and the cull would drop exactly the mark a trader wants most.
 */
function newsGroups(
  vb: DrawContext['vb'],
  i2x: DrawContext['i2x'],
  pins: readonly NewsPinLive[],
  lastTs: number,
): Map<number, NewsGroup> {
  const n = vb.length;
  // The rightmost bar is only the LIVE edge while it is also the newest bar in the buffer.
  // Once the view has scrolled back it is history, and pinning a future release to it would
  // date that release to hours ago. Asked of the VIEW and not of the clock: a clock test
  // also answers no whenever the tape paused, which drops every scheduled mark.
  const live = n > 0 && vb[n - 1].time === lastTs;
  const byBar = new Map<number, [NewsPinLive, ...NewsPinLive[]]>();
  for (const p of pins) {
    let idx = visibleIndexForTs(vb, p.ts);
    // Asked ahead of the index rather than only on a cull, because a one-bar buffer has no
    // spacing to cull with and would otherwise swallow a release a day out onto that bar.
    if (n > 0 && p.ts > vb[n - 1].time) {
      if (!live) continue;
      idx = n - 1;
    } else if (idx < 0) continue;
    const g = byBar.get(idx);
    if (g === undefined) byBar.set(idx, [p]);
    else g.push(p);
  }
  // Then merged in screen space on `biasGroups`' rule, measured from the anchor and not
  // from the previous member. After the clamp, so a scheduled release joins the cluster on
  // the live bar rather than one keyed to a time no bar carries.
  const out = new Map<number, [NewsPinLive, ...NewsPinLive[]]>();
  let anchor = 0;
  let cluster: [NewsPinLive, ...NewsPinLive[]] | null = null;
  for (const [idx, g] of [...byBar].sort((a, b) => a[0] - b[0])) {
    if (cluster === null || i2x(idx) - i2x(anchor) >= NEWS_CLUSTER_PX) {
      anchor = idx;
      cluster = g;
      out.set(idx, g);
    } else cluster.push(...g);
  }
  // Sorted after the merge, not before: a cluster crossing bars arrives in bar order, and
  // the lead is what the tablet renders.
  for (const g of out.values()) {
    g.sort(
      (a, b) =>
        newsKindRank(a) - newsKindRank(b) ||
        a.ts - b.ts ||
        (a.name < b.name ? -1 : a.name > b.name ? 1 : 0),
    );
  }
  return out;
}

/** High release, then headline, then Medium, so a Medium lead means a bar of Medium only. */
function newsKindRank(p: NewsPinLive): number {
  if (p.kind === 'headline') return 1;
  return p.medium === true ? 2 : 0;
}
