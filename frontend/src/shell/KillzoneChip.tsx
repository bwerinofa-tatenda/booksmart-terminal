import { useEffect, useState } from 'react';
import { Chip } from '../components/Chip';
import { useDataSource } from '../app/dataSourceContext';
import { finiteNumber, str } from '../lib/guard';
import { useProduct } from '../products/productContext';

/**
 * Killzone chip (D14, P3-0 reconciliation) — closed-aware (round-3 FIX 2). k="KZ",
 * value = the current session name from `KILLZONE_UPDATE`. The killzone loop
 * broadcasts every ~30s ONLY while the market is open, so a weekend / market-closed
 * gap leaves the last frame re-served forever; instead of freezing on a stale name,
 * a frame OLDER than `STALE_AFTER_S` (3 broadcast cadences) flips the chip to
 * `CLOSED · last <name>` (house tertiary style). Staleness is re-evaluated on a
 * ~30s interval tick + on each fresh frame — NEVER a per-render `Date.now()` in the
 * hot path. A fresh frame resumes the live name automatically at reopen.
 *
 * Display-only: the flow dashboard's own killzone state (useFlowLive) and the chart
 * session bands (HELLO `sessions`) are untouched — only this chip's rendering knows
 * about CLOSED. Reset-on-product-switch is a `key` remount at the call site.
 */

const STALE_AFTER_S = 90; // 3 × the 30s broadcast cadence
const TICK_MS = 30_000;

export function KillzoneChip() {
  const ds = useDataSource();
  const { active } = useProduct();
  const [name, setName] = useState<string | null>(null);
  // newest frame ts (epoch seconds — the worker coerces the ISO `ts` at the boundary).
  const [ts, setTs] = useState<number | null>(null);
  const [nowSec, setNowSec] = useState<number>(() => Math.floor(Date.now() / 1000));

  useEffect(() => {
    return ds.subscribe(active, 'KILLZONE_UPDATE', (ev) => {
      const n = str((ev as { name?: unknown }).name);
      const frameTs = finiteNumber((ev as { ts?: unknown }).ts);
      if (n) setName(n);
      if (frameTs !== null) {
        setTs(frameTs);
        // A fresh frame re-evaluates staleness immediately (resume the live name at reopen).
        setNowSec(Math.floor(Date.now() / 1000));
      }
    });
  }, [ds, active]);

  // Re-evaluate staleness on a coarse interval tick (not per-render). Cleaned up on unmount.
  useEffect(() => {
    const id = setInterval(() => setNowSec(Math.floor(Date.now() / 1000)), TICK_MS);
    return () => clearInterval(id);
  }, []);

  if (name === null) return <Chip k="KZ">—</Chip>;

  const stale = ts !== null && nowSec - ts > STALE_AFTER_S;
  if (stale) {
    return (
      <Chip k="KZ" className="kz-closed">
        CLOSED <span className="k">· last {name}</span>
      </Chip>
    );
  }
  return <Chip k="KZ">{name}</Chip>;
}
