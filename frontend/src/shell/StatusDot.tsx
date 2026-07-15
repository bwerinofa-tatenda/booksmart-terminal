import { useConnectionStore } from '../store/connection';
import { useProduct } from '../products/productContext';

/**
 * Feed status dot (§5 P3): the ACTIVE product's connection state → color. No
 * animation (one-shot rule). connected → bull + glow ring; connecting/reconnecting
 * → warn; disconnected / auth-failed → bear.
 */
export function StatusDot() {
  const { active } = useProduct();
  const state = useConnectionStore((s) => s.byProduct[active]?.state) ?? 'idle';

  let cls = '';
  let title = 'Feed connected · WS live';
  if (state === 'idle' || state === 'connecting') {
    cls = ' connecting';
    title = 'Connecting…';
  } else if (state === 'reconnecting') {
    cls = ' connecting';
    title = 'Reconnecting…';
  } else if (state !== 'connected') {
    // disconnected / unauthorized / stopped
    cls = ' down';
    title = 'Disconnected';
  }

  return <div className={`stat-dot${cls}`} title={title} />;
}
