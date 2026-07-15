/**
 * Latest-frame cache allowlist (Fix 5 — late-subscriber replay).
 *
 * A handful of broadcast events are LATEST-ONLY, low-rate, full-snapshot frames with
 * REPLACE semantics (each frame supersedes the last), and the server replays them
 * CONNECT-only. The worst case is `OPTIONS_LADDER`: the engine emits it once per ~10-20min
 * cycle, so navigating to /options (or arming the chart GEX overlay) mid-cycle leaves
 * options/GEX dark for up to a full cycle. `ManagedConnection` caches the last frame of
 * each allowlisted type and replays it to a NEW subscriber on `subscribe`, so a late
 * subscriber gets the current snapshot immediately (never re-delivering to existing subs).
 *
 * ONLY genuinely latest-only, replace-semantics, low-rate events belong here — NEVER a
 * high-rate or ACCUMULATING stream (TRADE / PRICE_TICK / DELTA / UOA / LARGE_TRADE /
 * SIGNAL_* / MARKET_BRIEF …), where replaying a stale frame would be wrong or duplicative.
 * Membership is a JUDGEMENT call (rate + consumer semantics) — see the operator FLAG.
 */

import type { ContractEventType } from '../../types/events';

export const LATEST_ONLY_TOPICS: ReadonlySet<ContractEventType> = new Set<ContractEventType>([
  'OPTIONS_LADDER', // ~10-20min engine cycle — the primary gap this closes
  'OPTIONS_STATUS', // options feed health (replace)
  'UOA_STATUS', // UOA degraded banner (replace)
  'REGIME_UPDATE', // regime snapshot, periodic (replace — useFlowLive)
  'KILLZONE_UPDATE', // current session name; changes only on a session boundary (replace)
]);

export function isLatestOnlyTopic(t: ContractEventType): boolean {
  return LATEST_ONLY_TOPICS.has(t);
}
