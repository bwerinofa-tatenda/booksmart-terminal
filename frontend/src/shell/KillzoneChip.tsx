import { Chip } from '../components/Chip';
import { useMarketState } from './useMarketState';

/**
 * Killzone chip (D14, P3-0 reconciliation) — closed-aware (round-3 FIX 2). k="KZ",
 * value = the current session name from `KILLZONE_UPDATE`, sourced from the shared
 * `useMarketState` hook. The killzone loop broadcasts every ~30s ONLY while the
 * market is open, so a weekend / market-closed gap leaves the last frame re-served
 * forever; instead of freezing on a stale name, a frame OLDER than the hook's
 * staleness floor flips the chip to `CLOSED · last <name>` (house tertiary style).
 * A fresh frame resumes the live name automatically at reopen.
 *
 * Display-only: the flow dashboard's own killzone state (useFlowLive) and the chart
 * session bands (HELLO `sessions`) are untouched — only this chip's rendering knows
 * about CLOSED. Reset-on-product-switch is a `key` remount at the call site.
 */

export function KillzoneChip() {
  const { name, stale } = useMarketState();

  if (name === null) return <Chip k="KZ">—</Chip>;

  if (stale) {
    return (
      <Chip k="KZ" className="kz-closed">
        CLOSED <span className="k">· last {name}</span>
      </Chip>
    );
  }
  return <Chip k="KZ">{name}</Chip>;
}
