import type { ReactNode } from 'react';
import './SummaryStrip.css';

export interface SummaryStripProps {
  /** Section strip title, e.g. "FLOW". */
  title: string;
  /** Headline chips (click-to-scroll `Chip`s). */
  children?: ReactNode;
  /** Show the LIVE pulse dot (default true). */
  live?: boolean;
  /** Muted note after the LIVE label. */
  note?: string;
  /** Freshness annotation (e.g. "AS OF 20:59 UTC") — the last-info timestamp for a
   *  market-closed page. Tertiary text; omitted until a frame is seen. */
  asOf?: string;
}

/** Sticky per-section summary strip (§3.3) with backdrop blur and a LIVE pulse
 *  dot; the pulse animation only runs when prefers-reduced-motion allows it. */
export function SummaryStrip({ title, children, live = true, note, asOf }: SummaryStripProps) {
  return (
    <div className="strip">
      <span className="title">{title}</span>
      {children}
      {live && (
        <span className="live">
          <span className="dot" data-testid="live-dot" />
          LIVE
          {note !== undefined && <span className="low"> · {note}</span>}
          {asOf !== undefined && <span className="low"> · {asOf}</span>}
        </span>
      )}
    </div>
  );
}
