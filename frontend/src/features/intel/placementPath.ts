/**
 * Placement-path parsing + view model (§5W2 P15). Parses a signal payload's
 * `placement_path` — the measurement-only price-path telemetry the orchestrator attaches on
 * emit (shadow/enforce only) and the pure `SignalPathSampler` mutates in place
 * (signals/path_metrics.py §1.11). LEGACY signals never carry the key.
 *
 * Tolerant + TOTAL (§4.8): an absent / non-object / state-less input → null (the caller
 * renders NO Placement section → byte-identical vs the P9 fixtures); a PARTIAL dict (a
 * state but some missing numerics) parses, and each absent field degrades to `null` (→ "—"
 * at render), never a throw. The REAL producer dict governs (path_metrics.py:166-202) —
 * key names are used VERBATIM (`mfe_points`, `mae_points`, `planned_risk_points`,
 * `t1_reward_points`, `target_crosses[{index,planned_price,first_cross_at,...}]`).
 *
 * ⚠ Staleness: `placement_path` is MUTABLE (PENDING_ENTRY → ACTIVE → TERMINAL; MFE/MAE
 * grow; target_crosses append). The live `SIGNAL_CREATED` frame carries only the INITIAL
 * (PENDING) snapshot via the P13-0 passthrough; the thin `SIGNAL_UPDATED` frame does NOT
 * re-carry the payload, so a grown path reaches the card only on the next `get_signal`
 * refetch (reconnect / product-switch-back → `loadInitial`). That is by design — this module
 * renders whatever the LATEST payload carries; there is no polling loop. The store keys by
 * `signal_id` newest-wins, so a refetched/re-created grown snapshot replaces the stale one.
 */

import { finiteNumber, isArray, isObject, str } from '../../lib/guard';

export const STATE_PENDING = 'PENDING_ENTRY';
export const STATE_ACTIVE = 'ACTIVE';
export const STATE_TERMINAL = 'TERMINAL';

/** ε backstops the T1-capture denominator against literal division-by-zero only. */
const EPSILON = 1e-9;

interface PlacementTarget {
  index: number;
  plannedPrice: number | null;
  /** first_cross_at present (a non-empty ISO string) ⇒ this target's price was reached. */
  crossed: boolean;
  firstCrossPrice: number | null;
}

export interface PlacementView {
  /** Raw wire state — known constants map to a variant, an unknown string → neutral badge. */
  state: string;
  terminalReason: string | null;
  activationPrice: number | null;
  activationAt: string | null; // raw ISO string (may be tz-less UTC)
  emissionPrice: number | null;
  entryZoneLow: number | null;
  entryZoneHigh: number | null;
  minPrice: number | null;
  maxPrice: number | null;
  mfePoints: number | null;
  maePoints: number | null;
  plannedRiskPoints: number | null;
  t1RewardPoints: number | null;
  targets: PlacementTarget[];
}

function parseTargets(raw: unknown): PlacementTarget[] {
  if (!isArray(raw)) return [];
  const out: PlacementTarget[] = [];
  for (const t of raw) {
    if (!isObject(t)) continue;
    const idx = finiteNumber(t.index);
    const firstCrossAt = str(t.first_cross_at);
    out.push({
      index: idx === null ? out.length : idx,
      plannedPrice: finiteNumber(t.planned_price),
      crossed: firstCrossAt !== null && firstCrossAt !== '',
      firstCrossPrice: finiteNumber(t.first_cross_price),
    });
  }
  return out;
}

/**
 * Parse a `placement_path` dict, or null when absent / non-object / lacking a `state`
 * string (→ NO section). A partial dict WITH a state parses; missing numeric fields → null.
 */
export function parsePlacementPath(raw: unknown): PlacementView | null {
  if (!isObject(raw)) return null;
  const state = str(raw.state);
  if (state === null) return null;
  return {
    state,
    terminalReason: str(raw.terminal_reason),
    activationPrice: finiteNumber(raw.activation_price),
    activationAt: str(raw.activation_at),
    emissionPrice: finiteNumber(raw.emission_price),
    entryZoneLow: finiteNumber(raw.entry_zone_low),
    entryZoneHigh: finiteNumber(raw.entry_zone_high),
    minPrice: finiteNumber(raw.min_price),
    maxPrice: finiteNumber(raw.max_price),
    mfePoints: finiteNumber(raw.mfe_points),
    maePoints: finiteNumber(raw.mae_points),
    plannedRiskPoints: finiteNumber(raw.planned_risk_points),
    t1RewardPoints: finiteNumber(raw.t1_reward_points),
    targets: parseTargets(raw.target_crosses),
  };
}

/** Entry-zone midpoint, or null when either bound is absent. */
export function entryZoneMid(view: PlacementView): number | null {
  const { entryZoneLow: lo, entryZoneHigh: hi } = view;
  if (lo === null || hi === null) return null;
  return (lo + hi) / 2;
}

/*
 * ── guarded display derivations ──────────────────────────────────────────────
 * These CLIENT one-liners MIRROR the frozen plan formulas (§5W2 P15, plan line 642):
 *   R-multiple  = mfe_points / planned_risk_points        (":.1f" + "R"; R omitted when
 *                 planned_risk_points is absent)
 *   T1 capture  = t1_reward / max(mfe, ε)                 (":.0%")
 * They are NOT computed by the backend (path_metrics.py stores only the raw points), so the
 * plan is the sole authority — keep these in exact lockstep with plan line 642 if it moves.
 */

/**
 * MFE R-multiple (plan §5W2 P15). Null (→ omit the "(…R)" term) when planned risk is absent
 * OR zero, or MFE is absent — the ratio is undefined there (path_metrics.py planned risk is
 * |entry − stop|, which is 0 on a zero-width stop; guard flag 3 "planned risk 0/absent").
 */
export function rMultiple(mfePoints: number | null, plannedRiskPoints: number | null): number | null {
  if (mfePoints === null || plannedRiskPoints === null || plannedRiskPoints === 0) return null;
  return mfePoints / plannedRiskPoints;
}

/**
 * T1 capture (plan §5W2 P15, frozen `t1_reward / max(mfe, ε)`). Null (→ "—") when t1_reward
 * is absent OR mfe ≤ 0: a zero / negative favorable excursion makes the ratio undefined, and
 * the ε only backstops literal division-by-zero — it must never surface as an absurd
 * magnitude (guard flag 3 "mfe 0/ε"). In the defined range max(mfe, ε) === mfe.
 */
export function t1Capture(t1RewardPoints: number | null, mfePoints: number | null): number | null {
  if (t1RewardPoints === null || mfePoints === null || mfePoints <= 0) return null;
  return t1RewardPoints / Math.max(mfePoints, EPSILON);
}

/*
 * ── excursion bar geometry ───────────────────────────────────────────────────
 * A single price axis [stop → farthest target] where the FAVORABLE direction increases the
 * position, so a LONG (stop < target) and a SHORT (stop > target) both read stop-on-left /
 * target-on-right with MFE toward the target. Positions are CLAMPED to [0,100]% (flag 2:
 * edge-aware — a print beyond the domain pins to the nearest edge, never off-track).
 */

type TickKind = 'stop' | 'entry' | 'target' | 'mfe' | 'mae';

export interface ExcursionTick {
  kind: TickKind;
  /** clamped position along the bar, 0..100 (%). */
  pct: number;
  price: number;
  /** target ticks only: whether the level was crossed (✓). */
  crossed?: boolean;
  /** target ticks only: 1-based ladder label index. */
  targetIndex?: number;
}

export interface ExcursionBar {
  stop: number;
  entry: number | null;
  target: number;
  ticks: ExcursionTick[];
}

/** Clamp a price to [0,100]% along [stop → target]; null when the span is degenerate. */
function barPct(price: number, stop: number, target: number): number | null {
  const span = target - stop;
  if (span === 0) return null;
  const t = (price - stop) / span;
  return Math.max(0, Math.min(1, t)) * 100;
}

/** The favorable-extreme (farthest) target price, by direction; null when no targets. */
export function farthestTargetPrice(
  targets: readonly { plannedPrice: number | null }[],
  isLong: boolean,
): number | null {
  const prices = targets.map((t) => t.plannedPrice).filter((p): p is number => p !== null);
  if (prices.length === 0) return null;
  return isLong ? Math.max(...prices) : Math.min(...prices);
}

/**
 * Build the excursion-bar tick set, or null when the geometry is undrawable (no stop, no
 * farthest target, or a degenerate stop===target span — guard flag 3 "inverted zones").
 * MFE tick = the favorable extreme price (max for LONG / min for SHORT), MAE = the adverse
 * extreme; both sign per the sampler (path_metrics.py `_recompute_mfe_mae`).
 */
export function buildExcursionBar(
  view: PlacementView,
  opts: { isLong: boolean; stop: number | null; entry: number | null; target: number | null },
): ExcursionBar | null {
  const { isLong, stop, entry } = opts;
  const target = opts.target;
  if (stop === null || !Number.isFinite(stop)) return null;
  if (target === null || !Number.isFinite(target)) return null;
  if (target === stop) return null;

  const ticks: ExcursionTick[] = [{ kind: 'stop', pct: 0, price: stop }];

  if (entry !== null && Number.isFinite(entry)) {
    const p = barPct(entry, stop, target);
    if (p !== null) ticks.push({ kind: 'entry', pct: p, price: entry });
  }

  for (const t of view.targets) {
    if (t.plannedPrice === null) continue;
    const p = barPct(t.plannedPrice, stop, target);
    if (p !== null) {
      ticks.push({
        kind: 'target',
        pct: p,
        price: t.plannedPrice,
        crossed: t.crossed,
        targetIndex: t.index + 1,
      });
    }
  }

  // Favorable / adverse extrema are only meaningful once activated (min/max seed at
  // activation), and only render when the matching excursion magnitude is defined.
  const favExtreme = isLong ? view.maxPrice : view.minPrice;
  const advExtreme = isLong ? view.minPrice : view.maxPrice;
  if (favExtreme !== null && view.mfePoints !== null) {
    const p = barPct(favExtreme, stop, target);
    if (p !== null) ticks.push({ kind: 'mfe', pct: p, price: favExtreme });
  }
  if (advExtreme !== null && view.maePoints !== null) {
    const p = barPct(advExtreme, stop, target);
    if (p !== null) ticks.push({ kind: 'mae', pct: p, price: advExtreme });
  }

  return { stop, entry, target, ticks };
}
