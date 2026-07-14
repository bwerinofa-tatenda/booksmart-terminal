/**
 * /structure/reactions detail (§5 P7) — the S1–S6 × tier A/B/C outcome-count matrix
 * over the range (`level_reactions` domain, maxDays 730). Counts by the persisted
 * `outcome` field (the terminal scenario, S1..S6; null on non-terminal). LIVE mode is
 * a prompt — the matrix is inherently a ranged analysis (P5/P6 LIVE/RANGE precedent).
 */

import { useMemo, useState } from 'react';
import { Link, Navigate, useParams } from 'react-router';
import { Badge } from '../../../components/Badge';
import { DataTable, type DataTableColumn } from '../../../components/DataTable';
import { EmptyState } from '../../../components/EmptyState';
import { RangePicker, type TimeContext } from '../../../components/RangePicker';
import { isRoutableProduct, type ProductId } from '../../../products/registry';
import { TERMINAL_STATES, terminalLabel, type TerminalState } from '../levelReactions';
import { buildMatrix } from '../reactionsMatrix';
import { useRangeHistory } from '../../flow/useRangeHistory';
import '../structure.css';

const COLUMNS: readonly DataTableColumn[] = [
  { key: 'outcome', label: 'OUTCOME', align: 'left' },
  { key: 'A', label: 'A' },
  { key: 'B', label: 'B' },
  { key: 'C', label: 'C' },
  { key: 'total', label: 'TOTAL' },
];

function ReactionsRange({ range }: { range: ReturnType<typeof useRangeHistory> }) {
  const matrix = useMemo(() => buildMatrix(range.rows), [range.rows]);
  const total = TERMINAL_STATES.reduce((sum, s) => sum + matrix[s].A + matrix[s].B + matrix[s].C, 0);

  if (range.status === 'error') {
    return <EmptyState title="range query failed" description="the server dropped or rejected the request — retry the range" />;
  }
  if (total === 0) {
    return <EmptyState title="no reactions in range" description="no terminal S1–S6 outcomes in the selected window" />;
  }

  const tableRows = TERMINAL_STATES.map((s: TerminalState) => {
    const row = matrix[s];
    return {
      outcome: `${s.replace('_', ' · ')} · ${terminalLabel(s)}`,
      A: row.A,
      B: row.B,
      C: row.C,
      total: row.A + row.B + row.C,
    };
  });

  return (
    <div className="mod">
      <header>
        <span className="t">OUTCOME × TIER · RANGE</span>
        {range.truncated && (
          <Badge variant="neut" className="warn">
            TRUNCATED TO 5 PAGES
          </Badge>
        )}
      </header>
      <div className="body">
        <DataTable columns={COLUMNS} rows={tableRows} rowKey={(r) => String(r.outcome)} />
      </div>
    </div>
  );
}

function ReactionsDetailInner({ product }: { product: ProductId }) {
  const [ctx, setCtx] = useState<TimeContext>({ mode: 'LIVE' });
  // `level_reactions` history serializes its cursor as `ts` (backend
  // `normalize_level_reaction_history`), NOT `timestamp` — pass it so RANGE
  // paging advances past page 1 (else the S1–S6×tier matrix under-counts).
  const range = useRangeHistory(product, 'level_reactions', ctx, undefined, 'ts');

  return (
    <section className="page">
      <div className="dash">
        <div className="strip">
          <span className="title">STRUCTURE · REACTIONS</span>
          <Link className="chip" to={`/${product}/structure`}>
            ← STRUCTURE
          </Link>
          <span style={{ flex: 1 }} />
          <RangePicker value={ctx} onChange={setCtx} maxDays={730} />
        </div>
        <div className="st-detail-body">
          {ctx.mode === 'LIVE' ? (
            <EmptyState
              title="select a range"
              description="S1–S6 outcome stats by tier are computed over a ranged window"
            />
          ) : (
            <ReactionsRange range={range} />
          )}
        </div>
      </div>
    </section>
  );
}

export function ReactionsDetail() {
  const { product } = useParams();
  if (!isRoutableProduct(product)) return <Navigate to="/gc/chart" replace />;
  return <ReactionsDetailInner key={product} product={product} />;
}
