/**
 * The volume + delta profile band — layout only, no canvas and no DOM, so the whole
 * of the ruled geometry is testable. V6 draws what this returns.
 *
 * Arrangement (operator ruling 1 of 2026-08-18, `tasks/operator-rulings.md`):
 *
 *   | plot .......... | profile 105 .............. | price axis 74 | ...
 *                       |<-- grey volume ---|delta| ^one bar per row,
 *                                                    right-anchored here
 *
 * ONE bar per row, whose full length is the row's unsigned volume, with the delta drawn
 * coincident inside it at `|delta| * DELTA_SCALE` from the same right edge. That leaves a
 * coloured tip against the axis and the grey volume remainder continuing left. It replaces
 * the 65/40 two-sub-band arrangement of `docs/vp-dp-sprint-plan.md` §4.3 and its zero rule,
 * which is why `VOL_W`, `DELTA_W`, `DELTA_HALF_MAX` and `zeroRuleX` are gone: the bar takes
 * the whole ruled 105.
 *
 * The three rules that are decisions rather than arithmetic, each with the reason it
 * cannot be changed without changing the decision:
 *
 * - **VD3, one shared scale, times a constant on the delta.** Both profiles use
 *   `0.9 * PROFILE_W / maxVolume`, taken over the whole profile rather than over the bins
 *   that survive the price cull, so the scale does not move when the pane is panned or
 *   zoomed. The delta is a share of the very bar it is drawn in, so normalising it by its own
 *   maximum would make that share a lie and would draw a balanced session as a large lean.
 *
 *   That still stands. What no longer stands is the sentence that used to close this bullet,
 *   "the cost is accepted: a genuinely balanced session draws a thin tip on every row, which
 *   is the true reading". True, and unreadable. Measured on 2026-08-21 over 21 days of
 *   `public.volume_profile_snapshots`, per-bin `|buy - sell| / volume` has a median of 0.047
 *   (ESU6), 0.071 (GCZ6) and 0.048 (NQU6), so the typical tip is 5 to 7 per cent of its own
 *   bar, which on an ordinary row is one or two pixels. The operator asked for it to be
 *   legible; `DELTA_SCALE` is the answer and D342 is the decision.
 *
 *   A constant is not the thing VD3 forbids, and the difference is the whole reason this is
 *   an amendment rather than a reversal. Own-maximum normalisation is per window and destroys
 *   the ratio between rows: the largest tip fills its bar whatever the session did. A constant
 *   preserves every ratio, so the profile still says which rows leaned hardest and by how much
 *   relative to each other. What it gives up is the top of the range, where the clamp binds.
 * - **The sign is in the colour, and in nothing else.** VD4 used to put it in the
 *   geometry, growing right from a zero rule for positive and left for negative. With
 *   `|delta|` drawn from one edge there is nowhere structural left for it, so `bull`
 *   against `bear` carries it alone. Ruling 8 removed the greyscale option rather than
 *   choosing a carrier for it, so there is no state in which that colour is ABSENT.
 *
 *   That is not the same as no state in which the sign is readable, and D274 narrowed this
 *   paragraph because it used to claim the second. Four states have the colour present and
 *   hard or impossible to read: the DEFAULT `classic` palette under deuteranopia, which
 *   `tokens.css:211-213` measures separating at .050 to .070 against .302 to .351 for
 *   `data-updown="cb"`; greyscale reproduction, where every palette collapses the pair to
 *   within a 1.22 luminance ratio and `cb` is the worst at 1.04 because it separates on hue
 *   by MATCHING lightness; a sub-pixel tip; and the in-plot arm, where the bars are painted
 *   before the candles at 0.204 alpha in the same two tokens the candles use.
 *
 *   **`data-updown="cb"` is therefore the whole of the colour-vision answer, and it is
 *   opt-in and off by default** (`store/theme.ts:45`). It is wired correctly, since
 *   `ChartEngine.ts:217` observes the attribute and `readTokens()` re-reads per draw. There
 *   is no second carrier and no plan for one: the crosshair readout that would have printed
 *   the signed number was withdrawn by operator ruling 12 of 2026-08-18, so this is the
 *   permanent state rather than an interim one. Anyone adding a second carrier later should
 *   start from the four states above.
 * - **VD13, no new tokens.** `tone` names a `ChartTokens` key and the alpha follows
 *   from `strong`, so the draw half resolves the theme at draw time (D25: tokens are
 *   never cached). The study's `--heat-*`, `--bid` and `--ask` do not exist here; they map
 *   at close to an identity onto `acc`, `bull` and `bear`, and its `--plot-2` onto `bg3`.
 *   That last mapping is now unused: D341 puts the band's ground and its tag backings on the
 *   chart's own `bg`, so this module names no `bg3` anywhere. It is left in the list because
 *   it is a statement about the study's palette, which has not moved.
 *
 * The proportions (0.74 of the row in the reserved column and 0.66 in the plot, 0.88 for
 * the POC row on both, 0.9 of the band with a 2 % floor under it, the tag 5 px in from the
 * band's left edge) are carried from the layout study (`docs/gutter-contention.html:357`,
 * `:360`, `:365`, `:367`, `:1129`) as the study's values, not as rulings of their own.
 * D274 carried the last two of those, which the first pass had half-carried: the 90 came
 * across without the `Math.max(2, ...)` beside it, and the gutter-only row fill was applied
 * on the arm the study exempts from it.
 */

import { PROFILE_W } from './bands';
import { MIN_ROW_PX, binTicksFor } from './priceBins';
import type { DrawContext } from './types';
import type { VpBin } from '../overlays/data';

/** Longest bar, as a share of the band (study `:1129`). */
const BAR_FILL = 0.9;
/** Shortest bar, from the SAME expression: the study is
 *  `Math.max(2, Math.round(90 * VOL / MAXVOL))`, and only the 90 was carried at first
 *  (D274, the axes 2 and 7 review's A7-M1). Below it a bin draws a fractional-coverage
 *  sliver rather than a row, and the profile reads as a few spikes instead of a
 *  silhouette. The floor is on the VOLUME bar only; see `deltaW` below for why the tip
 *  does not get one. */
const BAR_MIN = 0.02 * PROFILE_W;
/** The delta tip's own multiplier on the shared scale (D342, operator 2026-08-21). See the
 *  VD3 bullet above for why a constant is not the rescaling VD3 forbids, and `deltaW` below
 *  for what it costs. Three, because the measured median tip is 5 to 7 per cent of its bar and
 *  3x puts that at 14 to 21 per cent while leaving only 3.4 to 5.8 per cent of bins against the
 *  clamp. The saturation threshold is `1 / DELTA_SCALE` by construction, so raising this
 *  trades legibility at the median for resolution at the top of the range. */
const DELTA_SCALE = 3;
/** Bar height as a share of the row extent. Per ARM, which is the study's own split:
 *  `.pbar` is 66 % (`:357`) and `.profile.gutter .pbar` overrides to 74 % (`:360`), and
 *  the study gives its overlay variant the classes `rows profile` and never `gutter`
 *  (`:1107-1109`). The in-plot bars cross the candles, so the shorter bar is what leaves
 *  the candles readable between rows; the reserved column has nothing behind it. D274.
 *  The POC row is NOT arm-scoped: `.profile .row.pocrow .pbar` (`:365`) is four classes
 *  against the gutter rule's three, so it wins on both arms and stays one number. */
const ROW_FILL = 0.74;
const INLINE_ROW_FILL = 0.66;
const POC_ROW_FILL = 0.88;
/** Tag inset from the band's left edge (study `.ptag { left: 5px }`). Ruling 3 returns it
 *  there: it used to be measured 5 px inside the 65 px volume sub-band, which put it 45 px
 *  into the column, and with one bar taking the whole 105 the two are the same edge. */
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
 *  that `strong` implies (VD13: 1.0 inside the value area, 0.34 outside). `acc` left the
 *  set with ruling 2: the volume remainder is grey on every row, so the accent is the
 *  POC LINE's colour and no bar's. */
export type ProfileTone = 'mid' | 'ink' | 'bull' | 'bear';

export interface ProfileBandRect {
  x: number;
  y: number;
  w: number;
  h: number;
  /** `vol` is the whole bar, `delta` the coloured tip drawn coincident inside it. They
   *  share a row's `y` and `h` exactly, and the delta is always pushed second, so the
   *  draw order below is what makes the tip visible over the remainder. */
  kind: 'vol' | 'delta';
  /** Inside the value area — full alpha against 0.34 outside (study `:363-364`). */
  strong: boolean;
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
   *  half below picks the arm's right edge out of `bands()`. Both `x` and `w` are
   *  load-bearing, since the right edge every bar is anchored to is their sum. */
  band: { x: number; y: number; w: number; h: number };
  bins: readonly VpBin[];
  /** House bin width (cluster_ticks × tick_size) — one bin's price extent. */
  binSize: number;
  /** Null below the occupied-bin floor. `strong` then reads false for every bin and the
   *  absent level's tag is skipped, so the bars draw unshaded rather than not at all. */
  poc: number | null;
  vah: number | null;
  val: number | null;
  /** Visible price range. A bin or a level outside it renders NOTHING rather than
   *  clamping to a pane edge (operator order A/D1, `levelsOverlay.ts:10-12`). */
  lo: number;
  hi: number;
  px2y: (price: number) => number;
  /** The arm. It reaches the layout for one reason: the study's row fill is per arm
   *  (`ROW_FILL` against `INLINE_ROW_FILL`). The right edge is already resolved into
   *  `band` by the caller, so nothing else here depends on it. */
  inline: boolean;
}

export interface ProfileBandLayout {
  bars: ProfileBandRect[];
  tags: ProfileTag[];
}

/**
 * Fold `factor` consecutive house bins into one row, summing volume and delta. The server
 * never widens a house bin, so at a wide range one bin falls under `MIN_ROW_PX` and the
 * band draws sub-pixel rows; this is what gives it a row again.
 *
 * Groups are cut on the ABSOLUTE house index (D500), so a new low in the session does not
 * re-cut the rows a trader is already reading. Bins sit at `k * binSize + off` for a
 * constant grid phase `off`, which every bin shares, so the merged centre keeps it.
 */
export function rebinVp(
  bins: readonly VpBin[],
  binSize: number,
  factor: number,
): { bins: VpBin[]; binSize: number } {
  if (factor <= 1 || bins.length === 0 || !(binSize > 0)) return { bins: [...bins], binSize };
  const off = bins[0].price - Math.floor(bins[0].price / binSize + 1e-9) * binSize;
  const acc = new Map<number, VpBin>();
  for (const b of bins) {
    const g = Math.floor(Math.round((b.price - off) / binSize) / factor);
    const cur = acc.get(g);
    if (cur) {
      cur.volume += b.volume;
      cur.delta += b.delta;
    } else {
      acc.set(g, {
        price: (g * factor + (factor - 1) / 2) * binSize + off,
        volume: b.volume,
        delta: b.delta,
      });
    }
  }
  // Ascending by price, which is the invariant a VpBin list carries (`overlays/data.ts`)
  // and which a Map's insertion order does not give.
  return { bins: [...acc.values()].sort((p, q) => p.price - q.price), binSize: binSize * factor };
}

export function profileBandLayout(input: ProfileBandInput): ProfileBandLayout {
  const { band, bins, binSize, poc, vah, val, lo, hi, px2y, inline } = input;
  const right = band.x + band.w;
  const inRange = (v: number) => v >= lo && v <= hi;

  const visible = bins.filter((b) => b.volume > 0 && inRange(b.price));
  const bars: ProfileBandRect[] = [];
  const tags: ProfileTag[] = [];
  if (visible.length === 0) return { bars, tags };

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
  //
  // KEPT DELIBERATELY, and this note exists so it is not raised a third time. Two reviews
  // have now flagged the branch as unreachable. The first offered two ways out, delete it
  // or keep it and stop implying a test covers it, and the second was taken; D274 confirms
  // it against the second review. The trade is one unreachable ternary against a failure
  // mode with no symptom, and the unreachability is itself pinned by the `volume > 0`
  // filter above, which has its own case.
  const perContract = maxVolume > 0 ? (BAR_FILL * PROFILE_W) / maxVolume : 0;

  for (const bin of visible) {
    // Containment, not equality: `binSize` may be a merged width, and no merged bin centre
    // equals the house price the POC is reported at.
    const isPoc = poc !== null && Math.abs(bin.price - poc) <= binSize / 2;
    const strong = val !== null && vah !== null && bin.price >= val && bin.price <= vah;
    const { y, h } = row(bin.price, binSize, px2y, band, isPoc, inline);

    const volW = Math.max(BAR_MIN, bin.volume * perContract);
    bars.push({
      x: right - volW,
      y,
      w: volW,
      h,
      kind: 'vol',
      strong,
      // Ruling 2: grey always, one step up on the POC row. This is what `vpGrey` used to
      // select; it is now the only appearance the band has.
      tone: isPoc ? 'ink' : 'mid',
    });

    if (bin.delta === 0) continue; // no direction to draw it in
    // Clamped to the bar it is drawn inside. That is not defensive coding for an impossible
    // payload, it is what "coincident inside it" means: a tip longer than its own bar is
    // not an overlay.
    //
    // The clamp used to be inert in practice, because the producer's invariant already gave
    // `|buy - sell| <= buy + sell <= volume` in the right direction: `parseVpBins` takes
    // `volume` from the wire rather than from `buy + sell` precisely so an unclassified print
    // is not drawn short (`vpProfile.ts:110-113`). With `DELTA_SCALE` it is live, and it is
    // where the multiplier's whole cost sits: a row at or past `1 / DELTA_SCALE` imbalance
    // saturates, so two rows that leaned differently draw the same. Priced before it was
    // taken, at 3.4 per cent of bins (ESU6), 5.8 (GCZ6) and 3.7 (NQU6) over 21 days; a row
    // that far one-sided reading as a full bar is close to the truth anyway.
    //
    // And NO floor here, unlike `volW` above. Ruling 1 draws the tip at `|delta|`, so a
    // minimum would read a near-balanced row as a lean, which is the one thing the tip
    // exists to say. `DELTA_SCALE` is not a floor by another route: it is proportional, so a
    // tip at 0.3 per cent of the maximum is still sub-pixel after it. The bar's floor above
    // cannot invert the pair either, since it only ever grows the bar.
    const deltaW = Math.min(volW, Math.abs(bin.delta) * perContract * DELTA_SCALE);
    const positive = bin.delta > 0;
    bars.push({
      x: right - deltaW,
      y,
      w: deltaW,
      h,
      kind: 'delta',
      strong,
      tone: positive ? 'bull' : 'bear',
    });
  }

  const tagX = band.x + TAG_INSET;
  for (const [price, text, kind] of [
    [vah, 'VAH', 'vah'],
    [poc, 'POC', 'poc'],
    [val, 'VAL', 'val'],
  ] as const) {
    if (price !== null && inRange(price)) tags.push({ x: tagX, y: px2y(price), text, kind });
  }

  return { bars, tags };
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
  const alpha = b.profileInline ? INLINE_ALPHA : 1;
  const band = { x: right - PROFILE_W, y: padT, w: PROFILE_W, h: H - padB - padT };

  // The ground, on the reserved arm only: the study's overlay variant sets `background:
  // transparent` (`:1112`), because there the band sits over the candles and a ground would
  // hide them, and it would wipe the grid besides, since this pass runs before both. Painted
  // before the bars and before the empty-profile return, since the column is reserved whether
  // or not a bin is visible in the window.
  //
  // `bg` and NOT the study's `--plot-2`, which is this repo's `bg3` and is what stood here
  // until the operator asked on 2026-08-21 for the column to match the chart (D341). That is
  // the whole of the change: the study makes its band a panel of its own, distinct from the
  // plot beside it, and the operator's reading is that the profile is part of the chart rather
  // than a panel next to it. Painting `bg` explicitly rather than dropping the fill is
  // deliberate. The pixels are identical today, since the canvas is cleared to transparent
  // over `.main { background: var(--bg0) }` (`shell.css:80`), but an empty branch would
  // record neither the decision nor the reason the OTHER arm still must not paint.
  if (!b.profileInline) {
    x.fillStyle = C.bg;
    x.fillRect(band.x, band.y, band.w, band.h);
  }

  // Pixels per HOUSE BIN, read off px2y directly rather than as pixels per tick times
  // bins per tick, so the product's tick size never enters and cannot be 0 here.
  const factor = binTicksFor(Math.abs(px2y(lo) - px2y(lo + spec.binSize)), MIN_ROW_PX);
  const vp = rebinVp(spec.bins, spec.binSize, factor);

  const { bars, tags } = profileBandLayout({
    band,
    bins: vp.bins,
    binSize: vp.binSize,
    poc: spec.poc,
    vah: spec.vah,
    val: spec.val,
    lo,
    hi,
    px2y,
    inline: b.profileInline,
  });
  if (bars.length === 0) return [];

  // In array order, which puts each row's delta tip after the volume bar it sits inside.
  for (const bar of bars) {
    x.fillStyle = mix(C[bar.tone], (bar.strong ? STRONG_ALPHA : WEAK_ALPHA) * alpha);
    x.fillRect(bar.x, bar.y, bar.w, bar.h);
  }

  // The names are NOT drawn here. They are handed back for `drawProfileTags`, which the
  // engine calls after `drawLevelLines`; see that function for why the split exists.
  // `tags` is the operator's own toggle (R8): with it off the band draws unnamed, and the
  // gutter does not take the names back, because ruling 6 closed that column to them on an
  // axis of its own.
  return spec.tags ? tags : [];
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
 * Solid backing and no outline is F12b revision 4. Ruling 3 sets the three colours: POC in
 * the accent and the other two in the plot ink, at full strength, on a backing that matches
 * the ground under it, which is `bg` on both arms since D341 moved the column onto the chart's
 * own background. That is the study's `.ptag` (`:367-376`) except for the backing colour,
 * which the study names as `--plot-2` because there the band IS a panel of its own. It
 * withdraws VD13's departure, which put
 * the pair on `mid` and coloured them by support-against-resistance. The lines underneath
 * now stroke in the same two colours, so the tag reads as that line's own name rather than
 * as a second axis. The study's 0.55 and 0.95 are NOT applied here: it sets those on the
 * line only (`:1160` against `:1167`), and the in-plot arm's alpha is not applied either,
 * because these are names rather than profile content.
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
    // The rule is D273's and is unchanged: the backing takes the colour of whatever ground it
    // sits on. The backing exists to punch the hole the dashed line reads through, and being
    // SEEN is not its job, so matching the ground is what makes it invisible as a box while
    // still doing that job.
    //
    // What changed is the input, not the rule. D273 wrote this as a ternary because the two
    // arms had two grounds: `bg3` in the reserved column, and nothing (so the pane's `bg`) in
    // the plot, since the study sets its overlay variant transparent. D341 puts the column on
    // `bg` as well, so one ground serves both arms and the ternary collapses to its own
    // answer. Leaving it would invert the tags: a `bg3` plate on a `bg` column is exactly the
    // lighter chip floating over the plot that D273 rejected for the other arm.
    //
    // The study cannot settle any of this, which is why it is a decision and not a defect: it
    // guards its whole tag block with `if (!overlay)` (`docs/gutter-contention.html:1150`), so
    // its overlay variant draws no tag at all and names no colour for one. Drawing tags on
    // both arms is ours, so this is ours.
    x.fillStyle = C.bg;
    x.fillRect(t.x, t.y - tagH / 2, x.measureText(t.text).width + TAG_PAD_X * 2, tagH);
    x.fillStyle = t.kind === 'poc' ? C.acc : C.ink;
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
  inline: boolean,
): { y: number; h: number } {
  const a = px2y(price + binSize / 2);
  const b = px2y(price - binSize / 2);
  const top = Math.min(a, b);
  const extent = Math.abs(b - a);
  // Bounded by the band BEFORE the position is clamped. A row taller than the band makes
  // the clamp's lower bound sit above its upper one, and `Math.min` then wins with a y
  // above the plot -- so a bin whose price extent exceeds the pane, which is reachable at
  // close zoom on a wide-tick product, would paint over the chart rather than inside it.
  const fill = isPoc ? POC_ROW_FILL : inline ? INLINE_ROW_FILL : ROW_FILL;
  const h = Math.min(Math.max(1, extent * fill - 1), band.h);
  const y = top + (extent - h) / 2;
  return { y: Math.min(Math.max(y, band.y), band.y + band.h - h), h };
}
