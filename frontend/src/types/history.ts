/**
 * Ranged-history domains (§4.4) — generated from `contract/ws_contract.json`.
 *
 * A `get_history` reply is EXACTLY `{instrument, rows}` inside `REPLY.data`
 * (§4.4). There is NO `cursor`, `next_cursor`, or `truncated`. Rows are ascending
 * by their cursor field; page older with `before = oldest raw wire epoch`; an
 * empty `rows` page is terminal.
 */

/**
 * Every key of `ws_contract.history`, in the file's own order. Deliberately not
 * given a count here: the previous wording said "the exact 28 keys" and was
 * stale by one before P6 added another, and `services/mock/fixtures/contract.
 * test.ts` already asserts the length against the contract, which a comment
 * cannot.
 */
export const CONTRACT_HISTORY_DOMAINS = [
  'delta',
  'session_cvd',
  'daily_bars',
  'svi',
  'svi_alerts',
  'absorption',
  'sweeps',
  'flow_absorption',
  'large_trades',
  // D383: the raw tape at a caller-chosen drawing floor. NOT a widening of
  // `large_trades` — that domain's rows are the ones that cleared the ALERT gate, and
  // this one exists because the drawing floor and the alert gate were the same number.
  // Both `params.min_volume` and `since` are mandatory on the request.
  'trades',
  'large_trade_fts',
  'liquidity_levels',
  'liquidity_markers',
  'liquidity_regimes',
  'level_reactions',
  'volume_profile',
  'hedging',
  'options_snapshots',
  'options_strikes',
  'uoa',
  'signal_events',
  'market_briefs',
  'coverage',
  // P12-0 specialist-runtime domains (booksmart_data staging_* tables).
  'specialist_findings',
  'fusion_panels',
  'staging_market_briefs',
  // P12-1 Plan-3 mech-directive domain (staging_mech_directives; product-stamped).
  'mech_directives',
  // P13-0 Plan-1 emission-decision domain (signal_attempts; product-stamped).
  'signal_attempts',
  // P14-0 Plan-2 regime-transitions domain (regime_transitions; product-stamped).
  'regime_transitions',
  // P6 pattern-episode tape domain (public.pattern_episodes; product-stamped).
  // Cursor is `resolved_at` and it ships under the wire name `ts`, matching the
  // live EPISODE frame field for field so one normalizer serves both.
  'pattern_episodes',
] as const;

export type ContractHistoryDomain = (typeof CONTRACT_HISTORY_DOMAINS)[number];

const CONTRACT_HISTORY_SET: ReadonlySet<string> = new Set(CONTRACT_HISTORY_DOMAINS);

export function isContractHistoryDomain(v: unknown): v is ContractHistoryDomain {
  return typeof v === 'string' && CONTRACT_HISTORY_SET.has(v);
}

type HistoryRow = Record<string, unknown>;

/** `get_history` reply body (`REPLY.data`).
 *  @public — contract-mirror type (ws_contract.history §4.4). */
export interface HistoryReply<Row = HistoryRow> {
  instrument: string;
  rows: Row[];
}

/** Top-level `get_history` request params (§4.4). Domain filters go in `params`.
 *  @public — contract-mirror type (ws_contract.history §4.4). */
export interface HistoryRequest {
  domain: ContractHistoryDomain;
  root?: string;
  symbol?: string;
  underlying?: string;
  /** epoch seconds — return rows strictly before this (default: now). */
  before?: number;
  /** epoch seconds — optional inclusive lower bound. */
  since?: number | null;
  limit?: number;
  params?: Record<string, unknown>;
}
