/**
 * Cumulative-delta 7-TF table (§5 P5) — shared by DeltaModule (dashboard) and the
 * /flow/delta LIVE view. Columns TF/Δ/RATE·M/RET PTS/FILL/AXIS R (mockup thead).
 * Fixed 7 rows 5m…8h; a null `returns_points`/absent row renders `·`/`—`, NEVER a
 * coerced 0. Δ = fmtDelta FULL (signed, thousands-sep); RATE/M = signed int.
 */

import type { ReactNode } from 'react';
import { DataTable, type DataTableColumn } from '../../components/DataTable';
import { fmtDeltaFull, fmtSigned } from '../../products/format';
import { DELTA_TIMEFRAME_KEYS, type DeltaTimeframes } from '../../types/events';
import { axisRLong, axisRVerdict } from './axisR';

const COLUMNS: readonly DataTableColumn[] = [
  { key: 'tf', label: 'TF' },
  { key: 'delta', label: 'Δ' },
  { key: 'rate', label: 'RATE/M' },
  { key: 'ret', label: 'RET PTS' },
  { key: 'fill', label: 'FILL' },
  { key: 'axis', label: 'AXIS R' },
];

function signClass(v: number): string {
  return v > 0 ? 'up' : v < 0 ? 'dn' : '';
}

export function DeltaTable({ delta }: { delta: DeltaTimeframes | null }) {
  const rows: Record<string, ReactNode>[] = DELTA_TIMEFRAME_KEYS.map((tf) => {
    const row = delta?.[tf];
    if (!row) {
      return { tf, delta: '—', rate: '—', ret: <span className="low">·</span>, fill: '—', axis: '—' };
    }
    const rp = row.returns_points;
    const verdict = axisRLong(axisRVerdict(tf, row));
    return {
      tf,
      delta: <span className={signClass(row.delta)}>{fmtDeltaFull(row.delta)}</span>,
      rate: fmtDeltaFull(row.delta_rate),
      ret:
        rp === null ? (
          <span className="low">·</span>
        ) : (
          <span className={signClass(rp)}>{fmtSigned(rp, 1)}</span>
        ),
      fill: `${Math.round(row.window_fill_pct * 100)}%`,
      axis: <span className={verdict.cls}>{verdict.text}</span>,
    };
  });

  return <DataTable columns={COLUMNS} rows={rows} rowKey={(r) => String(r.tf)} />;
}
