/**
 * Topic matrix (§2.2.1). `subscribe` REPLACES the client's topic set on every
 * route change; the ConnectionManager sends the union of the connection's roles.
 *
 * `DEPTH_SNAPSHOT` is subscribed NOWHERE in v2 (no consuming surface). UOA is
 * subscribed ONLY on `/options` (acceptance §6.2).
 */

import type { SectionId } from '../../app/sections';
import type { ContractEventType } from '../../types/events';

/** Base topics for the active product on every route. */
export const BASE_TOPICS: readonly ContractEventType[] = [
  'TRADE',
  'PRICE_TICK',
  'DELTA',
  'SVI',
  'OPTIONS_LADDER',
  'KILLZONE_UPDATE' as ContractEventType, // appended to the contract by P3-0
];

const SECTION_TOPICS: Record<SectionId, readonly ContractEventType[]> = {
  chart: [
    'LIQUIDITY_KEY_LEVEL',
    'LIQUIDITY_MARKER',
    'COB_SNAPSHOT',
    'LARGE_TRADE',
    'LEVEL_REACTION',
    'ABSORPTION',
    'SWEEP',
    'VOLUME_PROFILE',
    // The whole news window arrives in one latest-only frame, and only the chart's
    // time axis draws it, so it is a section topic rather than a base one.
    'NEWS_STATE',
  ],
  flow: ['COB_SNAPSHOT', 'REGIME_UPDATE', 'SVI_ALERT', 'LIQUIDITY_MARKER', 'REGIME_TRANSITION'],
  orderflow: [
    'ABSORPTION',
    'SWEEP',
    'LARGE_TRADE',
    'LARGE_TRADE_FT',
    'LIQUIDITY_MARKER',
    'LEVEL_REACTION',
    'EPISODE',
  ],
  structure: ['LIQUIDITY_KEY_LEVEL', 'VOLUME_PROFILE', 'LEVEL_REACTION', 'COB_SNAPSHOT'],
  options: ['UOA'],
  intel: ['OUTLOOK', 'SPECIALIST_CYCLE'],
};

/** Active-product topics for a section = base ∪ section topics (deduped). */
export function topicsForSection(section: SectionId): readonly ContractEventType[] {
  return dedupeTopics([...BASE_TOPICS, ...SECTION_TOPICS[section]]);
}

/**
 * The live heatmap column (heatmap POC Phase 2, D357).
 *
 * Cast for the same reason `KILLZONE_UPDATE` above is: it is deliberately
 * absent from `ws_contract.json` (D23), because it is a binary BKH2 frame and
 * not a JSON broadcast, so it has no event shape to declare there.
 */
export const HEAT_TOPIC = 'HEAT_COLUMN' as ContractEventType;

/**
 * Whether this page asked for the live column, `?heat=1`.
 *
 * Off by default and asked for explicitly, which no other topic in this file
 * is. Every other entry is a broadcast the server emits whether or not anybody
 * listens; the column tail is PRODUCED on demand, so subscribing is what makes
 * the server walk the book twenty times a second. Until Phase 3 renders it
 * there is nothing to see for that cost, and after Phase 3 it is still a
 * measurement surface rather than a dashboard default.
 *
 * A query parameter and not a build flag: the operator turns it on in the tab
 * they already have open, and turns it off by closing it.
 */
export function liveHeatRequested(search: string = window.location.search): boolean {
  return new URLSearchParams(search).get('heat') === '1';
}

/**
 * Everything the ACTIVE product subscribes to. One function and not a line at
 * each call site: the boot connection in `DataSourceProvider` and the route
 * effect in `ProductProvider` both answer this question, and two answers that
 * drift is the shape of the defect the phase-end council found one layer down.
 */
export function activeProductTopics(
  section: SectionId | undefined,
  options: { heat?: boolean; extra?: readonly ContractEventType[] } = {},
): readonly ContractEventType[] {
  const base = section ? topicsForSection(section) : BASE_TOPICS;
  const routed = options.heat ? dedupeTopics([...base, HEAT_TOPIC]) : base;
  return withExtraTopics(routed, options.extra ?? []);
}

/**
 * A route's topic set plus what the notifier needs on that connection. The
 * notifier watches every product on every route, so its topics ride whichever
 * set the route gave the connection: active, peek or watchlist.
 */
export function withExtraTopics(
  base: readonly ContractEventType[],
  extra: readonly ContractEventType[],
): readonly ContractEventType[] {
  return extra.length === 0 ? base : dedupeTopics([...base, ...extra]);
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
