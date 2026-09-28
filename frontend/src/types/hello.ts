/**
 * HELLO product/server metadata (§4.1). Consumed by ProductContext (P3).
 *
 * HELLO is the ONE event that nests under `data` on the wire; the worker unwraps
 * it so subscribers see `{eventType:'HELLO', product, server}`. The nested
 * `product`/`server` objects cross the seam typed `unknown` and are validated by
 * the `parseProductFacts`/`parseServerFacts` guards (§4.8 r2) before use.
 */

export interface SessionSpec {
  name: string;
  /** UTC `HH:MM`. */
  start_utc: string;
  /** UTC `HH:MM`; `end <= start` crosses midnight (SYDNEY 21:00–00:00). */
  end_utc: string;
}

/** The four `MarketHoursSpec` fields a trading-day walk-back needs. Intraday
 *  breaks are deliberately absent: a break does not close a trading day. */
export interface MarketCalendar {
  /** IANA zone; this client computes only in `America/New_York`. */
  tz: string;
  /** Exchange-local `HH:MM` session open (18:00 ET). */
  open: string;
  /** Exchange-local `HH:MM` session close (17:00 ET). */
  close: string;
  /** Exchange holidays as `YYYY-MM-DD` in `tz`. */
  holidays: readonly string[];
}

export interface ProductFacts {
  product_id: string;
  root_symbol: string;
  exchange: string;
  name: string;
  tick_size: number;
  tick_value: number;
  price_decimals: number;
  contract: string;
  /** Epoch SECONDS at which `contract` was rolled to, or `null` if it never was
   *  (D13). The server's own stamp, not this client's: the gate fires on a
   *  21:15 UTC cron, so a locally observed roll would be absent on every cold
   *  load. Absent from an older server's HELLO, which parses as `null`. */
  roll_epoch: number | null;
  /** Exchange calendar for the range presets, or `null` when the server sent
   *  none or sent one this client cannot compute in. Absent from an older
   *  server's HELLO, which parses as `null` and disables the presets. */
  market_hours: MarketCalendar | null;
  sessions: readonly SessionSpec[];
}

/** Per-domain retention in days; `null` = unlimited. Keys per §4.1. */
type RetentionDays = Record<string, number | null>;

export interface ServerFacts {
  ws_contract: number;
  retention_days: RetentionDays;
}

export interface HelloData {
  product: ProductFacts;
  server: ServerFacts;
}
