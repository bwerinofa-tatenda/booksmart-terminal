/**
 * CobModule (#m-cob, span 7) — "ORDER BOOK · COB". Header badge = "{state} {conf}".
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

function headerBadge(regime: CobRegime | null): string {
  if (!regime || regime.state === null) return '—';
  if (regime.confidence === null) return regime.state;
  return `${regime.state} ${regime.confidence.toFixed(2)}`;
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
  const bidPct100 = bidPct === null ? 0 : Math.round(bidPct * 100);
  const nearPct100 = nearBid === null ? 0 : Math.round(nearBid * 100);

  return (
    <ModuleCard
      title="ORDER BOOK · COB"
      moduleId="cob"
      span={15}
      badge={<Badge variant="neut">{headerBadge(cob?.regime ?? null)}</Badge>}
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
