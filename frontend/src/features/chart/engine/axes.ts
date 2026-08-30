/**
 * Axis + session math — ported from the mockup `<script>` (`draw()` y-range,
 * the 6-interval price grid, the x-axis — displayed in operator-local CAT since
 * 2026-07-20) plus the plan's HELLO-driven
 * session model (§5 P4a session-shading pin, which supersedes the mockup's fixed
 * fractional bands). Pure functions; the engine composes them per draw.
 */

import type { SessionSpec } from '../../../types/hello';
import type { MinuteBar, ViewState } from './types';

export interface YRange {
  hi: number;
  lo: number;
}

/** Additive y-pad = 4% of the candle range per side (candles-fit). */
const Y_PAD_FRAC = 0.04;

/**
 * y-range = the VISIBLE CANDLE extremes only, padded by 4% of the candle range per
 * side (additive). Candles-fit per operator order 2026-07-18: overlay levels NEVER
 * extend the range — this supersedes the mockup's ×1.0005/×0.9995 price-relative
 * pad and the §5 P4a GEX-walls-union pin (off-range levels are culled in the draw).
 */
export function computeYRange(vb: readonly MinuteBar[]): YRange {
  if (vb.length === 0) {
    // degenerate (empty buffer) — a flat unit pane so px2y stays finite.
    return { hi: 1, lo: -1 };
  }
  let hi = -Infinity;
  let lo = Infinity;
  for (const b of vb) {
    if (b.high > hi) hi = b.high;
    if (b.low < lo) lo = b.low;
  }
  if (hi === lo) return { hi: hi + 1, lo: lo - 1 };
  const pad = (hi - lo) * Y_PAD_FRAC;
  return { hi: hi + pad, lo: lo - pad };
}

/** The pane geometry the four coordinate maps are built from. */
export interface PaneGeometry extends YRange {
  padT: number;
  padB: number;
  /** pane height (CSS px). */
  H: number;
  /** plot width = pane width − gutter (CSS px). */
  plotW: number;
  /** x slots across the plot, incl. the right-edge gap. */
  slots: number;
}

/**
 * The four coordinate maps for a pane. ONE definition, composed by the draw pass
 * AND by the pointer-hit path (which runs outside a draw, so it recomputes the
 * geometry the same way `debugState` does) — the drawing layer needs the inverses
 * at pointerdown, and two hand-written copies would be free to drift apart.
 */
export function paneMaps(g: PaneGeometry): {
  px2y: (v: number) => number;
  i2x: (i: number) => number;
  y2px: (y: number) => number;
  x2i: (px: number) => number;
} {
  const plotH = g.H - g.padT - g.padB;
  return {
    px2y: (v) => g.padT + ((g.hi - v) / (g.hi - g.lo)) * plotH,
    i2x: (i) => ((i + 0.5) / g.slots) * g.plotW,
    y2px: (y) => g.hi - ((y - g.padT) / plotH) * (g.hi - g.lo),
    // EXACT inverse of `i2x`, hence FRACTIONAL. Deliberately not the crosshair's
    // slot-containment floor (`ChartEngine.handleMouseMove`), which is half a slot
    // away and answers a different question; rounding here would re-snap a placed
    // drawing anchor to a bar centre.
    x2i: (px) => (px / g.plotW) * g.slots - 0.5,
  };
}

/**
 * The ruled candidate row steps (`gutter-contention.html:619-626`, transcribed in
 * `docs/chart-gutter-redesign-plan.md` section 6.1): hold the row height at a legibility
 * floor, then take the finest step from this ladder that still fills the height. The step
 * moves with the zoom; the look never changes.
 *
 * The ladder was drawn against NQ, where every value is a whole number of ticks, so the
 * artifact never had to face a product where one is not. GD11 filters it per product and
 * adds the tick itself, which is legal by definition. GC drops 0.25, because 0.25 / 0.10
 * is 2.5, and gains 0.10; ES and NQ reproduce these seven exactly.
 */
export const LADDER = [0.25, 0.5, 1, 2, 5, 10, 25] as const;

/**
 * Whole-multiple test on the quotient, NOT with `%`. `0.5 % 0.1` is
 * 0.09999999999999998 in IEEE 754, so a modulo test rejects 0.5 on GC and collapses that
 * product's ladder to the tick alone. The quotient form accepts it (0.5 / 0.1 is
 * 4.999999999999999, about 1e-15 from an integer) and still rejects 0.25 correctly
 * (2.4999999999999996, half a row away). Section 6.3.
 */
const isWholeMultiple = (v: number, tick: number): boolean =>
  Math.abs(v / tick - Math.round(v / tick)) < 1e-6;

/**
 * The finest legal step whose rows are still at least `rowMinPx` apart (GD11, section
 * 6.5). `rowMinPx` is the caller's, because GD12 grows the floor with the text step;
 * `tick <= 0` means the hello payload has not arrived yet and the unfiltered ruled ladder
 * is used, which behaves like NQ, the artifact's own reference product.
 *
 * Above about 1,212.5 points at the golden height the ladder is exhausted. The fallback
 * doubles the largest candidate (25, 50, 100, 200) rather than introducing a second
 * ladder: it needs no new numbers and it cannot turn a tick-legal value into an illegal
 * one. Not specified in the design, and it matters; section 6.6 carries it.
 */
export function rowStep(range: number, plotH: number, tick: number, rowMinPx: number): number {
  const candidates =
    tick > 0
      ? [...new Set([tick, ...LADDER.filter((v) => isWholeMultiple(v, tick))])].sort((a, b) => a - b)
      : [...LADDER];
  const threshold = (rowMinPx * range) / plotH;
  // A pane with no usable height: return the coarsest step rather than the finest, so a
  // degenerate frame asks for a handful of rows instead of hundreds of thousands.
  //
  // BOTH halves of the predicate are load-bearing, and the guard said only the first.
  // `!Number.isFinite` alone catches the zero height, where the threshold is Infinity,
  // and misses the case that actually reaches a user: `plotH` is `H - padT - padB`, so
  // any pane under 44 px gives a NEGATIVE plot height and a FINITE negative threshold,
  // which the first candidate already clears, so the finest step came back — the exact
  // outcome this guard exists to prevent. `> 0` alone has the mirror hole, since
  // Infinity is greater than zero and falls through to the doubling loop below, which
  // then runs to Infinity. Together they catch Infinity, NaN, zero and every negative.
  // F2 of `docs/chart-gutter-redesign-g1-g4-review.md`.
  if (!Number.isFinite(threshold) || threshold <= 0) return candidates[candidates.length - 1];
  for (const v of candidates) if (v >= threshold) return v;
  let step = candidates[candidates.length - 1];
  while (step < threshold) step *= 2;
  return step;
}

/**
 * Slack on the row index, in rows. Dividing a price by its own step does not always land
 * on the integer it mathematically is: measured over 1.2M on-ladder prices, 21,965
 * quotients float just above their integer and 25,393 just below, all of them on GC's 0.1
 * tick. Without this the row sitting exactly on `lo` or on `hi` is rounded away and the
 * edge row flickers as the pane is panned. 1e-9 rows is 1e-10 price units at that tick,
 * far below anything that can be drawn or traded.
 */
const ROW_EPS = 1e-9;

/**
 * Every row of `step` inside `[lo, hi]`, anchored in ABSOLUTE price (section 6.5).
 *
 * The anchoring is load-bearing. If the first row were `lo` itself, every row would slide
 * continuously while panning and the numbers would churn on every frame; anchored
 * absolutely they sit still and only enter and leave at the edges.
 *
 * `k * step` rather than an accumulated `p += step` because it is the direct expression of
 * that anchoring, NOT because accumulation drifts measurably here: the two forms differ by
 * at most 8.7e-11 over 60 rows, measured across the whole ladder, which is well under a
 * displayed decimal. The accumulating form is an equivalent mutant and no test can
 * honestly kill it at the row counts `rowStep` produces.
 */
export function priceRows(lo: number, hi: number, step: number): number[] {
  const out: number[] = [];
  if (!(step > 0) || !Number.isFinite(step) || !Number.isFinite(lo) || !Number.isFinite(hi)) {
    return out;
  }
  const first = Math.ceil(lo / step - ROW_EPS);
  const last = Math.floor(hi / step + ROW_EPS);
  for (let k = first; k <= last; k++) out.push(k * step);
  return out;
}

/** Every fourth row is emphasised (GD13). The artifact decides this on a row INDEX
 *  (`i % LABEL_EVERY === 1`, `gutter-contention.html:1055-1057`), which gives the same
 *  cadence but re-labels every row the moment the pane pans one step. Deciding it on the
 *  row's position in absolute price space gives the identical spacing and holds still.
 *
 *  `Math.round` rather than a truncation: a row's own price divided by its own step is
 *  not exactly an integer in binary floating point, and it lands on either side. 2048.1
 *  over 0.1 is 20480.999999999996, which floors to a multiple of four and would paint a
 *  minor row bright. Same failure `priceRows` guards with `ROW_EPS`, one line later. */
export function isMajorRow(price: number, step: number): boolean {
  return Math.round(price / step) % 4 === 0;
}

/** Display timezone for the time axis + crosshair (operator 2026-07-20: their
 *  local CAT, matching the shell clocks; no DST). Session MATH stays ET/UTC —
 *  this is presentation only. */
const AXIS_TZ = 'Africa/Harare';

/** Axis-time HH:MM formatter (mockup `tfmt`) — reused across the axis + crosshair. */
export function axisTimeFormatter(): Intl.DateTimeFormat {
  return new Intl.DateTimeFormat('en-GB', {
    timeZone: AXIS_TZ,
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  });
}

/**
 * Axis-clock HH:MM:SS formatter — the marker cards, which print seconds where the axis
 * prints minutes.
 *
 * Here rather than beside the cards because this module owns `AXIS_TZ`, and a card
 * carrying its own zone is how the two came to disagree in the first place.
 */
export function axisClockFormatter(): Intl.DateTimeFormat {
  return new Intl.DateTimeFormat('en-GB', {
    timeZone: AXIS_TZ,
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false,
  });
}

/** Axis-calendar "18 Jul" formatter — the date half of the axis stamp. */
export function axisDateFormatter(): Intl.DateTimeFormat {
  return new Intl.DateTimeFormat('en-GB', {
    timeZone: AXIS_TZ,
    day: 'numeric',
    month: 'short',
  });
}

/**
 * The time-axis label: `"17 Jul 04:40"` — the MetaTrader stamp, operator-adopted
 * 2026-07-28 for EVERY tick and every theme. It supersedes the 2026-07-19
 * day-boundary scheme (`HH:MM`, swapped for an uppercase `"18 JUL"` on the first
 * tick of a new day), where reading a label meant first checking whether the
 * neighbouring labels had crossed midnight — the date was only ever present on
 * the one tick that did not carry a time.
 *
 * Composed from the two formatters rather than one `Intl` call with all four
 * fields: `en-GB` renders that as `"17 Jul, 04:40"`, and the comma is both wider
 * and not what MetaTrader shows. The separator is ours, so it cannot drift with
 * the platform's ICU.
 *
 * Returns a FUNCTION, not a `DateTimeFormat`, because the two formatters are
 * built once per call site and reused across a draw's ticks.
 */
export function axisStampFormatter(): (d: Date) => string {
  const dfmt = axisDateFormatter();
  const tfmt = axisTimeFormatter();
  return (d) => `${dfmt.format(d)} ${tfmt.format(d)}`;
}

let stampSample: string | null = null;

/**
 * The widest stamp the formatter can emit, for tick-density measurement — DERIVED
 * by running the production formatter over all twelve months, never written out as
 * a literal. The month abbreviation is not a fixed three letters: current CLDR
 * renders September as `Sept` in `en-GB`, so a hard-coded `'30 Sep 00:00'`
 * under-measures by a character on any browser with a modern ICU and the axis then
 * packs labels that overlap. Day 28 exists in every month and is two digits, which
 * is the widest a day gets; the time is always five.
 *
 * Memoised: ICU data cannot change inside a session, and this is on the draw path.
 */
export function axisStampSample(): string {
  if (stampSample !== null) return stampSample;
  const stamp = axisStampFormatter();
  let widest = '';
  for (let m = 0; m < 12; m++) {
    const s = stamp(new Date(Date.UTC(2026, m, 28, 12, 0)));
    if (s.length > widest.length) widest = s;
  }
  stampSample = widest;
  return widest;
}

/** Minimum clear px between two adjacent time-axis stamps. Small on purpose: it
 *  buys legibility, not whitespace — the label count only drops once the stamps
 *  would genuinely touch. */
export const AXIS_LABEL_GAP = 10;

/** `HH:MM` UTC string → minutes-of-day. */
function hmToMinutes(hm: string): number {
  const [h, m] = hm.split(':').map((s) => parseInt(s, 10));
  return (Number.isFinite(h) ? h : 0) * 60 + (Number.isFinite(m) ? m : 0);
}

interface SessionHit {
  name: string;
  /** canonical index in the HELLO sessions array (shading uses even indices). */
  index: number;
}

/**
 * The HELLO session containing an epoch-seconds time (UTC), handling the SYDNEY
 * 21:00→00:00 midnight wrap. Returns `null` if no session matches (defensive —
 * the four HELLO sessions tile the whole day).
 */
function sessionOfEpoch(epochSec: number, sessions: readonly SessionSpec[]): SessionHit | null {
  const minutesOfDay = Math.floor(((epochSec % 86400) + 86400) % 86400 / 60);
  for (let i = 0; i < sessions.length; i++) {
    const s = sessions[i];
    const start = hmToMinutes(s.start_utc);
    let end = hmToMinutes(s.end_utc);
    if (end === 0) end = 1440; // "00:00" as an END means end-of-day
    if (start === end) continue;
    const inSession = start < end
      ? minutesOfDay >= start && minutesOfDay < end
      : minutesOfDay >= start || minutesOfDay < end % 1440;
    if (inSession) return { name: s.name, index: i };
  }
  return null;
}

export interface SessionBand {
  /** first visible-bar index of the run (inclusive). */
  from: number;
  /** last visible-bar index of the run (inclusive). */
  to: number;
  name: string;
  index: number;
}

/**
 * The text drawn in a session band's top-left corner. Only SYDNEY is abbreviated
 * (operator 2026-07-27): its 21:00→00:00 window is 3 hours against ASIA's 7,
 * LONDON's 6 and NEW_YORK's 8, so it is the one band routinely narrower than its own
 * 6-character label, which then ran on into ASIA's. The others are left alone —
 * nothing else overlapped, and this is display only: the per-session gear gate still
 * keys on the wire name.
 *
 * Deliberately NOT the clock's `KZ_SHORT` (`shell/Clocks.tsx`, U4), which shortens all
 * four because it has one tiny fixed slot. A band is as wide as its session, so only
 * the narrow one needs it.
 */
export function sessionBandLabel(name: string): string {
  return name === 'SYDNEY' ? 'SYD' : name;
}

/**
 * Maximal runs of consecutive VISIBLE bars sharing one HELLO session (mockup
 * `draw()` session-shading port, plan-governed HELLO variant). Recomputed per
 * draw from the visible slice.
 */
export function sessionBands(vb: readonly MinuteBar[], sessions: readonly SessionSpec[]): SessionBand[] {
  if (sessions.length === 0 || vb.length === 0) return [];
  const bands: SessionBand[] = [];
  let cur: SessionBand | null = null;
  for (let i = 0; i < vb.length; i++) {
    const hit = sessionOfEpoch(vb[i].time, sessions);
    if (!hit) {
      cur = null;
      continue;
    }
    if (cur && cur.index === hit.index) {
      cur.to = i;
    } else {
      cur = { from: i, to: i, name: hit.name, index: hit.index };
      bands.push(cur);
    }
  }
  return bands;
}

/** Convenience: the epoch-seconds bounds of the visible slice (VisibleRange). */
export function visibleTsBounds(bars: readonly MinuteBar[], view: ViewState): { fromTs: number | null; toTs: number | null } {
  const n = bars.length;
  if (n === 0) return { fromTs: null, toTs: null };
  const cnt = view.cnt > 0 ? Math.min(view.cnt, n) : n;
  const off = Math.max(0, Math.min(view.off, n - cnt));
  const first = bars[off];
  const last = bars[off + cnt - 1];
  return { fromTs: first?.time ?? null, toTs: last?.time ?? null };
}
