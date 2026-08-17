/**
 * The volume + delta profile band — layout only, no canvas and no DOM, so the whole
 * of the ruled geometry is testable. V6 draws what this returns.
 *
 * Arrangement (§4.3 of `docs/vp-dp-sprint-plan.md`, option A):
 *
 *   | plot .......... | delta 40 | volume 65 | price axis 74 | ...
 *                       ^zero at              ^bars right-anchored here,
 *                        the sub-band centre   growing left
 *
 * The three rules that are decisions rather than arithmetic, each with the reason it
 * cannot be changed without changing the decision:
 *
 * - **VD3, one shared scale.** Both profiles use `0.9 * VOL_W / maxVolume`, taken over
 *   the whole profile rather than over the bins that survive the price cull, so the
 *   scale does not move when the pane is panned or zoomed. The two bars sit on the same
 *   row and a trader compares their lengths, so normalising the delta by its own maximum
 *   would make that comparison a lie and would draw a balanced session as a large lean.
 *   The cost is accepted: a genuinely balanced session draws a nearly flat delta profile,
 *   which is the true reading. A delta bar past `DELTA_HALF_MAX` clips.
 * - **VD4, the sign is structural.** Positive delta grows right from the zero rule and
 *   negative grows left, so the greyscale toggle has nothing to carry: the sign was
 *   never in the colour. That is what makes C3 safe, and it is why the toggles below
 *   touch `tone` and nothing else.
 * - **VD13, no new tokens.** `tone` names a `ChartTokens` key and the alpha follows
 *   from `strong`, so the draw half resolves the theme at draw time (D25: tokens are
 *   never cached). The study's `--heat-*`, `--bid` and `--ask` do not exist here.
 *
 * The proportions (0.74 of the row, 0.88 for the POC row, 0.9 of the sub-band, the tag
 * 5 px in from the sub-band's left edge) are carried from the layout study
 * (`docs/gutter-contention.html:360`, `:365`, `:367`, `:1129`) as the study's values,
 * not as rulings of their own.
 */

import { PROFILE_W } from './bands';
import type { DrawContext } from './types';
import type { VpBin } from '../overlays/data';

/** Volume sub-band width (px) — the right half of the ruled 105 px band. */
export const VOL_W = 65;
/** Delta sub-band width (px) — the left half, with the zero rule at its centre. */
export const DELTA_W = 40;
/** Longest delta bar (px). Ruled at 18 in §4.3 and again in VD3, so it is a literal and
 *  not `DELTA_W / 2` less a margin. Note that it leaves 2 px inside the sub-band's 20 px
 *  half, so a clipped bar does NOT touch the sub-band boundary the way VD3's rationale
 *  describes; nothing here strokes an edge either, so the clip is legible only as a run
 *  of bars at one length. Closing that gap means changing VD3, not this constant. */
export const DELTA_HALF_MAX = 18;
/** Longest volume bar, as a share of its sub-band (study `:1129`). */
const VOL_FILL = 0.9;
/** Bar height as a share of the row extent, and the taller POC row (study `:360`, `:365`). */
const ROW_FILL = 0.74;
const POC_ROW_FILL = 0.88;
/** Tag inset from the volume sub-band's left edge (study `.ptag { left: 5px }`). */
const TAG_INSET = 5;
/** Fill alpha inside the value area and outside it (VD13, study `:363-364`). */
const STRONG_ALPHA = 1;
const WEAK_ALPHA = 0.34;
/** VD6's "at reduced alpha", as the study's own ratio between its overlay and band
 *  variants (`:1134`, `.5` against `.85`). It multiplies the two value-area alphas on the
 *  IN-PLOT arm only, where the bars cross the candles and have to recede behind them; the
 *  reserved column has nothing behind them and takes them at full strength. Applying it on
 *  both arms costs more than brightness, which is why V7 made it conditional: the value
 *  area is drawn in the alpha and in nothing else (VD13), so the factor compresses 1.0
 *  against 0.34 into 0.6 against 0.204 and flattens the distinction the band exists for. */
const INLINE_ALPHA = 0.6;
/** Tag backing, from the study's `.ptag` (`padding: 1px 4px`, `:372`). Two of that rule's
 *  values are deliberately NOT carried: the `.06em` tracking, because canvas has no cheap
 *  equivalent and `letterSpacing` is not in the 2D context this engine draws through, and
 *  the 3 px radius, because a rounded corner on an 11 px box costs a path per tag per
 *  frame and is not visible at that size. */
const TAG_PAD_X = 4;
const TAG_PAD_Y = 1;

/** A `ChartTokens` key. The draw half reads `dc.colors[tone]` and applies the alpha
 *  that `strong` implies (VD13: 1.0 inside the value area, 0.34 outside). */
export type ProfileTone = 'acc' | 'mid' | 'ink' | 'bull' | 'bear';

export interface ProfileBandRect {
  x: number;
  y: number;
  w: number;
  h: number;
  kind: 'vol' | 'delta';
  /** Inside the value area — full alpha against 0.34 outside (study `:363-364`). */
  strong: boolean;
  /** Delta lean. Volume bars are unsigned and carry 0 rather than a borrowed lean. */
  sign: -1 | 0 | 1;
  tone: ProfileTone;
}

/** One of the three level names, drawn inside the band by V9 rather than in the
 *  label gutter. `kind` carries the colour choice (POC in its own colour). */
export interface ProfileTag {
  x: number;
  y: number;
  text: 'VAH' | 'POC' | 'VAL';
  kind: 'vah' | 'poc' | 'val';
}

export interface ProfileBandInput {
  /** The band slot, in canvas coordinates. The gutter redesign publishes it and the draw
   *  half below picks the arm's right edge out of `bands()`. Only the right edge and the
   *  vertical extent are read: the sub-band split is in px from the right edge, not a
   *  share of the width, because the 105 px is ruled. Both `x` and `w` are load-bearing,
   *  since the right edge is their sum. */
  band: { x: number; y: number; w: number; h: number };
  bins: readonly VpBin[];
  /** House bin width (cluster_ticks × tick_size) — one bin's price extent. */
  binSize: number;
  poc: number;
  vah: number;
  val: number;
  /** Visible price range. A bin or a level outside it renders NOTHING rather than
   *  clamping to a pane edge (operator order A/D1, `levelsOverlay.ts:10-12`). */
  lo: number;
  hi: number;
  px2y: (price: number) => number;
  vpGrey: boolean;
  vpDeltaGrey: boolean;
}

export interface ProfileBandLayout {
  bars: ProfileBandRect[];
  /** x of the 1 px vertical zero rule the delta bars grow away from. */
  zeroRuleX: number;
  tags: ProfileTag[];
}

export function profileBandLayout(input: ProfileBandInput): ProfileBandLayout {
  const { band, bins, binSize, poc, vah, val, lo, hi, px2y, vpGrey, vpDeltaGrey } = input;
  const right = band.x + band.w;
  const zeroRuleX = right - VOL_W - DELTA_W / 2;
  const inRange = (v: number) => v >= lo && v <= hi;

  const visible = bins.filter((b) => b.volume > 0 && inRange(b.price));
  const bars: ProfileBandRect[] = [];
  const tags: ProfileTag[] = [];
  if (visible.length === 0) return { bars, zeroRuleX, tags };

  // The scale is set over the WHOLE profile, not over what survived the cull. VD3's
  // "maximum in the window" is the lookback window (§4.2), which is what the bins are;
  // the cull is a separate rule about what may be painted. Reading it off `visible`
  // instead reflows every bar on a vertical pan, so a bar's length would mean something
  // different at each scroll position and the POC bar would reach full length only while
  // the POC happened to be on screen.
  let maxVolume = 0;
  for (const b of bins) if (b.volume > maxVolume) maxVolume = b.volume;
  // Guarded rather than assumed: `visible` is non-empty and every member has volume > 0,
  // so this cannot be zero today, and a silent Infinity if that ever changes would put
  // every bar off-canvas with nothing raising.
  const perContract = maxVolume > 0 ? (VOL_FILL * VOL_W) / maxVolume : 0;

  for (const bin of visible) {
    const isPoc = bin.price === poc;
    const strong = bin.price >= val && bin.price <= vah;
    const { y, h } = row(bin.price, binSize, px2y, band, isPoc);

    const volW = bin.volume * perContract;
    bars.push({
      x: right - volW,
      y,
      w: volW,
      h,
      kind: 'vol',
      strong,
      sign: 0,
      tone: vpGrey ? (isPoc ? 'ink' : 'mid') : 'acc',
    });

    if (bin.delta === 0) continue; // no direction to draw it in
    const deltaW = Math.min(DELTA_HALF_MAX, Math.abs(bin.delta) * perContract);
    const positive = bin.delta > 0;
    bars.push({
      x: positive ? zeroRuleX : zeroRuleX - deltaW,
      y,
      w: deltaW,
      h,
      kind: 'delta',
      strong,
      sign: positive ? 1 : -1,
      tone: vpDeltaGrey ? 'ink' : positive ? 'bull' : 'bear',
    });
  }

  const tagX = right - VOL_W + TAG_INSET;
  for (const [price, text, kind] of [
    [vah, 'VAH', 'vah'],
    [poc, 'POC', 'poc'],
    [val, 'VAL', 'val'],
  ] as const) {
    if (inRange(price)) tags.push({ x: tagX, y: px2y(price), text, kind });
  }

  return { bars, zeroRuleX, tags };
}

/**
 * Draw the band, in the pre-price layer (VD12). Called immediately before
 * `drawLevelLines` so the dashed VAH/POC/VAL lines stay visible across it and the bars
 * sit behind the candles, which reads better than over them. A registered overlay would
 * do neither: those draw after the candles.
 *
 * Both forms now. Phase A had only the in-plot one, because `GUT = 136` and the ruled band
 * plus the 74 px axis needs 179; the gutter redesign's G4 made the chrome 274 and 379, so
 * the room the wide arm reserves exists and `bands()` publishes its edges. The rect is the
 * only thing that moves between the two, which is why `profileBandLayout` reads it as an
 * argument and is untouched by this.
 *
 * `profileInline` is the arm, and it decides which right edge the bars anchor to: the
 * plot's when the profile is an overlay across the candles, the reserved column's when it
 * has one of its own. Deriving the in-plot form from `gut` rather than from `plotW` was
 * the same pixel until G4 and is not any more, since `gut` grows by the 105 the wide arm
 * reserves; that is F1 of `docs/chart-gutter-redesign-g1-g4-review.md`, where the column
 * was reserved, left empty, and the profile went on painting over the candles.
 */
export function drawProfileBand(dc: DrawContext): ProfileTag[] {
  const { ctx: x, H, bands: b, padT, padB, hi, lo, px2y, colors: C, mix, levels, ov } = dc;
  // The band is a KEY LEVELS sub-toggle, so it answers to that master the same way every
  // other consumer of the gear does (`levelsOverlay.ts:76`). Without this it survives the
  // toggle a trader uses to clear the chart.
  if (!ov.kl) return [];
  const spec = levels?.vpBand;
  if (!spec) return [];

  const right = b.profileInline ? b.plotW : b.profileX1;
  // Read before the bar loop, which shadows `b` with a rect of its own.
  const alpha = b.profileInline ? INLINE_ALPHA : 1;
  const band = { x: right - PROFILE_W, y: padT, w: PROFILE_W, h: H - padB - padT };
  const { bars, zeroRuleX, tags } = profileBandLayout({
    band,
    bins: spec.bins,
    binSize: spec.binSize,
    poc: spec.poc,
    vah: spec.vah,
    val: spec.val,
    lo,
    hi,
    px2y,
    vpGrey: spec.grey,
    vpDeltaGrey: spec.deltaGrey,
  });
  if (bars.length === 0) return [];

  for (const b of bars) {
    x.fillStyle = mix(C[b.tone], (b.strong ? STRONG_ALPHA : WEAK_ALPHA) * alpha);
    x.fillRect(b.x, b.y, b.w, b.h);
  }
  // The zero rule last, so it reads as one continuous line rather than as the gaps
  // between the delta bars that cross it.
  x.fillStyle = mix(C.line, alpha);
  x.fillRect(zeroRuleX, band.y, 1, band.h);

  // The names are NOT drawn here. They are handed back for `drawProfileTags`, which the
  // engine calls after `drawLevelLines`; see that function for why the split exists.
  // A profile that carries a provenance marker keeps its gutter chips instead, so it
  // returns no tags at all rather than being named twice.
  return spec.mark ? [] : tags;
}

/** Vertical clearance between two tags, as a multiple of the tag's own height. At 1 the
 *  backings touch; the extra pixel keeps a visible seam between two names that had to be
 *  separated, so they read as two rather than as one tall block. */
const TAG_SEP = 1;

/**
 * Draw the three value-area names, AFTER the level lines.
 *
 * The split from `drawProfileBand` is the whole point of this function and not a tidiness
 * move. VD12 puts the band before `drawLevelLines` so the bars sit behind the candles, and
 * the trio's dashed line runs to `profileX1`, which is past the tag on both arms and at the
 * tag's own centre y. A name drawn inside the band pass is therefore struck through by the
 * very line it names. The study has the opposite z-order (`.ptag` z-index 2 over `.pline`
 * z-index 1), and it is also what makes the missing outline coherent: the backing punches a
 * hole in the dashed line, which an outline would close again, and it can only punch a hole
 * in something already painted.
 *
 * Solid backing and no outline is F12b revision 4. POC takes the accent and the other two
 * the mid ink, which is VD13's mapping and a deliberate departure from the study's
 * `--plot-ink`; it is not the pair the lines stroke in, since those are bull/bear by `cls`.
 * Neither greyscale toggle reaches the names, because C3 governs the profiles' colour and
 * not the level names (VD13), and the in-plot arm's alpha is not applied either: these are
 * names rather than profile content.
 *
 * Returns the tags as placed, which is what the separation pass below makes worth reading.
 */
export function drawProfileTags(dc: DrawContext, tags: readonly ProfileTag[]): ProfileTag[] {
  const { ctx: x, FS, colors: C } = dc;
  if (tags.length === 0) return [];
  x.save();
  const fs = FS - 0.5;
  x.font = `650 ${fs}px Consolas,monospace`;
  x.textAlign = 'left';
  const tagH = fs + TAG_PAD_Y * 2;

  // The backings are opaque and share one x, so two prices closer than a tag height destroy
  // one name outright, last drawn wins. That is not a wide-range curiosity: VAH and VAL
  // converge as the visible range grows, and the 24H and 72H lookbacks in the same gear are
  // what grow it. The chips solved the same problem with a forward separation pass and an
  // overflow cull (`ChartEngine.ts:1237-1275`); this is that pass, over three items.
  //
  // The accepted cost, recorded so it is read as a consequence and not rediscovered as a
  // defect: a separated tag no longer sits exactly on its line. It moves by at most a tag
  // height, and only in the case where leaving it would have erased a name instead. No cull
  // is needed at three tags, since the whole stack is 33 px against a band that is the
  // pane's full height.
  const placed = [...tags].sort((a, b) => a.y - b.y);
  for (let i = 1; i < placed.length; i++) {
    const gap = placed[i].y - placed[i - 1].y;
    if (gap < tagH + TAG_SEP) placed[i] = { ...placed[i], y: placed[i - 1].y + tagH + TAG_SEP };
  }

  for (const t of placed) {
    x.fillStyle = C.bg;
    x.fillRect(t.x, t.y - tagH / 2, x.measureText(t.text).width + TAG_PAD_X * 2, tagH);
    x.fillStyle = t.kind === 'poc' ? C.acc : C.mid;
    x.fillText(t.text, t.x + TAG_PAD_X, t.y + 3);
  }
  x.restore();
  return placed;
}

/** One bin's row: the full price extent, with the bar centred inside it. Clamped to the
 *  band's vertical extent so a bin at the very top of the window cannot paint above the
 *  plot; the price cull handles everything further out. */
function row(
  price: number,
  binSize: number,
  px2y: (p: number) => number,
  band: { y: number; h: number },
  isPoc: boolean,
): { y: number; h: number } {
  const a = px2y(price + binSize / 2);
  const b = px2y(price - binSize / 2);
  const top = Math.min(a, b);
  const extent = Math.abs(b - a);
  // Bounded by the band BEFORE the position is clamped. A row taller than the band makes
  // the clamp's lower bound sit above its upper one, and `Math.min` then wins with a y
  // above the plot -- so a bin whose price extent exceeds the pane, which is reachable at
  // close zoom on a wide-tick product, would paint over the chart rather than inside it.
  const h = Math.min(Math.max(1, extent * (isPoc ? POC_ROW_FILL : ROW_FILL) - 1), band.h);
  const y = top + (extent - h) / 2;
  return { y: Math.min(Math.max(y, band.y), band.y + band.h - h), h };
}
