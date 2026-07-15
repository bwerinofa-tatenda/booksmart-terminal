import { useEffect, useState } from 'react';

/**
 * Top-bar clocks (§5 P3): NY `HH:MM:SS` (bold) + a CAT line, via `Intl` with
 * explicit time zones (no tz library, D20). 1s tick; StrictMode-idempotent.
 */
const NY_FMT = new Intl.DateTimeFormat('en-GB', {
  timeZone: 'America/New_York',
  hour: '2-digit',
  minute: '2-digit',
  second: '2-digit',
  hour12: false,
});
const CAT_FMT = new Intl.DateTimeFormat('en-GB', {
  timeZone: 'Africa/Harare',
  hour: '2-digit',
  minute: '2-digit',
  hour12: false,
});

function read(): { ny: string; cat: string } {
  const now = new Date();
  return { ny: NY_FMT.format(now), cat: CAT_FMT.format(now) };
}

export function Clocks() {
  const [t, setT] = useState(read);

  useEffect(() => {
    const id = setInterval(() => setT(read()), 1000);
    return () => clearInterval(id);
  }, []);

  return (
    <div className="clock">
      <b className="num">{t.ny}</b>
      <span>
        NY · <i className="num" style={{ fontStyle: 'normal' }}>{t.cat}</i> CAT
      </span>
    </div>
  );
}
