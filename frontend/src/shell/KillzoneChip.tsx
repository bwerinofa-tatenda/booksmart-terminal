import { Chip } from '../components/Chip';
import { useMarketState } from './useMarketState';

/**
 * Killzone chip (D14, P3-0 reconciliation) — closed-aware (round-4 FIX 2). k="KZ",
 * value = the current session name from `KILLZONE_UPDATE`, sourced from the shared
 * `useMarketState` hook. The killzone loop broadcasts every ~30s ONLY while the
 * market is open, so a weekend / market-closed gap leaves the last frame re-served
 * forever; instead of freezing on a stale name, a closed market — a frame OLDER than
 * the hook's staleness floor, OR no frame at all (fresh deploy / cleared state) —
 * renders the session slot as the no-data dash `—` (operator 2026-07-19; the strip's
 * MARKET CLOSED badge carries the closed state). A fresh frame resumes the name at reopen.
 *
 * Display-only: the flow dashboard's own killzone state (useFlowLive) and the chart
 * session bands (HELLO `sessions`) are untouched — only this chip's rendering knows
 * about the closed state. Reset-on-product-switch is a `key` remount at the call site.
 */

export function KillzoneChip() {
  const { name, open } = useMarketState();

  // Tristate: only a FRESH frame (open === true) shows the session name. Both null
  // (no frame yet → neutral, the product-switch window) and false (a seen frame gone
  // stale → closed) render the same no-data dash — but they are DISTINCT states, so the
  // guard is an explicit `!== true`, not a `!open` truthiness that would silently treat
  // any future closed-specific rendering as also covering the neutral window.
  if (open !== true) return <Chip k="KZ">—</Chip>;
  return <Chip k="KZ">{name ?? '—'}</Chip>;
}
