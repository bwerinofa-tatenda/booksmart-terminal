/**
 * Every x boundary on the right-hand chrome, in one pure function (GD1,
 * `docs/chart-gutter-redesign-plan.md` section 3.3).
 *
 * Wide arm, left to right, from the layout study's grid template
 * `cols: "1fr 105px 74px 90px 110px"` (`gutter-contention.html:1310`, `:1333`):
 *
 *   | plot ................ | profile 105 | axis 74 | resting 90 | labels 110 |
 *   0                    plotW                                                W
 *
 * Narrow arm: the profile is not a column. It becomes an overlay drawn inside the plot
 * against the plot's right edge (section 4.3), so its two x's collapse onto that edge
 * and the other three bands keep their widths and move left with the plot.
 *
 * Four bands and two arms is eight boundaries; computed inline in the draw pass they
 * drift the moment a band is added. Being pure, this is also the only way the narrow arm
 * is testable at all, since the golden route is pinned at 1384 px.
 *
 * Two things this deliberately does NOT do:
 *
 * - **No hysteresis at the breakpoint** (GD6). A plain `>=`, no dead band, no state
 *   carried between frames. The engine is immediate mode with one `draw()` per rAF and
 *   holding a previous-arm flag is the first state it does not keep. The flicker case is
 *   a user parked within a pixel of 1100 while dragging a window edge, which resolves the
 *   moment they stop; if that reads badly the fix is a 40 px dead band here and nowhere
 *   else.
 * - **No clamp on a negative `plotW`.** Below roughly 500 px of canvas there is no ruling
 *   and this plan invents no third arm (section 4.4); the engine's own guard bails rather
 *   than drawing. Clamping here would hide that from the guard.
 */

/** Below this canvas width the profile band collapses into the plot (GD5). Read in
 *  exactly one place, the `hasProfile` test below; no other file compares a width to it.
 *  `W` is the canvas CSS width, so a sidebar opening flips the arm exactly as a window
 *  resize does. */
export const PROFILE_MIN_W = 1100;

/** The four ruled band widths (section 3.1). `PROFILE_W` is exported because it is the
 *  only one of the four that a second module needs as a number rather than as a boundary:
 *  `profileBand.ts` gives the whole 105 to one bar per row, right-anchored, and draws the
 *  delta as a coloured tip coincident inside that bar off the same edge (ruling 1). There
 *  is no longer a volume half and a delta half to divide. It used to keep its own
 *  copy of the 105, on the split that the VP/DP sprint owns what is drawn inside the slot
 *  while this plan owns where the slot sits; V7 made this module the authority and that one
 *  a consumer, since `bands()` computes `chrome` from the number and so cannot survive it
 *  drifting. The direction is forced as well as chosen: `types.ts` imports `Bands` from
 *  here, so importing `profileBand.ts` back would close a cycle. */
export const PROFILE_W = 105;
const AXIS_W = 74;
const REST_W = 90;
const LABEL_W = 110;

/** Chrome with the profile collapsed: 74 + 90 + 110. */
const NARROW_CHROME = AXIS_W + REST_W + LABEL_W;

export interface Bands {
  /** Total right-hand chrome: 379 on the wide arm, 274 on the narrow one. */
  chrome: number;
  /** What is left for the candles, `W - chrome`. May go negative below ~500 px; see above. */
  plotW: number;
  /** The profile band's span. Equal to each other, and to the plot's right edge, when the
   *  band is inline: there is no column, only the edge its bars are right-anchored to. */
  profileX0: number;
  profileX1: number;
  axisX0: number;
  axisX1: number;
  restX0: number;
  restX1: number;
  /** Left edge only. The labels band is DOM-owned (`#lvl-gutter`), so the canvas needs to
   *  know where to stop and nothing more. */
  labelX0: number;
  /** True on the narrow arm, where the profile draws inside the plot at reduced alpha. */
  profileInline: boolean;
}

/**
 * `hasProfile` is GD2's single boolean, `levels.vpBand !== null` at the call site. Both
 * halves must hold for the band to get a column: the gear can be off, and the narrow arm
 * turns it off by width.
 */
export function bands(W: number, hasProfile: boolean): Bands {
  const profileInline = !(hasProfile && W >= PROFILE_MIN_W);
  const chrome = profileInline ? NARROW_CHROME : NARROW_CHROME + PROFILE_W;
  const plotW = W - chrome;
  const profileX1 = profileInline ? plotW : plotW + PROFILE_W;
  const axisX1 = profileX1 + AXIS_W;
  const restX1 = axisX1 + REST_W;
  return {
    chrome,
    plotW,
    profileX0: plotW,
    profileX1,
    axisX0: profileX1,
    axisX1,
    restX0: axisX1,
    restX1,
    labelX0: restX1,
    profileInline,
  };
}
