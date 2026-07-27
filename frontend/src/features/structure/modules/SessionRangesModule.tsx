/**
 * SessionRangesModule (#m-ranges, span 5) — the 4 HELLO sessions of a trading day with
 * client-computed HIGH/LOW/RANGE/DELTA from the 1-min buffer. STATUS = LIVE (accent
 * dot) / CLOSED / UPCOMING (muted). DELTA is the session's signed VOLUME delta
 * (buy − sell), the sense "delta" carries everywhere else in the app — not a price
 * change. No detail route.
 *
 * This is a ModuleCard again as of 2026-07-27. 9cc2f32 demoted it to a plain table in
 * the Volume Profile card's lower region; the operator has ruled it back to a card of
 * its own. As a card it regains what nesting cost it: its own collapse toggle and
 * persisted collapse key (nested, it could only collapse WITH the profile), its own
 * `#m-ranges` anchor for the strip's RANGE chip, and the fallback date as a header
 * badge instead of text spliced into a heading.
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
    // RANGE is a SPAN, not a price, and it sat in a row of price-formatted columns
    // reading as one (operator: "range in points"). The unit is stated on the value.
    range: s.range === null ? '—' : `${s.range.toFixed(decimals)} pts`,
    delta: deltaCell(s.delta),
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
