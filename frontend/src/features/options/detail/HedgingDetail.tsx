/**
 * /options/hedging detail (§5 P8) — ranged hedging SCORE history (the only historical
 * options surface; the GEX ladder is LIVE-only, §4.9). RangePicker maxDays 365 (hedging
 * retention). LIVE is a prompt — the composite score history is inherently a ranged
 * view (P5/P7 detail precedent). RANGE = a score sparkline + a TS/SCORE/DIR/REGIME table
 * over the `hedging` domain. Keyed on the options-analytics `symbol` label SERVER-SIDE
 * (D-H3): the client sends no instrument — `HistoryApi._resolve_key` → `_active_root()`
 * supplies this product process's symbol (history_api.py:773-799); this layer injects
 * nothing.
 *
 * The `hedging` wire cursor is `timestamp` — passed explicitly so RANGE paging advances.
 */

import { useMemo, useState } from 'react';
import { Link, Navigate, useParams } from 'react-router';
import { Badge } from '../../../components/Badge';
import { DataTable, type DataTableColumn } from '../../../components/DataTable';
import { EmptyState } from '../../../components/EmptyState';
import { RangePicker, type TimeContext } from '../../../components/RangePicker';
import { Sparkline } from '../../../components/micro/Sparkline';
import { finiteNumber, str } from '../../../lib/guard';
import { fmtSigned, fmtTs } from '../../../products/format';
import { isRoutableProduct, type ProductId } from '../../../products/registry';
import { useRangeHistory } from '../../flow/useRangeHistory';
import '../options.css';

const COLUMNS: readonly DataTableColumn[] = [
  { key: 'ts', label: 'TS', align: 'left' },
  { key: 'score', label: 'SCORE' },
  { key: 'dir', label: 'DIR' },
  { key: 'regime', label: 'REGIME' },
];

function HedgingRange({ range }: { range: ReturnType<typeof useRangeHistory> }) {
  const scores = useMemo(() => {
    const out: number[] = [];
    for (const r of range.rows) {
      const s = finiteNumber(r.score);
      if (s !== null) out.push(s);
    }
    return out;
  }, [range.rows]);

  if (range.status === 'error') {
    return <EmptyState title="range query failed" description="the server dropped or rejected the request — retry the range" />;
  }
  if (range.rows.length === 0) {
    return <EmptyState title="no hedging history in range" description="no persisted composite scores in the selected window" />;
  }

  const tableRows = range.rows.map((r) => ({
    ts: fmtTs(finiteNumber(r.timestamp)),
    score: fmtSigned(finiteNumber(r.score), 2),
    dir: str(r.direction) ?? '—',
    regime: str(r.regime) ?? '—',
  }));

  return (
    <>
      <div className="mod">
        <header>
          <span className="t">SCORE HISTORY · RANGE</span>
          {range.truncated && (
            <Badge variant="neut" className="warn">
              TRUNCATED TO 5 PAGES
            </Badge>
          )}
        </header>
        <div className="body">
          <Sparkline data={scores} height={140} color="auto" />
        </div>
      </div>
      <div className="mod">
        <header>
          <span className="t">COMPOSITE ROWS</span>
        </header>
        <div className="body">
          <DataTable columns={COLUMNS} rows={tableRows} />
        </div>
      </div>
    </>
  );
}

function HedgingDetailInner({ product }: { product: ProductId }) {
  const [ctx, setCtx] = useState<TimeContext>({ mode: 'LIVE' });
  // `hedging` wire cursor = `timestamp` (default, but passed explicitly per the
  // per-domain-cursor discipline — never assume).
  const range = useRangeHistory(product, 'hedging', ctx, undefined, 'timestamp');

  return (
    <section className="page">
      <div className="dash">
        <div className="strip">
          <span className="title">OPTIONS · HEDGING</span>
          <Link className="chip" to={`/${product}/options`}>
            ← OPTIONS
          </Link>
          <span style={{ flex: 1 }} />
          <RangePicker value={ctx} onChange={setCtx} maxDays={365} />
        </div>
        <div className="op-detail-body">
          {ctx.mode === 'LIVE' ? (
            <EmptyState
              title="select a range"
              description="the composite hedging score history is computed over a ranged window"
            />
          ) : (
            <HedgingRange range={range} />
          )}
        </div>
      </div>
    </section>
  );
}

export function HedgingDetail() {
  const { product } = useParams();
  if (!isRoutableProduct(product)) return <Navigate to="/gc/chart" replace />;
  return <HedgingDetailInner key={product} product={product} />;
}
