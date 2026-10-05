/**
 * Event pins overlay (§5 P4b "Pins"). A registered draw fn in the engine's SINGLE
 * post-price pass (D22 seam: a second synced canvas is FORBIDDEN). Glyph map LOCKED:
 * absorption = square, sweep = diamond, level reaction = flag-triangle (`var(--warn)`).
 * Absorption and sweep are side-colored and D10-sizable by volume; reactions have no
 * wire volume, so their size is static. Every drawn pin pushes one entry into the
 * frame's hit index, which is what the hover card reads (MH1b, D453).
 *
 * D10 is computed IN-PASS from the visible slice (`dc.vb`); zero React/pixel state.
 */

import type { PinsGear, SizeMode } from '../../../store/overlaySettings';
import type { DrawContext, Overlay } from '../engine/types';
import type {
  EventPinLive,
  NewsGroup,
  NewsPinLive,
  ReactionPinLive,
} from './data';
import { relativeRadius, visibleIndexForTs } from './format';
import { circumradius } from './hitIndex';
import { getHoveredMark } from '../hoveredMark';

export interface PinsState {
  absorption: readonly EventPinLive[];
  sweeps: readonly EventPinLive[];
  reactions: readonly ReactionPinLive[];
  /** A time and never a price: a release is context, not a level. */
  news: readonly NewsPinLive[];
  gear: PinsGear;
}

const STATIC_PX = 8;
/**
 * The news tablet's row within the bottom axis band: under the axis line, over the 3px
 * ticks (F17). Exported for the collision arm in `ChartEngine.test.ts`, the only place
 * this row and the crosshair chip's `TIME_CHIP_ROW` are visible at the same time.
 */
export const BAND_ROW = { offset: 1, height: 13 } as const;
/** The hit centre every mark in the band pushes, whatever its own drawn centre. */
function bandHitY(H: number, padB: number): number {
  return H - padB + BAND_ROW.offset + BAND_ROW.height / 2;
}
/** The ground of a tablet that has not printed, behind its outline. */
const NEWS_GROUND_ALPHA = 0.25;
/** The root stub at rest: 1px dotted, 18px, rising out of the band. */
const NEWS_STUB = 18;
const NEWS_DASH = [1, 2];
/** Alpha for a tablet whose release never printed. */
const NEWS_NOPRINT_ALPHA = 0.35;

/** The news tablet, 11 x 15 in the axis band, taller than wide. */
export const NEWS_W = 11;
export const NEWS_H = 15;
/** The lesser mark's height, for a Medium release: about half a tablet and bottom-aligned
 *  with it, so it stays inside the band's row and never rises into the plot. */
const NEWS_H_LESSER = 8;
/** How far the tablet rises above the band's top edge. The 2px that protrude into the
 *  plot are the pinned-to-the-axis cue. */
const NEWS_RISE = 2;
/** How near two tablets may sit before they are one mark: the tablet's own width, so
 *  the test is exactly whether they overlap. */
const NEWS_CLUSTER_PX = NEWS_W;
const NEWS_RADIUS = 2;
const NEWS_GLYPH_PX = 9;
/** The extended hover rule's alpha, which keeps a rule over live candles from reading
 *  as a level. The engine has one post-price pass (D22), so it cannot draw under them. */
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
      const { absorption, sweeps, reactions, news, gear } = getState();
      // The pins master gates the price pins. News has its own master, so the tablets
      // draw with this one off.
      if (dc.ov.pins) {
        if (gear.absorption) drawEventPins(dc, absorption, gear.sizeMode, 'absorption');
        if (gear.sweeps) drawEventPins(dc, sweeps, gear.sizeMode, 'sweep');
        if (gear.reactions) drawReactionPins(dc, reactions);
      }
      // News is the one mark drawn outside the price field, in the axis band.
      if (dc.ov.news) drawNewsPins(dc, newsGroups(dc.vb, dc.i2x, news, dc.lastTs));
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

/** The rounded rect, built from lines and arcs rather than `roundRect`: one path serves
 *  fill and stroke, and the corners are the ones the `tablet` circumradius is derived from. */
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
 * Drawn at a time and never at a price: a release is context for what the book then
 * does, not a level to trade off. It is never given the accent colour either, which is
 * this palette's actionable.
 */
function drawNewsPins(dc: DrawContext, tablets: Map<number, NewsGroup>): void {
  const { ctx: x, colors: C, H, padB, padT, i2x, mix, pushHit } = dc;
  // One clock read per frame, so every mark in the pass agrees about the grace boundary.
  const nowS = Date.now() / 1000;
  const hovered = getHoveredMark();
  for (const [idx, group] of tablets) {
    const p = group[0];
    const X = i2x(idx);
    // Medium sorts last (`newsKindRank`), so a Medium lead means a bar of Medium only.
    const lesser = p.medium === true;
    const h = lesser ? NEWS_H_LESSER : NEWS_H;
    const top = lesser
      ? H - padB + BAND_ROW.offset + BAND_ROW.height - h
      : H - padB + BAND_ROW.offset - NEWS_RISE;
    const cy = top + NEWS_H / 2;
    const state = newsStateAt(p, nowS);
    // The LEAD's key, which is the row the card prints. Matching a member would raise a
    // rule for a release the card says nothing about.
    const isHovered = p.key === hovered;
    // First, so the tablet sits over its own root. The dash is saved and restored around
    // or it would dot every overlay drawing after this pass.
    // The lesser mark has no root at rest. The hover rule is an affordance and stays.
    if (!lesser || isHovered) {
      x.save();
      x.setLineDash(NEWS_DASH);
      // The rule is an interaction affordance rather than part of the mark, so DECIDED 6's
      // alpha stands whatever the state. The stub IS the root, so it dims with the tablet.
      if (state === 'noprint' && !isHovered) x.globalAlpha = NEWS_NOPRINT_ALPHA;
      x.beginPath();
      x.moveTo(X, top - 1);
      x.lineTo(X, isHovered ? padT : top - 1 - NEWS_STUB);
      x.strokeStyle = isHovered ? mix(C.mid, NEWS_HOVER_RULE_ALPHA) : C.mid;
      x.lineWidth = 1;
      x.stroke();
      x.restore();
    }
    // Saved and restored around the rest of the mark, so the shared pass gets alpha 1 back.
    if (state === 'noprint') {
      x.save();
      x.globalAlpha = NEWS_NOPRINT_ALPHA;
    }
    // One path for both, because a second `tabletPath` would draw the corners twice and
    // the outline is the same shape as the ground.
    tabletPath(x, X, top, h);
    x.fillStyle = state === 'released' ? C.mid : mix(C.mid, NEWS_GROUND_ALPHA);
    x.fill();
    x.strokeStyle = C.mid;
    x.lineWidth = 1;
    x.stroke();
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
    if (state === 'noprint') x.restore();
  }
}

/**
 * Releases in view, gathered by where they DRAW and ordered so the lead is deterministic.
 *
 * The order is econ first, then EARLIEST: the tablet renders the lead, and on a bar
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
  // Then merged in screen space, measured from the anchor and not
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
