/**
 * /flow/delta detail (§5 P5) — LIVE / RANGE split.
 *  - LIVE  = the 7-TF delta table + a large live session-CVD ring.
 *  - RANGE = a TF Seg over the persisted subset; columns TS/Δ/RATE·M/IMB/TRADES
 *    (never returns/fill/axis-R — those fields are not persisted); above it a
 *    client cumsum line "CUMULATIVE Δ (range)" — explicitly NOT session CVD.
 * RangePicker maxDays 30 (delta retention). CVD history is excluded (§4.9).
 */

import { useState, type ReactNode } from 'react';
import { Link, Navigate, useParams } from 'react-router';
import { Badge } from '../../../components/Badge';
import { DataTable, type DataTableColumn } from '../../../components/DataTable';
import { EmptyState } from '../../../components/EmptyState';
import { RangePicker, type TimeContext } from '../../../components/RangePicker';
import { Seg, type SegOption } from '../../../components/Seg';
import { Sparkline } from '../../../components/micro/Sparkline';
import { fmtDeltaFull, fmtSigned, fmtTs } from '../../../products/format';
import { isRoutableProduct, type ProductId } from '../../../products/registry';
import { DELTA_TIMEFRAME_KEYS, type DeltaTimeframeKey } from '../../../types/events';
import { finiteNumber, str } from '../../../lib/guard';
import { DeltaTable } from '../DeltaTable';
import { useFlowLive } from '../useFlowLive';
import { useRangeHistory } from '../useRangeHistory';
import '../flow.css';

const TF_OPTIONS: readonly SegOption<DeltaTimeframeKey>[] = DELTA_TIMEFRAME_KEYS.map((tf) => ({
  value: tf,
  label: tf,
}));

const RANGE_COLS: readonly DataTableColumn[] = [
  { key: 'ts', label: 'TS' },
  { key: 'delta', label: 'Δ' },
  { key: 'rate', label: 'RATE/M' },
  { key: 'imb', label: 'IMB' },
  { key: 'trades', label: 'TRADES' },
];

function signClass(v: number | null): string {
  return v == null ? '' : v > 0 ? 'up' : v < 0 ? 'dn' : '';
}

function DeltaLive({ live }: { live: ReturnType<typeof useFlowLive> }) {
  return (
    <div className="detail-cols">
      <div className="mod">
        <header>
          <span className="t">CUMULATIVE DELTA · LIVE</span>
        </header>
        <div className="body">
          <DeltaTable delta={live.delta} />
        </div>
      </div>
      <div className="mod">
        <header>
          <span className="t">SESSION CVD · LIVE</span>
        </header>
        <div className="body">
          <Sparkline data={live.cvdSeries} height={180} color="auto" />
        </div>
      </div>
    </div>
  );
}

function DeltaRange({
  tf,
  setTf,
  range,
}: {
  tf: DeltaTimeframeKey;
  setTf: (tf: DeltaTimeframeKey) => void;
  range: ReturnType<typeof useRangeHistory>;
}) {
  const rows = range.rows.filter((r) => str(r.timeframe) === tf);
  // Cumulative Σdelta over the selected TF — client cumsum (NOT session CVD).
  const cum: number[] = [];
  for (const r of rows) {
    const prev = cum.length > 0 ? cum[cum.length - 1] : 0;
    cum.push(prev + (finiteNumber(r.delta) ?? 0));
  }
  const tableRows: Record<string, ReactNode>[] = rows.map((r) => {
    const d = finiteNumber(r.delta);
    return {
      ts: fmtTs(finiteNumber(r.timestamp)),
      delta: <span className={signClass(d)}>{fmtDeltaFull(d)}</span>,
      rate: fmtDeltaFull(finiteNumber(r.delta_rate)),
      imb: fmtSigned(finiteNumber(r.imbalance), 2),
      trades: finiteNumber(r.trade_count) ?? '—',
    };
  });

  return (
    <>
      <div className="detail-controls">
        <Seg ariaLabel="Timeframe" options={TF_OPTIONS} value={tf} onChange={setTf} />
        {range.truncated && (
          <Badge variant="neut" className="warn">
            TRUNCATED TO 5 PAGES
          </Badge>
        )}
      </div>
      <div className="mod">
        <header>
          <span className="t">CUMULATIVE Δ (range)</span>
          <span className="sp" />
          <span className="low">client cumsum · not session CVD</span>
        </header>
        <div className="body">
          <Sparkline data={cum} height={140} color="auto" />
        </div>
      </div>
      <div className="mod">
        <header>
          <span className="t">DELTA · RANGE · {tf}</span>
        </header>
        <div className="body">
          {range.status === 'error' ? (
            <EmptyState title="range query failed" description="the server dropped or rejected the request — retry the range" />
          ) : rows.length === 0 ? (
            <EmptyState title="no rows in range" />
          ) : (
            <DataTable columns={RANGE_COLS} rows={tableRows} />
          )}
        </div>
      </div>
    </>
  );
}

function DeltaDetailInner({ product }: { product: ProductId }) {
  const [ctx, setCtx] = useState<TimeContext>({ mode: 'LIVE' });
  const [tf, setTf] = useState<DeltaTimeframeKey>('5m');
  const live = useFlowLive(product, ctx.mode === 'LIVE');
  // Server-side TF filter (delta history `params.timeframes`) so only the selected
  // TF is paged — deeper depth within the page cap, ~7× less over-fetch. The
  // client-side `timeframe` filter in DeltaRange stays as a defensive no-op (and is
  // the effective filter against the mock, which ignores `params`).
  const range = useRangeHistory(product, 'delta', ctx, { params: { timeframes: [tf] } });

  return (
    <section className="page">
      <div className="dash">
        <div className="strip">
          <span className="title">FLOW · DELTA</span>
          <Link className="chip" to={`/${product}/flow`}>
            ← FLOW
          </Link>
          <span style={{ flex: 1 }} />
          <RangePicker value={ctx} onChange={setCtx} maxDays={30} />
        </div>
        <div className="detail-body">
          {ctx.mode === 'LIVE' ? (
            <DeltaLive live={live} />
          ) : (
            <DeltaRange tf={tf} setTf={setTf} range={range} />
          )}
        </div>
      </div>
    </section>
  );
}

export function DeltaDetail() {
  const { product } = useParams();
  if (!isRoutableProduct(product)) return <Navigate to="/gc/chart" replace />;
  return <DeltaDetailInner key={product} product={product} />;
}
