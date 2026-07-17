/**
 * Mock `placement_path` builder (§5W2 P15 FORWARD-LOG). Mirrors the REAL
 * `SignalPathSampler` telemetry dict (signals/path_metrics.py §1.11) — the EXACT key set +
 * value types the P13-0 passthrough forwards on the signal payload. One builder drives the
 * mock `get_signal` payloads so the card's "Placement" section renders faithfully.
 *
 * Coherence (P14 finding-4 rule): every emitted state is a MUTUALLY-POSSIBLE snapshot —
 *   PENDING_ENTRY: no activation / extrema / mfe-mae, no terminal, no crosses.
 *   ACTIVE:        activation + extrema with min ≤ activation ≤ max, mfe/mae signed per the
 *                  sampler, crosses set only for reached targets, no terminal.
 *   TERMINAL:      the ACTIVE invariants PLUS terminal_at/price/reason all set, coherent with
 *                  the reason (STOP_HIT ⇒ adverse extreme at the stop; TARGET_LADDER_COMPLETE
 *                  ⇒ every target crossed; ENTRY_NOT_TOUCHED ⇒ never activated).
 * MFE/MAE are non-negative (max(0, …)) exactly as `_recompute_mfe_mae` signs them.
 */

import { pick, randFloat, randInt, roundTo, roundToTick, type Rng } from './prng';

const PATH_VERSION = 1;

export type MockPlacementState = 'PENDING_ENTRY' | 'ACTIVE' | 'TERMINAL';

export interface MockPlacementOpts {
  side: 'LONG' | 'SHORT';
  entry: number;
  stop: number;
  /** Target prices, ordered near → far in the trade direction. */
  targets: number[];
  tick: number;
  emittedAtEpochS: number;
  /** Force a state; otherwise a coherent state is drawn. */
  state?: MockPlacementState;
}

/** ISO (tz-less UTC) like the rest of the mock signal payloads. */
function iso(epochS: number): string {
  return new Date(epochS * 1000).toISOString().slice(0, 19);
}

export function buildMockPlacement(rng: Rng, opts: MockPlacementOpts): Record<string, unknown> {
  const { side, entry, stop, targets, tick, emittedAtEpochS } = opts;
  const isLong = side === 'LONG';
  const rt = (p: number) => roundToTick(p, tick);

  const state: MockPlacementState =
    opts.state ?? pick(rng, ['PENDING_ENTRY', 'ACTIVE', 'TERMINAL', 'TERMINAL'] as const);

  const low = rt(entry - tick);
  const high = rt(entry + tick);
  const plannedRisk = roundTo(Math.abs(entry - stop), 4);
  const t1Reward = targets.length > 0 ? roundTo(Math.abs(targets[0] - entry), 4) : null;
  const farTarget = targets.length > 0 ? (isLong ? Math.max(...targets) : Math.min(...targets)) : null;

  const base: Record<string, unknown> = {
    version: PATH_VERSION,
    state,
    emitted_at: iso(emittedAtEpochS),
    emission_price: rt(entry),
    entry_zone_low: Math.min(low, high),
    entry_zone_high: Math.max(low, high),
    activation_at: null,
    activation_price: null,
    last_sample_at: null,
    last_sample_price: null,
    sample_count: 0,
    min_price: null,
    min_at: null,
    max_price: null,
    max_at: null,
    mfe_points: null,
    mfe_ticks: null,
    mae_points: null,
    mae_ticks: null,
    planned_risk_points: plannedRisk,
    planned_risk_ticks: roundTo(plannedRisk / tick, 2),
    t1_reward_points: t1Reward,
    t1_reward_ticks: t1Reward === null ? null : roundTo(t1Reward / tick, 2),
    target_crosses: targets.map((p, i) => ({
      index: i,
      planned_price: rt(p),
      first_cross_at: null,
      first_cross_price: null,
    })),
    terminal_at: null,
    terminal_price: null,
    terminal_reason: null,
  };

  // ENTRY_NOT_TOUCHED terminal: pending-that-timed-out — never activated (a distinct
  // "entry never touched" TERMINAL that keeps activation/mfe/mae null).
  if (state === 'TERMINAL' && rng() < 0.18) {
    const termAt = emittedAtEpochS + 3600;
    // Never activated ⇒ every observed print stayed STRICTLY OUTSIDE the inclusive entry zone
    // [entry−tick, entry+tick] (an in-zone touch activates — path_metrics.py `_activation_price`).
    // Push at least one full tick past the zone edge (entry ± 2·tick) so tick-rounding can't land
    // inside. The timeout observe sets last_sample_price === terminal_price (one sampled price).
    const awayPrice = rt(entry + (isLong ? -1 : 1) * (tick * 2 + randFloat(rng, 0, plannedRisk * 0.4)));
    return {
      ...base,
      last_sample_at: iso(termAt),
      last_sample_price: awayPrice,
      sample_count: randInt(rng, 200, 3600),
      terminal_at: iso(termAt),
      terminal_price: awayPrice,
      terminal_reason: 'ENTRY_NOT_TOUCHED',
    };
  }

  if (state === 'PENDING_ENTRY') return base;

  // Activated (ACTIVE or a with-activation TERMINAL).
  const activation = rt(entry);
  const activationAtS = emittedAtEpochS + randInt(rng, 20, 300);
  const maxFav = farTarget !== null ? Math.abs(farTarget - activation) : plannedRisk * 2;

  // Terminal reason decides how far the extrema ran (coherent excursions).
  const reason =
    state === 'TERMINAL'
      ? pick(rng, ['TARGET_LADDER_COMPLETE', 'STOP_HIT', 'HORIZON_60M', 'REVERSED'] as const)
      : null;

  let favMove: number;
  let advMove: number;
  if (reason === 'TARGET_LADDER_COMPLETE') {
    favMove = roundTo(maxFav + randFloat(rng, 0, tick * 2), 4); // reached the farthest target
    advMove = roundTo(randFloat(rng, 0, plannedRisk * 0.6), 4);
  } else if (reason === 'STOP_HIT') {
    favMove = roundTo(randFloat(rng, 0, maxFav * 0.5), 4);
    advMove = plannedRisk; // adverse extreme sits at the stop
  } else {
    // ACTIVE / HORIZON_60M / REVERSED: partial, in-flight excursions.
    favMove = roundTo(randFloat(rng, 0, maxFav * 0.9), 4);
    advMove = roundTo(randFloat(rng, 0, plannedRisk * 0.85), 4);
  }

  const maxPrice = isLong ? rt(activation + favMove) : rt(activation + advMove);
  const minPrice = isLong ? rt(activation - advMove) : rt(activation - favMove);
  const mfePoints = roundTo(favMove, 4);
  const maePoints = roundTo(advMove, 4);

  const crosses = targets.map((p, i) => {
    const reached = isLong ? maxPrice >= rt(p) : minPrice <= rt(p);
    const crossAtS = activationAtS + randInt(rng, 5, 1200);
    return reached
      ? { index: i, planned_price: rt(p), first_cross_at: iso(crossAtS), first_cross_price: rt(p) }
      : { index: i, planned_price: rt(p), first_cross_at: null, first_cross_price: null };
  });

  const lastSampleS = activationAtS + randInt(rng, 60, 3600);
  const activated: Record<string, unknown> = {
    ...base,
    activation_at: iso(activationAtS),
    activation_price: activation,
    last_sample_at: iso(lastSampleS),
    last_sample_price: isLong ? maxPrice : minPrice,
    sample_count: randInt(rng, 30, 3000),
    min_price: minPrice,
    min_at: iso(activationAtS + randInt(rng, 5, 1000)),
    max_price: maxPrice,
    max_at: iso(activationAtS + randInt(rng, 5, 1000)),
    mfe_points: mfePoints,
    mfe_ticks: roundTo(mfePoints / tick, 2),
    mae_points: maePoints,
    mae_ticks: roundTo(maePoints / tick, 2),
    target_crosses: crosses,
  };

  if (state === 'ACTIVE') return activated;

  // TERMINAL (with activation): the reason's coherent exit price.
  const termAtS = lastSampleS + randInt(rng, 1, 300);
  // Terminal price is the last observed sample, which the sampler folds into the extrema in that
  // SAME observe: for TARGET_LADDER_COMPLETE / HORIZON_60M / REVERSED it equals the favorable
  // terminal extremum (max LONG / min SHORT). At a ladder completion the final-target cross IS
  // that extremum ⇒ max_price === terminal_price; a value beyond the extremum is unreachable.
  const terminalPrice =
    reason === 'STOP_HIT' ? rt(stop)
    : isLong ? maxPrice
    : minPrice;
  return {
    ...activated,
    terminal_at: iso(termAtS),
    terminal_price: terminalPrice,
    terminal_reason: reason,
  };
}
