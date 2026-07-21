import type { ReactNode } from 'react';
import './SummaryStrip.css';

export interface SummaryStripProps {
  /** Section strip title, e.g. "FLOW". */
  title: string;
  /** Headline chips (click-to-scroll `Chip`s). */
  children?: ReactNode;
  /** Show the LIVE pulse dot (default true). */
  live?: boolean;
  /** Market state (from `useMarketState().open`): true → green pulsing LIVE,
   *  false → red steady MARKET CLOSED, null → neutral idle dot (no frame seen for
   *  this product yet — suppresses the product-switch flash). Omitted → the legacy
   *  static LIVE badge (dev-only surfaces without the product/data contexts). */
  marketOpen?: boolean | null;
  /** Muted note after the LIVE label. */
  note?: string;
  /** Freshness annotation (e.g. "AS OF FRI 20:59 UTC") — the last-info timestamp for a
   *  market-closed page. Tertiary text; omitted until a frame is seen. */
  asOf?: string;
}

/** Sticky per-section summary strip (§3.3) with backdrop blur and a LIVE pulse
 *  dot; the pulse animation only runs when prefers-reduced-motion allows it.
 *  With `marketOpen` wired, the badge mirrors the market state instead of the
 *  static design-era LIVE label. */
export function SummaryStrip({ title, children, live = true, marketOpen, note, asOf }: SummaryStripProps) {
  const closed = marketOpen === false;
  // null = no killzone frame seen for this product yet → neutral (idle dot, no
  // LIVE / no MARKET CLOSED word) so a product switch doesn't flash MARKET CLOSED.
  const neutral = marketOpen === null;
  const label = neutral ? '' : closed ? 'MARKET CLOSED' : 'LIVE';
  return (
    <div className="strip">
      <span className="title">{title}</span>
      {children}
      {live && (
        <span className="live">
          <span className={neutral ? 'dot idle' : closed ? 'dot down' : 'dot'} data-testid="live-dot" />
          {label}
          {/* the ` · ` separator FOLLOWS a word — drop the leading dot when the label is
              empty (neutral state) so the strip never shows a dangling '· note'. */}
          {note !== undefined && <span className="low">{label ? ' · ' : ''}{note}</span>}
          {asOf !== undefined && <span className="low">{label || note !== undefined ? ' · ' : ''}{asOf}</span>}
        </span>
      )}
    </div>
  );
}
