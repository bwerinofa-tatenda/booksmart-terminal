/**
 * The price + session Δ% a watchlist tile shows (§5 P3 pin), derived from the live
 * PRICE_TICK and the `daily_bars` seed. Shared by the ProductSwitcher tiles and the
 * PeekDock so the two can never disagree about the same product.
 *
 * `tick vs prior_daily_close` on its own gets two things wrong the moment the market
 * shuts — both measured 2026-07-26:
 *
 *  1. **No tick at all → the Δ% dashes.** ES/NQ carry no PRICE_TICK in their on-disk
 *     replay rings (their `latest_events` hold only DELTA and SVI), so both tiles read
 *     "—" for a whole weekend while the closes sit unread in the daily seed.
 *  2. **A restored tick is not a price.** GC's ring still serves a 2026-07-19 tick of
 *     3998.25 against a Friday close of 4055.2 — a −1.4% move invented out of a
 *     fossil, shown as now. The server marks restored frames (`restored_from` →
 *     `store/staleness`), so a tick whose DATA predates the current trading day can be
 *     dropped rather than rendered. Same rule the Events tape applies to its live ring.
 *
 * With no usable tick the pair that still means something is the last two daily
 * closes: the session that actually happened. `prior` stays the live denominator
 * because in the first minutes of a session no developing bar exists yet.
 */

import { sessionChangePct } from './format';
import { tradingDayStartEpoch, type SessionCloses } from './tradingDay';

export interface Quote {
  /** `null` → render "—"; never a guessed price. */
  price: number | null;
  /** `null` → render "—"; never a fabricated 0%. */
  pct: number | null;
}

/**
 * @param tick               newest PRICE_TICK price, or `null` if none has arrived.
 * @param tickRestoredEpoch  epoch SECONDS the held PRICE_TICK's DATA is as of when it
 *                           came off the server's disk rings (`useRestoredTypes`);
 *                           `undefined` when the tick is live.
 */
export function tileQuote(
  tick: number | null,
  tickRestoredEpoch: number | undefined,
  closes: SessionCloses,
  nowMs: number = Date.now(),
): Quote {
  const fossil = tickRestoredEpoch !== undefined && tickRestoredEpoch < tradingDayStartEpoch(nowMs);
  const live = fossil ? null : tick;
  // A live tick is `now`, so it is denominated against `prior` — pairing it with the
  // bar close would date the price to today and the move to yesterday.
  if (live !== null) return { price: live, pct: sessionChangePct(live, closes.prior) };
  return { price: closes.last, pct: sessionChangePct(closes.last, closes.prev) };
}
