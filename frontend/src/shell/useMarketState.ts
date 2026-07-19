import { useEffect, useState } from 'react';
import { useDataSource } from '../app/dataSourceContext';
import { finiteNumber, str } from '../lib/guard';
import { useProduct } from '../products/productContext';

/**
 * Market-open state derived from the ACTIVE product's KILLZONE_UPDATE stream
 * (extracted verbatim from KillzoneChip's closed-aware logic). The killzone loop
 * broadcasts ~every 30s ONLY while the market is open, so a frame OLDER than
 * `STALE_AFTER_S` (3 cadences) — or no frame at all — means the market is closed.
 * Staleness is re-evaluated on a coarse ~30s interval tick + immediately on each
 * fresh frame — NEVER a per-render `Date.now()` in the hot path.
 *
 * `open = ts !== null && nowSec − ts <= 90` (absent OR stale → closed). Consumers
 * (StatusDot is UNKEYED in the TopBar) rely on the subscription effect resetting
 * name/ts to null on `active` change so a product switch never re-serves the
 * previous product's frame.
 */

const STALE_AFTER_S = 90; // 3 × the 30s broadcast cadence
const TICK_MS = 30_000;

interface MarketState {
  open: boolean;
  name: string | null;
  ts: number | null;
  stale: boolean;
}

export function useMarketState(): MarketState {
  const ds = useDataSource();
  const { active } = useProduct();
  const [name, setName] = useState<string | null>(null);
  // newest frame ts (epoch seconds — the worker coerces the ISO `ts` at the boundary).
  const [ts, setTs] = useState<number | null>(null);
  const [nowSec, setNowSec] = useState<number>(() => Math.floor(Date.now() / 1000));

  // StatusDot is UNKEYED in the TopBar (no remount on product switch), so reset
  // name/ts on `active` change — otherwise the previous product's frame would keep
  // the dot "open" until the new product's first killzone frame. React's documented
  // "adjust state on prop change" pattern (a guarded setState during render, never in
  // an effect) — runs once per switch, then the guard is false.
  const [prevActive, setPrevActive] = useState(active);
  if (prevActive !== active) {
    setPrevActive(active);
    setName(null);
    setTs(null);
  }

  useEffect(() => {
    return ds.subscribe(active, 'KILLZONE_UPDATE', (ev) => {
      const n = str((ev as { name?: unknown }).name);
      const frameTs = finiteNumber((ev as { ts?: unknown }).ts);
      if (n) setName(n);
      if (frameTs !== null) {
        setTs(frameTs);
        // A fresh frame re-evaluates staleness immediately (reopen at once).
        setNowSec(Math.floor(Date.now() / 1000));
      }
    });
  }, [ds, active]);

  // Re-evaluate staleness on a coarse interval tick (not per-render). Cleaned up on unmount.
  useEffect(() => {
    const id = setInterval(() => setNowSec(Math.floor(Date.now() / 1000)), TICK_MS);
    return () => clearInterval(id);
  }, []);

  const stale = ts !== null && nowSec - ts > STALE_AFTER_S;
  const open = ts !== null && nowSec - ts <= STALE_AFTER_S;
  return { open, name, ts, stale };
}
