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
 * ⚠ On GC it may stand through live trading for one more session, for a reason that
 * is NOT a publisher fault. The server-side persistence that writes the replay
 * state file only reached production on 2026-07-24T22:39Z — after that week's last
 * close — so GC's file is still the fossil the pre-relaunch container left at
 * 2026-07-19T23:05, and seven types (`PRICE_TICK`, `KILLZONE_UPDATE`,
 * `REGIME_UPDATE`, `VOLUME_PROFILE`, `COB_SNAPSHOT`, `OPTIONS_LADDER`,
 * `HEDGING_PRESSURE`) restore from it looking a week old. The publish path itself is
 * healthy — measured on the surface that was actually live, ES served 517–554-frame
 * replay rings to clients right through Friday 2026-07-24. The first live session
 * overwrites the fossil and the badge goes back to being transient by itself, with
 * no change here. (An earlier revision of this comment asserted the opposite — that
 * the publishers were dead and ES/NQ had never published anything. That was measured
 * off the same not-yet-written file and is withdrawn; see
 * docs/work-inventory-ui-2026-07-26.md U1.)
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
