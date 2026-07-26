import { Badge } from '../components/Badge';
import { useProduct } from '../products/productContext';
import { useRestoredTypes } from '../store/staleness';

/**
 * Restored-state badge (S43): shown when the ACTIVE product's screen is being
 * served, wholly or in part, from the server's saved replay rings instead of live
 * data — e.g. a weekend restart re-seeding Friday's book.
 *
 * Without it the surface is silently indistinguishable from live: the server sends
 * a restored frame byte-for-byte as it sends a live one, and a snapshot that has
 * not moved since the close looks exactly like a quiet live one. The stamp the
 * server adds at restore time is the ONLY signal, so it has to be visible.
 *
 * It clears per event TYPE as live frames replace the restored ones, and hides
 * entirely once everything on screen is live.
 *
 * ⚠ It is NOT transient today. Measured 2026-07-26 across all three products: since
 * the 2026-07-20 relaunch the ONLY types ever published to the replay ring are
 * `DELTA` and `SVI`. Seven more restore on GC and are never overwritten
 * (`PRICE_TICK`, `KILLZONE_UPDATE`, `REGIME_UPDATE`, `VOLUME_PROFILE`,
 * `COB_SNAPSHOT`, `OPTIONS_LADDER`, `HEDGING_PRESSURE`), and ES/NQ have never
 * published any of them at all — so on GC the badge stands through live trading.
 * That is bug register §S43 / U1, not a badge defect; when the publish side is
 * fixed the badge goes back to being transient on its own with no wording change.
 *
 * The headline carries the date only. Naming or counting the held feeds was tried
 * and removed at the operator's instruction (2026-07-26): the pill is read as "the
 * last time we got data", and a 290px headline was wide enough to push the hedging
 * strip off the top bar. The per-feed breakdown lives in the tooltip, which is
 * where the diagnostic detail belongs and costs no layout.
 */

/**
 * CAT `Ddd DD Mmm HH:MM` — the top bar's clock zone (Clocks.tsx), via `Intl`, no tz
 * library (D20). The DATE is carried, not just the weekday: these restores run to
 * five days old, and a bare "Sun 23:05" on a Saturday reads as last night.
 */
const AS_OF_FMT = new Intl.DateTimeFormat('en-GB', {
  timeZone: 'Africa/Harare',
  weekday: 'short',
  day: '2-digit',
  month: 'short',
  hour: '2-digit',
  minute: '2-digit',
  hour12: false,
});

const at = (epochSeconds: number): string => AS_OF_FMT.format(new Date(epochSeconds * 1000));

export function StaleBadge() {
  const { active } = useProduct();
  const held = useRestoredTypes(active);

  const entries = held === undefined ? [] : Object.entries(held);
  if (entries.length === 0) return null;

  // Oldest first. The headline answers "how stale is the most out-of-date thing I am
  // looking at?", so a partially-recovered screen must not advertise the age of its
  // freshest survivor; the tooltip then leads with the worst offender.
  entries.sort((a, b) => a[1] - b[1]);
  const when = at(entries[0][1]);
  const detail = entries.map(([type, epoch]) => `  ${type} — ${at(epoch)}`).join('\n');

  return (
    <span
      className="stale-asof"
      role="status"
      title={
        `Restored from the server's saved replay state — these feeds are showing ` +
        `STORED data, not live:\n${detail}\n\n` +
        `Each clears by itself the moment a live frame of that type arrives.`
      }
    >
      <Badge variant="bear">NOT LIVE · AS OF {when}</Badge>
    </span>
  );
}
