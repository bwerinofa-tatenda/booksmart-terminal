/**
 * StatTiles (§5 P6) — the three span-4 stat tiles above the tape, computed from
 * `get_history` over the visible range: HELD/BROKEN (S1/S2 terminals, S3–S6
 * excluded), FT FIRE RATE (distinct FT originating id ÷ large-trade count), and
 * EVENTS/SESSION (tape events ÷ HELLO sessions intersecting the range).
 */

import { pct, type OrderflowStats } from './orderflowStats';

const EMDASH = '—';

function heldBrokenText(s: OrderflowStats): string {
  const p = pct(s.held, s.held + s.broken);
  return `${s.held}/${s.broken} · ${p === null ? EMDASH : `${Math.round(p)}%`}`;
}

function ftRateText(s: OrderflowStats): string {
  const p = pct(s.ftDistinct, s.ltCount);
  return p === null ? EMDASH : `${Math.round(p)}%`;
}

function eventsPerSessionText(total: number, sessions: number): string {
  if (sessions <= 0) return EMDASH;
  return (total / sessions).toFixed(1);
}

function Tile({ label, value, loading }: { label: string; value: string; loading: boolean }) {
  return (
    <div className="tp-tile">
      <span className="tp-tile-label low">{label}</span>
      <span className="tp-tile-value num">{loading ? EMDASH : value}</span>
    </div>
  );
}

export interface StatTilesProps {
  stats: OrderflowStats;
  sessions: number;
  loading: boolean;
}

export function StatTiles({ stats, sessions, loading }: StatTilesProps) {
  return (
    <div className="tp-tiles">
      <Tile label="HELD / BROKEN" value={heldBrokenText(stats)} loading={loading} />
      <Tile label="FT FIRE RATE" value={ftRateText(stats)} loading={loading} />
      <Tile label="EVENTS / SESSION" value={eventsPerSessionText(stats.total, sessions)} loading={loading} />
    </div>
  );
}
