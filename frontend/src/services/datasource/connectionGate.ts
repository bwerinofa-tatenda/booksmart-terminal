/**
 * Shared connection gate (D-H1). On-mount `get_history`/request hydrates must NOT fire
 * before the live WS handshake completes: `ConnectionManager.request` rejects instantly
 * while connecting, and a hydrate's empty catch has no retry — so on a live cold start the
 * load is silently lost. These helpers defer the fetch until the product's connection
 * reports `connected` (subscribing `useConnectionStore` — the mirror the ConnectionManager
 * drives), then fire it, and (for `onEachConnect`) re-fire it on every reconnect so a WS
 * outage self-heals instead of leaving a permanent hole. Under the mock (always connected)
 * the fetch fires immediately.
 *
 * ONE shared definition consumed by every hydrate (chart history + overlays + the P7-P9
 * structure/options/intel hydrates) — never re-copied per hook.
 */

import type { ProductId } from '../../products/registry';
import { useConnectionStore } from '../../store/connection';
import type { DataSource } from './DataSource';

/** Run `fn` now if connected, else once the product's connection first reports connected. */
export function runWhenConnected(ds: DataSource, product: ProductId, fn: () => void): () => void {
  if (ds.connectionState(product).state === 'connected') {
    fn();
    return () => {};
  }
  const unsub = useConnectionStore.subscribe((s) => {
    if (s.byProduct[product]?.state === 'connected') {
      unsub();
      fn();
    }
  });
  return unsub;
}

/**
 * Run `fn` now if connected AND again on every subsequent reconnect (rising edge of the
 * product's connection). Unlike `runWhenConnected` this stays subscribed, so a WS outage →
 * reconnect re-hydrates instead of leaving a permanent hole; the re-hydrate is dedup-merged
 * downstream.
 *
 * `fn(isReconnect)`: the FIRST connection after mount is the initial hydration (`false`) —
 * even when the mount begins disconnected and connects later; every subsequent rising edge
 * is a reconnect (`true`).
 */
export function onEachConnect(
  ds: DataSource,
  product: ProductId,
  fn: (isReconnect: boolean) => void,
): () => void {
  let connected = ds.connectionState(product).state === 'connected';
  let everConnected = connected;
  if (connected) fn(false);
  return useConnectionStore.subscribe((s) => {
    const now = s.byProduct[product]?.state === 'connected';
    if (now && !connected) {
      fn(everConnected); // first-ever connect → initial (false); later → reconnect (true)
      everConnected = true;
    }
    connected = now;
  });
}
