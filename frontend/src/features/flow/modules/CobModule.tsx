/**
 * CobModule (#m-cob, span 7) — "ORDER BOOK · COB". Header badge = "{state} ±{shift}t · {dwell}",
 * the confidence deliberately off it (D490 §3.1); each of the three parts is dropped when null.
 * DepthBar from `balance.bid_pct` (a 0–1 FRACTION → ×100); BID/ASK totals are
 * CLIENT sums over the bins (not on the wire). Empty book (frame present, null balance)
 * → "book empty"; NO frame at all (cob null — closed-market restart, COB is not persisted
 * so it can't be seeded, round-3 FIX 7) → "no book data · market closed". Four newest
 * LIQUIDITY_MARKERs + a NEAR-BBO gauge from `near_bid_pct`.
 */

import { Badge } from '../../../components/Badge';
import { EmptyState } from '../../../components/EmptyState';
import { ModuleCard } from '../../../components/ModuleCard';
import { DepthBar } from '../../../components/micro/DepthBar';
import { Gauge } from '../../../components/micro/Gauge';
import { fmtCompact, fmtDeltaFull, fmtPrice } from '../../../products/format';
import type { CobRegime } from '../../../types/events';
import type { CobView, MarkerView } from '../useFlowLive';

/** Coarser than `fmtAge` below, which has no hours branch (D490 §3.3).
 *  Takes the dwell rather than an epoch: the wire measures it on the feed clock,
 *  so the browser's own clock never enters the arithmetic (D499 council F4). */
function fmtDwell(dwellSeconds: number): string {
  const s = Math.max(0, Math.floor(dwellSeconds));
  if (s < 60) return `${s}s`;
  if (s < 3600) return `${Math.floor(s / 60)}m`;
  if (s < 86400) return `${Math.floor(s / 3600)}h`;
  return `${Math.floor(s / 86400)}d`;
}

/** The two bases D490 §3.2 defines, as complete subject phrases. A newer backend
 *  may send a third, and the right answer for one we cannot describe is to
 *  describe nothing. 'avg' said "both sides" and that was false (D505 C3). */
const BASIS_SUBJECT: Record<string, string> = {
  avg: 'the resting book, averaged across its two sides,',
  max: 'the larger side of the resting book',
};

function fmtShift(ticks: number | null, basis: string | null): string | null {
  if (ticks === null) return null;
  // 'avg' is the only signed basis and the sign is the direction of the drift,
  // so it must survive to the chip. 'max' is a magnitude, and an unrecognised
  // basis gets the same treatment: a sign we cannot justify is a false claim.
  const signed = basis === 'avg';
  const n = signed ? ticks : Math.abs(ticks);
  const sign = signed && n > 0 ? '+' : '';
  return `${sign}${n.toFixed(1)}t`;
}

function headerBadge(regime: CobRegime | null): string {
  if (!regime || regime.state === null) return '—';
  const parts = [regime.state];
  const shift = fmtShift(regime.shiftTicks, regime.shiftBasis);
  if (shift !== null) parts.push(shift);
  if (regime.dwellSeconds !== null) parts.push(`· ${fmtDwell(regime.dwellSeconds)}`);
  return parts.join(' ');
}

function regimeHelp(regime: CobRegime | null): string | undefined {
  if (!regime || regime.state === null) return undefined;
  // Each clause is gated on the field it describes. On a session start and on
  // the older-backend path the chip is the bare label, and copy promising a
  // number that is not there sends the reader looking for it.
  const parts = ['Book structure, not price.'];
  if (regime.shiftTicks !== null) {
    const subject = BASIS_SUBJECT[regime.shiftBasis ?? ''] ?? 'the resting book';
    parts.push(
      `${subject} moved its volume-weighted centre of mass by this many ` +
        `ticks relative to the mid, comparing the recent half of the depth ` +
        `window against the older half.`,
    );
  }
  if (regime.dwellSeconds !== null) parts.push('The time is how long this label has held.');
  return parts.join(' ');
}

function pad2(n: number): string {
  return n < 10 ? `0${n}` : `${n}`;
}

function fmtAge(ts: number | null): string {
  if (ts === null) return '—';
  const age = Math.max(0, Math.floor(Date.now() / 1000) - ts);
  if (age < 60) return `${age}s`;
  return `${Math.floor(age / 60)}m ${pad2(age % 60)}s`;
}

function MarkerRow({ m, decimals }: { m: MarkerView; decimals: number }) {
  const variant =
    m.eventType === 'STACKING' ? 'bull' : m.eventType === 'PULLING' ? 'bear' : 'neut';
  return (
    <div className="mkrow num">
      <Badge variant={variant}>{m.eventType}</Badge>
      <b>{fmtPrice(m.price, decimals)}</b>
      <span className="muted">
        {m.side} · size {m.sizeBucket} · {fmtDeltaFull(m.volumeDelta)}
      </span>
      {m.atKeyLevel && <span className="tag">AT KEY LEVEL</span>}
      <span style={{ flex: 1 }} />
      <span className="low">{fmtAge(m.ts)}</span>
    </div>
  );
}

export function CobModule({
  cob,
  markers,
  decimals,
}: {
  cob: CobView | null;
  markers: readonly MarkerView[];
  decimals: number;
}) {
  const bidPct = cob?.balance?.bid_pct ?? null; // 0..1 fraction, or null (empty book / no frame)
  // No COB frame at all (cob === null) means the book was never delivered — market closed
  // after a restart (COB is not persisted → not seedable). A frame with a null balance is a
  // genuinely EMPTY live book. The two must not read the same (round-3 FIX 7).
  const noFrame = cob === null;
  const nearBid = cob?.balance?.near_bid_pct ?? null;
  const regimeLabel = cob?.regime?.state ?? null;
  const bidPct100 = bidPct === null ? 0 : Math.round(bidPct * 100);
  const nearPct100 = nearBid === null ? 0 : Math.round(nearBid * 100);

  return (
    <ModuleCard
      title="ORDER BOOK · COB"
      moduleId="cob"
      span={15}
      badge={
        <Badge variant="neut" title={regimeHelp(cob?.regime ?? null)}>
          {headerBadge(cob?.regime ?? null)}
        </Badge>
      }
    >
      {bidPct === null ? (
        <EmptyState title={noFrame ? 'no book data · market closed' : 'book empty'} />
      ) : (
        <DepthBar
          bidPct={bidPct * 100}
          bidLabel={`BID ${bidPct100}% · ${fmtCompact(cob?.bidTotal)}`}
          askLabel={`${fmtCompact(cob?.askTotal)} · ${100 - bidPct100}% ASK`}
        />
      )}
      {/* Permanent, not hover-only: the label is the single most misread thing on
          this card, and a hover is invisible on touch and to a passing glance.
          Gated on there BEING a label, not on the depth bar: an empty live book
          still carries a regime and still needs the gloss. */}
      {regimeLabel !== null && (
        <div className="muted low" style={{ marginTop: 4 }}>
          book drift · not price
        </div>
      )}
      {/* Marker arrival is bursty (max observed gap 11.9h on ES), so an empty list is the
          normal quiet state. Keep the block and say so; dropping it made a quiet card
          read as a structurally different card (T17). */}
      <div style={{ marginTop: 10 }}>
        {markers.length > 0 ? (
          markers.map((m) => <MarkerRow key={m.id} m={m} decimals={decimals} />)
        ) : (
          <EmptyState title="no stacking or pulling yet" />
        )}
      </div>
      <div style={{ marginTop: 8 }}>
        <Gauge
          label="NEAR-BBO BALANCE"
          value={nearBid ?? 0}
          color="bull"
          valueLabel={nearBid === null ? '—' : `${nearPct100} / ${100 - nearPct100}`}
        />
      </div>
    </ModuleCard>
  );
}
