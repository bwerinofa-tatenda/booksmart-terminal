/**
 * Topic matrix (§2.2.1). `subscribe` REPLACES the client's topic set on every
 * route change; the ConnectionManager sends the union of the connection's roles.
 *
 * `DEPTH_SNAPSHOT` is subscribed NOWHERE in v2 (no consuming surface). UOA is
 * subscribed ONLY on `/options` (acceptance §6.2).
 */

import type { SectionId } from '../../app/sections';
import type { ContractEventType } from '../../types/events';

/**
 * Base topics for the active product on every route. SIGNAL_CREATED/SIGNAL_UPDATED
 * are base (not per-section) — the shell-level `useSignalFeed` (App mount) keeps the
 * shared signal store + chart pins live on EVERY section, and these lifecycle events
 * are RARE (cheap to always-subscribe). `subscribe` REPLACES the server filter and
 * replay is connect-only, so a section that omitted them would go stale on its board
 * + pins (e.g. an /options-time TARGET_HIT missed on re-entry).
 */
export const BASE_TOPICS: readonly ContractEventType[] = [
  'TRADE',
  'PRICE_TICK',
  'DELTA',
  'SVI',
  'OPTIONS_LADDER',
  'KILLZONE_UPDATE' as ContractEventType, // appended to the contract by P3-0
  'SIGNAL_CREATED',
  'SIGNAL_UPDATED',
];

const SECTION_TOPICS: Record<SectionId, readonly ContractEventType[]> = {
  chart: [
    'LIQUIDITY_KEY_LEVEL',
    'LIQUIDITY_MARKER',
    'COB_SNAPSHOT',
    'LARGE_TRADE',
    'LARGE_TRADE_FT',
    'LEVEL_REACTION',
    'ABSORPTION',
    'SWEEP',
    'VOLUME_PROFILE',
  ],
  flow: ['COB_SNAPSHOT', 'REGIME_UPDATE', 'SVI_ALERT', 'LIQUIDITY_MARKER', 'REGIME_TRANSITION'],
  orderflow: [
    'ABSORPTION',
    'SWEEP',
    'LARGE_TRADE',
    'LARGE_TRADE_FT',
    'LIQUIDITY_MARKER',
    'LEVEL_REACTION',
  ],
  structure: ['LIQUIDITY_KEY_LEVEL', 'VOLUME_PROFILE', 'LEVEL_REACTION', 'COB_SNAPSHOT'],
  options: ['UOA'],
  intel: ['MARKET_BRIEF'],
};

/** Active-product topics for a section = base ∪ section topics (deduped). */
export function topicsForSection(section: SectionId): readonly ContractEventType[] {
  return dedupeTopics([...BASE_TOPICS, ...SECTION_TOPICS[section]]);
}

/** Watchlist (inactive enabled product) connections carry only PRICE_TICK. */
export const WATCHLIST_TOPICS: readonly ContractEventType[] = ['PRICE_TICK'];

/** Peek (sibling of the active product) connections carry PRICE_TICK, DELTA, SVI. */
export const PEEK_TOPICS: readonly ContractEventType[] = ['PRICE_TICK', 'DELTA', 'SVI'];

export function dedupeTopics(
  topics: readonly ContractEventType[],
): readonly ContractEventType[] {
  return [...new Set(topics)];
}
