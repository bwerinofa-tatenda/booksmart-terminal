import { useMarketState } from './useMarketState';

/**
 * Market status dot (§5 P3): derived from the ACTIVE product's KILLZONE_UPDATE
 * stream via `useMarketState`. Open → the base `stat-dot` (green) design; closed
 * (no fresh killzone frame within the staleness floor) → the `down` (red) design.
 * No animation (one-shot rule).
 */
export function StatusDot() {
  const { open } = useMarketState();

  const cls = open ? '' : ' down';
  const title = open ? 'Market open' : 'Market closed';

  return <div className={`stat-dot${cls}`} title={title} />;
}
