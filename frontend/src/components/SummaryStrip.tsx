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
}

/** Sticky per-section summary strip (§3.3) with backdrop blur and a LIVE pulse
 *  dot; the pulse animation only runs when prefers-reduced-motion allows it. */
export function SummaryStrip({ title, children, live = true, note }: SummaryStripProps) {
  return (
    <div className="strip">
      <span className="title">{title}</span>
      {children}
      {live && (
        <span className="live">
          <span className="dot" data-testid="live-dot" />
          LIVE
          {note !== undefined && <span className="low"> · {note}</span>}
        </span>
      )}
    </div>
  );
}
