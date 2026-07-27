/**
 * SessionRangesTable — the 4 HELLO sessions of a trading day with client-computed
 * HIGH/LOW/RANGE/DELTA from the 1-min buffer. STATUS = LIVE (accent dot) / CLOSED /
 * UPCOMING (muted). DELTA is the session's signed VOLUME delta (buy − sell), the
 * sense "delta" carries everywhere else in the app — not a price change.
 *
 * This is a plain table, NOT a ModuleCard: the operator's 2026-07-24 spec moves it
 * into the lower region of the Volume Profile card, and cards do not nest. It has no
 * collapse toggle and no detail route of its own — it collapses with its host.
 *
 * `fallbackDate` is set only when the rows are NOT the current trading day (nothing
 * has traded today). It is rendered beside the heading rather than as a card badge,
 * so a weekend reader is still never left to assume the ranges are today's.
 */

import type { ReactNode } from 'react';
import { DataTable, type DataTableColumn } from '../../../components/DataTable';
import { fmtDeltaCompact, fmtPrice } from '../../../products/format';
import type { SessionRangeRow, SessionStatus } from '../sessionRanges';

const COLUMNS: readonly DataTableColumn[] = [
  { key: 'session', label: 'SESSION', align: 'left' },
  { key: 'high', label: 'HIGH' },
  { key: 'low', label: 'LOW' },
  { key: 'range', label: 'RANGE' },
  { key: 'delta', label: 'DELTA' },
  { key: 'status', label: 'STATUS', align: 'left' },
];

/** Signed volume delta, coloured like every other delta surface (`DeltaTable.tsx:24`). */
function deltaCell(delta: number | null): ReactNode {
  if (delta === null) return <span className="low">—</span>;
  return <span className={delta > 0 ? 'up' : delta < 0 ? 'dn' : ''}>{fmtDeltaCompact(delta)}</span>;
}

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

export function SessionRangesTable({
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
    // RANGE is a SPAN, not a price, and it sat in a row of price-formatted columns
    // reading as one (operator: "range in points"). The unit is stated on the value.
    range: s.range === null ? '—' : `${s.range.toFixed(decimals)} pts`,
    delta: deltaCell(s.delta),
    status: statusCell(s.status),
  }));

  return (
    <div className="ss-block">
      <div className="vp-asof">
        SESSION RANGES
        {fallbackDate !== null && <span className="ss-asof num"> · {fallbackDate}</span>}
      </div>
      {sessions.length === 0 ? (
        <div className="ss-wait low">waiting for session data</div>
      ) : (
        <DataTable columns={COLUMNS} rows={rows} rowKey={(r) => String(r.session)} />
      )}
    </div>
  );
}
