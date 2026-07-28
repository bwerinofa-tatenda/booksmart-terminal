/**
 * Regime-transitions ribbon domain model (§5W2 P14). One `regime_transitions` row (or the
 * live REGIME_TRANSITION frame — the SAME wire shape) → the ribbon marker: glyph by `kind`
 * (+ derived direction for ONSET), color by `grade`, a ✉ tick when `advisory_sent`, plus the
 * hover story + the conjunction ✓/✗ triplet.
 *
 * `direction` is deliberately NOT on the wire (the backend column is dropped — "reconstructible
 * from new_label"). We derive it CLIENT-side mirroring `signals/regime_transitions.py`
 * `_price_direction` EXACTLY: a `*_UP` label → UP, `*_DOWN` → DOWN, else null; VOL_SHIFT /
 * vol-axis rows have no price direction. Everything is defensive (`lib/guard`): a
 * malformed / null `conjunction_json` → `conjunction: null`, never a throw.
 */

import { finiteNumber, isObject, str } from '../../lib/guard';
import { fmtSigned } from '../../products/format';
import type { RegimeDetectorAnchor, RegimeTimeframeKey, RegimeTimeframes } from '../../types/events';

export type PriceDirection = 'UP' | 'DOWN' | null;

export interface ConjunctionView {
  c1Vol: boolean;
  c3Flow: boolean;
  c4Brief: boolean;
  grade: string | null;
}

export interface RegimeTransitionRow {
  createdAt: number | null; // epoch seconds (ISO→epoch coerced by lib/historyRow)
  axis: string;
  window: string;
  previousLabel: string;
  newLabel: string;
  kind: string;
  magnitude: number | null;
  volRegime: string | null;
  windowFillPct: number | null;
  confirmedMinutes: number | null;
  /**
   * How long `previousLabel` was held, in minutes — NOT the constant `confirmedMinutes`.
   * NULL wherever the backend genuinely cannot know it: out of a label seeded at boot or
   * after a NO-READ gap, and on every row written before migration 0027 (no backfill is
   * possible). Render "—", never a client-side substitute.
   */
  heldMinutes: number | null;
  grade: string | null;
  advisorySent: boolean;
  conjunction: ConjunctionView | null;
  /** Derived client-side from `new_label` (mirrors `_price_direction`); null for VOL rows. */
  direction: PriceDirection;
}

/** The kinds that carry a conjunction record + a price direction (plan §5W2 P14). */
const CONJUNCTION_KINDS = new Set(['ONSET', 'REVERSAL']);

/**
 * Client-side twin of `signals/regime_transitions.py:_price_direction` (`:129`). A `*_UP`
 * NEW label maps UP, `*_DOWN` maps DOWN; BALANCED / anything else → null. VOL_SHIFT and any
 * vol-axis row has no price direction (its labels are QUIET/ELEVATED/EXPANDED, none of which
 * carry a `_UP`/`_DOWN` suffix — the explicit axis guard makes the intent unmistakable).
 */
export function regimeDirection(axis: string, kind: string, newLabel: string): PriceDirection {
  if (axis === 'VOL' || kind === 'VOL_SHIFT') return null;
  if (newLabel.endsWith('_UP')) return 'UP';
  if (newLabel.endsWith('_DOWN')) return 'DOWN';
  return null;
}

/** Marker glyph per `kind` (plan §5W2 P14). ONSET is ▲/▼ by derived direction. */
export function regimeGlyph(kind: string, direction: PriceDirection): string {
  switch (kind) {
    case 'ONSET':
      return direction === 'DOWN' ? '▼' : '▲';
    case 'REVERSAL':
      return '⇄';
    case 'ESCALATION':
      return '↟';
    case 'FADE':
      return '↓';
    case 'FLAP_RESOLVE':
      return '·';
    case 'VOL_SHIFT':
      return '◆';
    default:
      return '·';
  }
}

/**
 * Marker color CLASS by `grade` (plan §5W2 P14): ALIGNED → accent, WATCH → amber, MUTE →
 * dim grey; a non-conjunction kind (grade absent) → neutral.
 */
export function regimeGradeClass(grade: string | null): string {
  switch (grade) {
    case 'ALIGNED':
      return 'rt-aligned';
    case 'WATCH':
      return 'rt-watch';
    case 'MUTE':
      return 'rt-mute';
    default:
      return 'rt-neut';
  }
}

/** True when the ✓/✗ triplet is meaningful (ONSET/REVERSAL carry a conjunction record). */
export function hasConjunction(kind: string): boolean {
  return CONJUNCTION_KINDS.has(kind);
}

/** Parse the persisted `conjunction_json` STRING → the C1/C3/C4 triplet + grade (REAL keys
 *  from `_compute_conjunction`). Null string / malformed → null (defensive; never throws). */
export function parseConjunction(json: unknown): ConjunctionView | null {
  if (typeof json !== 'string') return null;
  let parsed: unknown;
  try {
    parsed = JSON.parse(json);
  } catch {
    return null;
  }
  if (!isObject(parsed)) return null;
  return {
    c1Vol: parsed.C1_VOL === true,
    c3Flow: parsed.C3_FLOW === true,
    c4Brief: parsed.C4_BRIEF === true,
    grade: str(parsed.grade),
  };
}

/** Parse a normalized `regime_transitions` row (cursor already coerced) → a ribbon row. */
export function parseRegimeTransition(row: Record<string, unknown>): RegimeTransitionRow {
  const axis = str(row.axis) ?? '';
  const kind = str(row.kind) ?? '';
  const newLabel = str(row.new_label) ?? '';
  return {
    createdAt: finiteNumber(row.created_at),
    axis,
    window: str(row.window) ?? '',
    previousLabel: str(row.previous_label) ?? '',
    newLabel,
    kind,
    magnitude: finiteNumber(row.magnitude),
    volRegime: str(row.vol_regime),
    windowFillPct: finiteNumber(row.window_fill_pct),
    confirmedMinutes: finiteNumber(row.confirmed_minutes),
    heldMinutes: finiteNumber(row.held_minutes),
    grade: str(row.grade),
    advisorySent: row.advisory_sent === true,
    conjunction: parseConjunction(row.conjunction_json),
    direction: regimeDirection(axis, kind, newLabel),
  };
}

/**
 * Compact hold duration from MINUTES, on the same unit ladder the rest of the app uses for
 * age (`intel/format.ts:ageLabel`): `47m` / `2h` / `3d`. Coarse on purpose — the decision the
 * number serves is fresh-vs-established, and `1h` vs `1h50m` does not change it. null → "—".
 */
export function fmtHold(minutes: number | null): string {
  if (minutes == null) return '—';
  const m = Math.max(0, Math.round(minutes));
  if (m < 60) return `${m}m`;
  const h = Math.floor(m / 60);
  return h < 24 ? `${h}h` : `${Math.floor(h / 24)}d`;
}

/**
 * The hover story line (plan §5W2 P14):
 * `{previous_label} → {new_label} ({window}) · {magnitude:+.1f} pts · vol {vol_regime} · held {held_minutes}`.
 *
 * "held" is how long `previousLabel` — the regime this row ENDED — was in force, which is what
 * makes the row readable: an ONSET out of four hours of BALANCED is a different event from one
 * out of six minutes of chop. It reads `heldMinutes`, NOT `confirmedMinutes`: the latter is the
 * detector's constant K (every one of the 373 live rows carries the same 3), so from P14 until
 * migration 0027 every hover on this ribbon said "held 3m".
 *
 * Nullable magnitude/vol_regime/held_minutes render "—" gracefully.
 */
export function regimeStory(row: RegimeTransitionRow): string {
  const mag = row.magnitude != null ? `${fmtSigned(row.magnitude, 1)} pts` : '—';
  const vol = row.volRegime ?? '—';
  return `${row.previousLabel} → ${row.newLabel} (${row.window}) · ${mag} · vol ${vol} · held ${fmtHold(row.heldMinutes)}`;
}

/**
 * Stable dedup identity for a transition (plan's "standard dedup guard"): a confirmed
 * transition is unique per (created_at minute, axis, window, previous→new edge) — the same
 * identity the detector's cooldown key uses (axis, window, prev, new) plus the timestamp.
 * Chosen over the byte-identical `historyRowKey` because the LIVE frame's `advisory_sent` is
 * always false while the persisted row's may be true — so a JSON-identity key would fail to
 * merge a live frame with its later-hydrated history row.
 */
export function regimeRowKey(row: RegimeTransitionRow): string {
  return `${row.createdAt ?? '?'}|${row.axis}|${row.window}|${row.previousLabel}→${row.newLabel}`;
}

/* ── Live anchor ─────────────────────────────────────────────────────────────────────────
 * The ribbon is a chronological record, and a chronological record is not a decision aid:
 * to answer "what regime am I in, and is it fresh or established?" the operator had to find
 * the rightmost marker per (axis, window) and subtract. The anchor states it outright.
 *
 * It deliberately does NOT restate the label alone — the Regime Monitor beside it already
 * does. What is missing there, and only derivable here, is HOW LONG.
 */

/** The (axis, window) pairs the detector watches — mirrors `signals/regime_transitions.py`
 *  MONITORED_PRICE_WINDOWS / MONITORED_VOL_WINDOWS, "design constants, not config" in both
 *  places. Every value is also a `REGIME_TIMEFRAME_KEYS` rung, which is what lets the live
 *  ladder be read for the same pair (verified against the live table: PRICE 15m/30m/1h and
 *  VOL 30m/1h are the only pairs present in 373 rows). */
export const MONITORED_PRICE_WINDOWS = ['15m', '30m', '1h'] as const satisfies readonly RegimeTimeframeKey[];
export const MONITORED_VOL_WINDOWS = ['30m', '1h'] as const satisfies readonly RegimeTimeframeKey[];

export interface RegimeAnchor {
  axis: 'PRICE' | 'VOL';
  window: RegimeTimeframeKey;
  /** The LIVE ladder's label — authoritative. null = that rung is unfilled or there is no frame. */
  label: string | null;
  /** Minutes the live label has been in force; null when it cannot be stated honestly. */
  heldMinutes: number | null;
  /** True when `heldMinutes` is a LOWER BOUND (the label was seeded, so it was already in
   *  force when the detector started watching) rather than the measured hold. Renders "≥". */
  isLowerBound: boolean;
}

/**
 * Current label per monitored pair (from the LIVE ladder) + how long it has been held.
 *
 * The label and the hold come from different places on purpose. The ladder is the only
 * authority on WHICH label is in force, so the anchor never guesses that from anywhere else.
 *
 * The hold has two sources, in strict preference order:
 *
 * 1. `liveAnchors` — the detector's own `_label_started`, carried on REGIME_UPDATE since #109.
 *    This is exact: the detector stamps it on EVERY confirmation, above the cooldown gate, so
 *    it holds the last entry into the label even when the re-publication was muted.
 * 2. The newest published transition INTO the live label — the only source available before
 *    #109, and still the one in play against an older backend.
 * 3. `label_seeded_at` — a LOWER BOUND, taken only when the detector has no exact start (the
 *    label was seeded at boot or after a gap). Flagged `isLowerBound` and rendered "≥", so it
 *    is never mistaken for a measurement. Without it every pair reads "—" after every restart,
 *    for hours, which is indistinguishable from a pair the detector cannot speak about — and
 *    "this regime has held at least three hours" is a real answer to the question the card is
 *    asked. Ordered last on purpose: it is the weakest of the three, so it only ever fills a
 *    gap the exact sources left.
 *
 * Both are gated on agreeing with the ladder (`confirmed_label` / `newLabel` must match), for
 * the same reason: the ladder reads a change immediately while the detector confirms only
 * after K minutes, so during a pending streak the stamp belongs to the OUTGOING label and
 * dating the incoming one with it would be a fabrication. Ungated, the anchor says "—".
 *
 * A non-empty `liveAnchors` is proof the backend emits them, which makes the detector
 * authoritative for EVERY monitored pair — a pair missing from it has no confirmed label, and
 * reaching back into history there would date the current label from a pre-restart era.
 * Empty means old backend (or RANGE mode, where the card passes nothing), so history stands.
 *
 * This is what closes D93: a fully-suppressed EVEN-length flap (A→B→A, both edges muted)
 * leaves the ladder on A with the newest PUBLISHED row also on A, so the history gate passes
 * and the hold silently spans the flap. `label_started` moved to the second entry into A, so
 * the live path reports the flap for what it is.
 */
export function buildRegimeAnchors(
  rows: readonly RegimeTransitionRow[],
  regime: RegimeTimeframes | null,
  nowMs: number,
  liveAnchors: readonly RegimeDetectorAnchor[] = [],
): RegimeAnchor[] {
  const newest = new Map<string, RegimeTransitionRow>();
  for (const r of rows) {
    if (r.createdAt == null) continue;
    const k = `${r.axis}|${r.window}`;
    const prev = newest.get(k);
    if (prev == null || (prev.createdAt ?? 0) < r.createdAt) newest.set(k, r);
  }

  const live = new Map<string, RegimeDetectorAnchor>();
  for (const a of liveAnchors) live.set(`${a.axis}|${a.window}`, a);

  const pairs: [RegimeAnchor['axis'], readonly RegimeTimeframeKey[]][] = [
    ['PRICE', MONITORED_PRICE_WINDOWS],
    ['VOL', MONITORED_VOL_WINDOWS],
  ];

  const heldSince = (startedS: number) => Math.max(0, nowMs / 1000 - startedS) / 60;

  const out: RegimeAnchor[] = [];
  for (const [axis, windows] of pairs) {
    for (const window of windows) {
      const rung = regime?.[window];
      const label = (axis === 'PRICE' ? rung?.price_regime : rung?.vol_regime) ?? null;
      const key = `${axis}|${window}`;
      let heldMinutes: number | null = null;
      let isLowerBound = false;
      if (label !== null) {
        if (live.size > 0) {
          const anchor = live.get(key);
          // Both sources are gated on the SAME agreement check — a bound dated against the
          // wrong label is as wrong as an exact hold dated against it.
          if (anchor?.confirmed_label === label) {
            // `!= null` (loose) on both, matching the history branch below: an older backend
            // omits `label_seeded_at` entirely, and `undefined !== null` would let it through
            // to arithmetic and paint NaN on the card.
            if (anchor.label_started != null) {
              heldMinutes = heldSince(anchor.label_started);
            } else if (anchor.label_seeded_at != null) {
              heldMinutes = heldSince(anchor.label_seeded_at);
              isLowerBound = true;
            }
          }
        } else {
          const row = newest.get(key);
          if (row?.createdAt != null && row.newLabel === label) heldMinutes = heldSince(row.createdAt);
        }
      }
      out.push({ axis, window, label, heldMinutes, isLowerBound });
    }
  }
  return out;
}
