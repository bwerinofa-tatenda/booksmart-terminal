import { useEffect, useState } from 'react';
import { useMarketState } from './useMarketState';

/**
 * Top-bar clock (§5 P3): CAT `HH:MM:SS` (bold) + the CAT date, via `Intl` with an
 * explicit time zone (no tz library, D20). 1s tick; StrictMode-idempotent.
 *
 * The date line also carries the CURRENT KILLZONE in short form (operator
 * 2026-07-26), from the same `useMarketState` frame the KZ chip and status dot
 * read. Market-open only: when the market is closed the suffix is omitted
 * entirely rather than dashed — a dash reads as "session unknown", and at 03:00
 * on a Sunday the truth is "no session". Appended to the existing date line so
 * the clock keeps its two-line height and cannot re-break the top bar.
 */

/** Backend session vocabulary (killzones/scheduler.py get_current_session). An
 *  unmapped name falls through verbatim, so a newly added session shows up long
 *  rather than silently vanishing. */
const KZ_SHORT: Record<string, string> = {
  SYDNEY: 'SYD',
  ASIA: 'ASIA',
  LONDON: 'LDN',
  NEW_YORK: 'NY',
};
const TIME_FMT = new Intl.DateTimeFormat('en-GB', {
  timeZone: 'Africa/Harare',
  hour: '2-digit',
  minute: '2-digit',
  second: '2-digit',
  hour12: false,
});
const DATE_FMT = new Intl.DateTimeFormat('en-GB', {
  timeZone: 'Africa/Harare',
  day: 'numeric',
  month: 'long',
  year: 'numeric',
});

function read(): { time: string; date: string } {
  const now = new Date();
  return { time: TIME_FMT.format(now), date: DATE_FMT.format(now) };
}

export function Clocks() {
  const [t, setT] = useState(read);
  const { name, open } = useMarketState();

  useEffect(() => {
    const id = setInterval(() => setT(read()), 1000);
    return () => clearInterval(id);
  }, []);

  // `open !== true` covers BOTH closed and the neutral no-frame-yet window, so the
  // suffix never flashes a session name the hook has not confirmed is current.
  const kz = open === true && name ? (KZ_SHORT[name] ?? name) : null;

  return (
    <div className="clock">
      <b className="num">{t.time}</b>
      <span>
        {t.date}
        {kz ? ` · ${kz}` : ''}
      </span>
    </div>
  );
}
