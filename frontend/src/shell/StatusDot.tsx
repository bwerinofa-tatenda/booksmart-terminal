import { useMarketState } from './useMarketState';

/**
 * Market status dot (§5 P3): derived from the ACTIVE product's KILLZONE_UPDATE
 * stream via `useMarketState`. Open → the base `stat-dot` (green) design; closed
 * (a frame was seen but has gone stale) → the `down` (red) design; null (no frame
 * seen for this product yet — fresh deploy / just after a product switch) → the
 * neutral `idle` dot (dim --ink-low, no glow) — the section strips' no-data idiom,
 * NOT the amber `connecting` warn (which reads as a connection problem) — so a switch
 * never flashes red. No animation (one-shot rule).
 */
export function StatusDot() {
  const { open } = useMarketState();

  const cls = open === null ? ' idle' : open ? '' : ' down';
  const title = open === null ? 'Awaiting market data' : open ? 'Market open' : 'Market closed';

  return <div className={`stat-dot${cls}`} title={title} />;
}
