import type { ReactNode } from 'react';
import type { MarketPhase } from '../shell/useMarketState';
import './SummaryStrip.css';

/** Break-resume wall clock, e.g. "16:30" — ET is where the exchange calendar lives, and
 *  the only place the halt window is stated anywhere in the product. */
const ET_HM = new Intl.DateTimeFormat('en-GB', {
  timeZone: 'America/New_York',
  hour: '2-digit',
  minute: '2-digit',
  hour12: false,
});

/** ISO → "HH:MM" ET, or `null` for anything unparseable — `Intl.format` THROWS on an
 *  Invalid Date, and a malformed wire value must not take the whole strip down with it. */
function etHm(iso: string): string | null {
  const ms = Date.parse(iso);
  return Number.isFinite(ms) ? ET_HM.format(new Date(ms)) : null;
}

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
  /** Market tristate (from `useMarketState().phase`). `'break'` replaces the empty
   *  neutral label with SCHEDULED BREAK — a 16:15–16:30 ET halt is a working page with
   *  a known resume time, not a dead one (#112, D123). Every other value defers to
   *  `marketOpen`. */
  marketPhase?: MarketPhase | null;
  /** ISO end of the current break (from `useMarketState().resumesAt`) — rendered as the
   *  RESUMES clock. The window is NEVER hardcoded here; it comes off the backend's
   *  `MarketHoursSpec`, which is the one copy of the exchange calendar. */
  resumesAt?: string | null;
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
export function SummaryStrip({
  title,
  children,
  live = true,
  marketOpen,
  marketPhase,
  resumesAt,
  note,
  asOf,
}: SummaryStripProps) {
  const closed = marketOpen === false;
  // null = no killzone frame seen for this product yet, OR a scheduled break → neutral
  // (idle dot) so a product switch doesn't flash MARKET CLOSED and a halt doesn't either.
  const neutral = marketOpen === null;
  // A break is the ONE case that fills the neutral label: silence and a scheduled halt
  // look identical on the wire, and the resume time is the whole reason to say anything.
  const onBreak = neutral && marketPhase === 'break';
  const resumes = onBreak && resumesAt ? etHm(resumesAt) : null;
  const label = onBreak
    ? `SCHEDULED BREAK${resumes ? ` · RESUMES ${resumes} ET` : ''}`
    : neutral
      ? ''
      : closed
        ? 'MARKET CLOSED'
        : 'LIVE';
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
