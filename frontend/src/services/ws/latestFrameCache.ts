/**
 * Latest-frame cache allowlist (Fix 5 — late-subscriber replay; extended for the
 * Flow "last info before close" fix).
 *
 * The server replays these CONNECT-only, and a panel hook routinely subscribes AFTER
 * that replay frame already arrived: a direct `/flow` load mounts its hooks a tick
 * after connect, and a mid-session route switch re-subscribes with NO server re-flush.
 * `ManagedConnection` (live) and `MockDataSource` (offline) cache the last frame of each
 * allowlisted type and replay it to a NEW subscriber on `subscribe`, so a late subscriber
 * gets the current snapshot immediately (never re-delivering to existing subs).
 *
 * Membership rule: LATEST-STATE, REPLACE-semantics frames whose consumers read the whole
 * frame as the CURRENT state (each frame fully supersedes the last). This INCLUDES the
 * per-window snapshot streams DELTA / SVI / COB_SNAPSHOT / REGIME_UPDATE: every frame
 * carries the CURRENT cumulative / per-TF / book values (a snapshot, not an increment),
 * so replaying the latest to a fresh subscriber is the correct current state — not a
 * double-count (the one accumulating client structure, the CVD sparkline, seeds from the
 * snapshot's `full_session_cvd`, itself already cumulative). It EXCLUDES genuinely
 * per-event / ACCUMULATING streams (TRADE / PRICE_TICK / UOA / LARGE_TRADE* / SIGNAL_* /
 * MARKET_BRIEF / LIQUIDITY_MARKER …), where a fresh subscriber must build up from the
 * ring / history, not from one stale frame. Membership is a JUDGEMENT call (consumer
 * semantics) — see the operator FLAG.
 */

import type { ContractEventType } from '../../types/events';

/** Latest-only, replace-semantics broadcast types cached for late-subscriber replay. */
export const LATEST_ONLY_EVENT_TYPES: readonly ContractEventType[] = [
  'OPTIONS_LADDER', // ~10-20min engine cycle — the primary gap this closes
  'OPTIONS_STATUS', // options feed health (replace)
  'UOA_STATUS', // UOA degraded banner (replace)
  'REGIME_UPDATE', // regime snapshot, periodic (replace — flow Regime Monitor)
  'KILLZONE_UPDATE', // current session name; changes only on a session boundary (replace)
  'COB_SNAPSHOT', // order-book snapshot (replace — flow COB + chart/structure overlays)
  'DELTA', // per-TF cumulative-delta snapshot (replace — flow Δ table + session CVD)
  'SVI', // signed-volume-imbalance snapshot (replace — flow SVI regime)
  // The whole news window in one frame, and the only member whose producer is BOTH
  // periodic and change-gated: a 60 s poll that broadcasts only when its fingerprint
  // moves, so a client with no replay waits out the window rather than one cycle.
  'NEWS_STATE',
];

const LATEST_ONLY_TOPICS: ReadonlySet<ContractEventType> = new Set(LATEST_ONLY_EVENT_TYPES);

export function isLatestOnlyTopic(t: ContractEventType): boolean {
  return LATEST_ONLY_TOPICS.has(t);
}
