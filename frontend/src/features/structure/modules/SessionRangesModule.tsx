/**
 * SessionRangesModule (#m-ranges, span 5) — the 4 HELLO sessions of a trading day
 * with client-computed HIGH/LOW/RANGE from the 1-min buffer. STATUS = LIVE (accent
 * dot) / CLOSED / UPCOMING (muted). NO detail route.
 *
 * `fallbackDate` is set only when the rows are NOT the current trading day (nothing
 * has traded today) — the header then names the trade date they ARE, so a weekend
 * reader is never left to assume the ranges are today's.
 */

import type { ReactNode } from 'react';
import { Badge } from '../../../components/Badge';
import { DataTable, type DataTableColumn } from '../../../components/DataTable';
import { EmptyState } from '../../../components/EmptyState';
import { ModuleCard } from '../../../components/ModuleCard';
import { fmtPrice } from '../../../products/format';
import type { SessionRangeRow, SessionStatus } from '../sessionRanges';

const COLUMNS: readonly DataTableColumn[] = [
  { key: 'session', label: 'SESSION', align: 'left' },
  { key: 'high', label: 'HIGH' },
  { key: 'low', label: 'LOW' },
  { key: 'range', label: 'RANGE' },
  { key: 'status', label: 'STATUS', align: 'left' },
];

function statusCell(status: SessionStatus): ReactNode {
  if (status === 'LIVE') {
    return (
      <span className="ss-live">
        <span className="ss-dot" />
        LIVE
      </span>
    );
  }
  if (status === 'UPCOMING') return <span className="ss-upcoming">UPCOMING</span>;
  return <span className="low">CLOSED</span>;
}

export function SessionRangesModule({
  sessions,
  fallbackDate,
  decimals,
}: {
  sessions: readonly SessionRangeRow[];
  fallbackDate: string | null;
  decimals: number;
}) {
  const rows = sessions.map((s) => ({
    session: s.name,
    high: fmtPrice(s.high, decimals),
    low: fmtPrice(s.low, decimals),
    range: s.range === null ? '—' : s.range.toFixed(decimals),
    status: statusCell(s.status),
  }));

  return (
    <ModuleCard
      title="SESSION RANGES"
      moduleId="ranges"
      span={5}
      badge={fallbackDate === null ? undefined : <Badge variant="neut" className="muted num">{fallbackDate}</Badge>}
    >
      {sessions.length === 0 ? (
        <EmptyState title="waiting for session data" description="sessions populate once HELLO arrives" />
      ) : (
        <DataTable columns={COLUMNS} rows={rows} rowKey={(r) => String(r.session)} />
      )}
    </ModuleCard>
  );
}
