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
    grade: str(row.grade),
    advisorySent: row.advisory_sent === true,
    conjunction: parseConjunction(row.conjunction_json),
    direction: regimeDirection(axis, kind, newLabel),
  };
}

/**
 * The hover story line (plan §5W2 P14):
 * `{previous_label} → {new_label} ({window}) · {magnitude:+.1f} pts · vol {vol_regime} · held {confirmed_minutes}m`.
 * Nullable magnitude/vol_regime/confirmed_minutes render "—" gracefully.
 */
export function regimeStory(row: RegimeTransitionRow): string {
  const mag = row.magnitude != null ? `${fmtSigned(row.magnitude, 1)} pts` : '—';
  const vol = row.volRegime ?? '—';
  const held = row.confirmedMinutes != null ? `${row.confirmedMinutes}m` : '—';
  return `${row.previousLabel} → ${row.newLabel} (${row.window}) · ${mag} · vol ${vol} · held ${held}`;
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
