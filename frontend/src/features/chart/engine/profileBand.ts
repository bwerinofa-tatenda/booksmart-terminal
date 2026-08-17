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
 *   the bins actually in view. The two bars sit on the same row and a trader compares
 *   their lengths, so normalising the delta by its own maximum would make that
 *   comparison a lie and would draw a balanced session as a large lean. The cost is
 *   accepted: a genuinely balanced session draws a nearly flat delta profile, which is
 *   the true reading. A delta bar past `DELTA_HALF_MAX` clips at the sub-band edge,
 *   which is visible without a glyph.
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

import type { VpBin } from '../overlays/data';

/** Volume sub-band width (px) — the right half of the ruled 105 px band. */
export const VOL_W = 65;
/** Delta sub-band width (px) — the left half, with the zero rule at its centre. */
export const DELTA_W = 40;
/** Longest delta bar (px), ruled in §4.3. It sits 2 px inside the sub-band's 20 px half
 *  rather than on it, so a clipped bar reads as clipped and not as merely long. */
export const DELTA_HALF_MAX = 18;
/** Longest volume bar, as a share of its sub-band (study `:1129`). */
const VOL_FILL = 0.9;
/** Bar height as a share of the row extent, and the taller POC row (study `:360`, `:365`). */
const ROW_FILL = 0.74;
const POC_ROW_FILL = 0.88;
/** Tag inset from the volume sub-band's left edge (study `.ptag { left: 5px }`). */
const TAG_INSET = 5;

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
  /** The band slot, in canvas coordinates. The gutter redesign publishes this; until
   *  then V6 passes the in-plot form (VD6). Only the right edge and the vertical
   *  extent are read — the sub-band split is in px from the right edge, not a share
   *  of the width, because the 105 px is ruled. */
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

  let maxVolume = 0;
  for (const b of visible) if (b.volume > maxVolume) maxVolume = b.volume;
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
  const h = Math.max(1, extent * (isPoc ? POC_ROW_FILL : ROW_FILL) - 1);
  const y = top + (extent - h) / 2;
  return { y: Math.min(Math.max(y, band.y), band.y + band.h - h), h };
}
