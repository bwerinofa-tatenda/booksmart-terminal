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
 * ⚠ It is NOT transient today, and is not written as though it were. Three types on
 * every route — `PRICE_TICK`, `OPTIONS_LADDER`, `KILLZONE_UPDATE` — have no
 * publisher at all (bug register 2026-07-24 §S43), so they restore and are never
 * overwritten: on GC the badge stands through live trading. That is why it names
 * the offending feeds and dates each one rather than saying a flat "stale" — a
 * standing warning that stays specific remains diagnostic, whereas a standing
 * warning that says nothing becomes chrome the operator learns to look past. When
 * the publish side is fixed the badge goes back to being transient on its own; the
 * wording needs no change.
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
  // One dead feed is worth naming outright; past that the name list moves to the
  // tooltip and the badge carries a count, so the top bar cannot be pushed around by
  // how many feeds happen to be down.
  const label = entries.length === 1 ? entries[0][0] : `${entries.length} FEEDS`;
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
      <Badge variant="bear">
        NOT LIVE · {label} · AS OF {when}
      </Badge>
    </span>
  );
}
