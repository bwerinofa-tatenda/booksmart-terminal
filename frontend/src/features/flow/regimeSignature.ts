/**
 * Regime SIGNATURE aggregation — the domain behind the FLOW transitions table.
 *
 * A chronological list of transitions answers "what happened". A trader at this card is asking
 * "is there an edge now, which way, do I trust it" — so the row is not an event but a
 * SIGNATURE (`BALANCED → DRIFT_UP · 15m`), and the columns are its TRACK RECORD over the
 * loaded window: how often it fires, how long it typically holds, how often it clears the
 * noise floor, and whether its checks actually passed. That turns 60-odd markers a week into
 * a handful of rows with a base rate attached (operator design ruling, 2026-07-27).
 *
 * Two columns are deliberately thin for now and say so in the UI. `held_minutes` only began
 * being written when the detector started stamping `_label_started` (#109), and no backfill is
 * possible — differencing consecutive PUBLISHED rows would span the flaps the cooldown
 * suppressed and bias every hold LONG, which is the one direction that makes chop look
 * durable. So the medians fill forward from first principles or not at all, and `heldN` is
 * carried beside every median so a median over two samples cannot read as a base rate.
 */

import type { ConjunctionView, PriceDirection, RegimeTransitionRow } from './regimeTransition';
import type { RegimeAnchor } from './regimeTransition';

/** One occurrence behind a signature row — what the expand section lists. */
export interface RegimeSignatureInstance {
  createdAt: number | null;
  magnitude: number | null;
  volRegime: string | null;
  heldMinutes: number | null;
  grade: string | null;
  conjunction: ConjunctionView | null;
  kind: string;
  direction: PriceDirection;
  advisorySent: boolean;
}

/** Pass COUNTS over the signature's graded instances (not booleans — the UI fills a dot on
 *  the majority, and the exact fraction is what the title attribute reports). */
export interface RegimeSignatureChecks {
  c1: number;
  c3: number;
  c4: number;
  n: number;
}

export interface RegimeSignature {
  key: string;
  axis: string;
  window: string;
  previousLabel: string;
  newLabel: string;
  /** Occurrences in the loaded window. Always ≥1 — a signature exists because it fired. */
  fires: number;
  /** Median hold of the instances that carry one; null when none do. */
  medianHeld: number | null;
  /** How many instances carry a hold at all — the `n` behind `medianHeld`. */
  heldN: number;
  /** Instances whose hold cleared `noiseFloorMinutes(window)`. */
  pastFloor: number;
  /** Null when the signature has no graded instance at all — see `noteworthy` below. */
  checks: RegimeSignatureChecks | null;
  /** Newest first. */
  instances: RegimeSignatureInstance[];
  newest: number | null;
}

/**
 * The noise floor for a signature, in minutes: the window's OWN length.
 *
 * Not a tuned constant. A regime on the 15m rung that does not survive fifteen minutes never
 * filled one window of the thing being measured, so it is a sub-window artifact by
 * construction rather than by threshold — and the rule scales itself across rungs instead of
 * needing a value per window. Unparseable → null, and the column renders "—" rather than
 * silently comparing against a guessed number.
 */
export function noiseFloorMinutes(window: string): number | null {
  const m = /^(\d+)([mhd])$/.exec(window.trim());
  if (m === null) return null;
  const n = Number(m[1]);
  if (!Number.isFinite(n) || n <= 0) return null;
  return m[2] === 'm' ? n : m[2] === 'h' ? n * 60 : n * 1440;
}

/** Median of a non-empty numeric list (mean of the two middles on even length). */
export function median(xs: readonly number[]): number | null {
  if (xs.length === 0) return null;
  const s = [...xs].sort((a, b) => a - b);
  const mid = s.length >> 1;
  return s.length % 2 === 1 ? s[mid] : (s[mid - 1] + s[mid]) / 2;
}

export function signatureKey(row: {
  axis: string;
  window: string;
  previousLabel: string;
  newLabel: string;
}): string {
  return `${row.axis}|${row.window}|${row.previousLabel}→${row.newLabel}`;
}

/**
 * Group loaded transitions into signatures, newest-first within each.
 *
 * Sorted by fire count descending — the table shows the top 5 and folds the rest, and "fires
 * most often" is the ordering that puts the signatures a trader will actually meet at the top.
 * Ties break on recency so a dormant signature never outranks a live one.
 */
export function buildSignatures(rows: readonly RegimeTransitionRow[]): RegimeSignature[] {
  const groups = new Map<string, RegimeTransitionRow[]>();
  for (const r of rows) {
    const key = signatureKey(r);
    const g = groups.get(key);
    if (g === undefined) groups.set(key, [r]);
    else g.push(r);
  }

  const out: RegimeSignature[] = [];
  for (const [key, group] of groups) {
    const head = group[0];
    const floor = noiseFloorMinutes(head.window);
    const holds: number[] = [];
    let pastFloor = 0;
    let checks: RegimeSignatureChecks | null = null;

    for (const r of group) {
      if (r.heldMinutes != null) {
        holds.push(r.heldMinutes);
        if (floor != null && r.heldMinutes >= floor) pastFloor += 1;
      }
      // Only GRADED instances carry a conjunction record. Returns to BALANCED are not graded
      // by the detector (no `conjunction_json`), so a signature can legitimately have none —
      // the column renders "—" there rather than inventing a passing or failing dot.
      if (r.conjunction !== null) {
        checks ??= { c1: 0, c3: 0, c4: 0, n: 0 };
        if (r.conjunction.c1Vol) checks.c1 += 1;
        if (r.conjunction.c3Flow) checks.c3 += 1;
        if (r.conjunction.c4Brief) checks.c4 += 1;
        checks.n += 1;
      }
    }

    const instances = [...group]
      .sort((a, b) => (b.createdAt ?? 0) - (a.createdAt ?? 0))
      .map((r) => ({
        createdAt: r.createdAt,
        magnitude: r.magnitude,
        volRegime: r.volRegime,
        heldMinutes: r.heldMinutes,
        grade: r.grade,
        conjunction: r.conjunction,
        kind: r.kind,
        direction: r.direction,
        advisorySent: r.advisorySent,
      }));

    out.push({
      key,
      axis: head.axis,
      window: head.window,
      previousLabel: head.previousLabel,
      newLabel: head.newLabel,
      fires: group.length,
      medianHeld: median(holds),
      heldN: holds.length,
      pastFloor,
      checks,
      instances,
      newest: instances[0]?.createdAt ?? null,
    });
  }

  out.sort((a, b) => b.fires - a.fires || (b.newest ?? 0) - (a.newest ?? 0));
  return out;
}

/**
 * The default view: signatures that EXIT a label currently in force.
 *
 * Only a transition out of where you are can happen next, so everything else on the card is
 * history rather than possibility — this is what makes it actionable instead of encyclopaedic.
 * Matched per (axis, window) against the live anchor, because "BALANCED" on the 15m rung and
 * "BALANCED" on the 1h rung are different states with different exits.
 *
 * An anchor with a null label (unfilled rung, no ladder frame) contributes nothing, so a
 * closed market narrows the table to the pairs still reporting rather than emptying it.
 */
export function exitsFromCurrent(
  signatures: readonly RegimeSignature[],
  anchors: readonly RegimeAnchor[],
): RegimeSignature[] {
  const current = new Map<string, string>();
  for (const a of anchors) if (a.label !== null) current.set(`${a.axis}|${a.window}`, a.label);
  return signatures.filter((s) => current.get(`${s.axis}|${s.window}`) === s.previousLabel);
}
