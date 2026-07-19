import { useEffect, useState } from 'react';

/**
 * Top-bar clock (§5 P3): CAT `HH:MM:SS` (bold) + the CAT date, via `Intl` with an
 * explicit time zone (no tz library, D20). 1s tick; StrictMode-idempotent.
 */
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

  useEffect(() => {
    const id = setInterval(() => setT(read()), 1000);
    return () => clearInterval(id);
  }, []);

  return (
    <div className="clock">
      <b className="num">{t.time}</b>
      <span>{t.date}</span>
    </div>
  );
}
