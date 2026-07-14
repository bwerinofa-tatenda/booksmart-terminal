/**
 * SessionRangesModule (#m-ranges, span 5) — the 4 HELLO sessions of the current
 * trading day with client-computed HIGH/LOW/RANGE from the live 1-min buffer.
 * STATUS = LIVE (accent dot) / CLOSED / UPCOMING (muted). Live-only, no history, NO
 * detail route.
 */

import type { ReactNode } from 'react';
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
  decimals,
}: {
  sessions: readonly SessionRangeRow[];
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
    <ModuleCard title="SESSION RANGES" moduleId="ranges" span={5}>
      {sessions.length === 0 ? (
        <EmptyState title="waiting for session data" description="sessions populate once HELLO arrives" />
      ) : (
        <DataTable columns={COLUMNS} rows={rows} rowKey={(r) => String(r.session)} />
      )}
    </ModuleCard>
  );
}
