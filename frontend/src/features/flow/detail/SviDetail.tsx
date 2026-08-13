/**
 * /flow/svi detail (§5 P5) — LIVE / RANGE split.
 *  - LIVE  = the SVI body (gauges + kv + BUCKET VOL) with the regime badge.
 *  - RANGE = ranged `svi` metrics (pressure line + table) + `svi_alerts` transitions.
 * RangePicker maxDays 30 (svi retention).
 */

import { useState, type ReactNode } from 'react';
import { Link, Navigate, useParams } from 'react-router';
import { Badge } from '../../../components/Badge';
import { DataTable, type DataTableColumn } from '../../../components/DataTable';
import { EmptyState } from '../../../components/EmptyState';
import { RangePicker, type TimeContext } from '../../../components/RangePicker';
import { Sparkline } from '../../../components/micro/Sparkline';
import { fmtSigned, fmtTs } from '../../../products/format';
import { isRoutableProduct, type ProductId } from '../../../products/registry';
import { finiteNumber, str } from '../../../lib/guard';
import { SviBadge, SviBody } from '../SviBody';
import { useFlowLive } from '../useFlowLive';
import { useRangeHistory } from '../useRangeHistory';
import '../flow.css';

const SVI_COLS: readonly DataTableColumn[] = [
  { key: 'ts', label: 'TS' },
  { key: 'ps', label: 'P·FAST' },
  { key: 'pl', label: 'P·SLOW' },
  { key: 'ema', label: 'EMA' },
  { key: 'regime', label: 'REGIME', align: 'left' },
  { key: 'run', label: 'RUN' },
  { key: 'flip', label: 'FLIP' },
];

const ALERT_COLS: readonly DataTableColumn[] = [
  { key: 'ts', label: 'TS' },
  { key: 'transition', label: 'TRANSITION', align: 'left' },
  { key: 'ps', label: 'P·FAST' },
];

function signClass(v: number | null): string {
  return v == null ? '' : v > 0 ? 'up' : v < 0 ? 'dn' : '';
}

function fmt2(v: number | null): string {
  return v == null ? '—' : v.toFixed(2);
}

function SviRange({
  sviRange,
  alertRange,
}: {
  sviRange: ReturnType<typeof useRangeHistory>;
  alertRange: ReturnType<typeof useRangeHistory>;
}) {
  const pressure = sviRange.rows.map((r) => finiteNumber(r.signed_pressure_short) ?? 0);
  const truncated = sviRange.truncated || alertRange.truncated;

  const sviRows: Record<string, ReactNode>[] = sviRange.rows.map((r) => {
    const ps = finiteNumber(r.signed_pressure_short);
    return {
      ts: fmtTs(finiteNumber(r.timestamp)),
      ps: <span className={signClass(ps)}>{fmtSigned(ps, 2)}</span>,
      pl: fmtSigned(finiteNumber(r.signed_pressure_long), 2),
      ema: fmtSigned(finiteNumber(r.signed_pressure_ema), 2),
      regime: str(r.flow_regime) ?? '—',
      run: finiteNumber(r.run_length) ?? '—',
      flip: fmt2(finiteNumber(r.sign_flip_rate)),
    };
  });

  const alertRows: Record<string, ReactNode>[] = alertRange.rows.map((r) => ({
    ts: fmtTs(finiteNumber(r.timestamp)),
    transition: `${str(r.previous_regime) ?? '—'} → ${str(r.flow_regime) ?? '—'}`,
    ps: fmtSigned(finiteNumber(r.signed_pressure_short), 2),
  }));

  return (
    <>
      {truncated && (
        <div className="detail-controls">
          <Badge variant="neut" className="warn">
            TRUNCATED TO 5 PAGES
          </Badge>
        </div>
      )}
      <div className="mod">
        <header>
          <span className="t">SIGNED PRESSURE · FAST (range)</span>
        </header>
        <div className="body">
          <Sparkline data={pressure} height={120} color="auto" />
        </div>
      </div>
      <div className="mod">
        <header>
          <span className="t">SVI METRICS · RANGE</span>
        </header>
        <div className="body">
          {sviRange.status === 'error' ? (
            <EmptyState title="range query failed" description="the server dropped or rejected the request — retry the range" />
          ) : sviRows.length === 0 ? (
            <EmptyState title="no rows in range" />
          ) : (
            <DataTable columns={SVI_COLS} rows={sviRows} />
          )}
        </div>
      </div>
      <div className="mod">
        <header>
          <span className="t">SVI ALERTS · RANGE</span>
        </header>
        <div className="body">
          {alertRange.status === 'error' ? (
            <EmptyState title="range query failed" description="the server dropped or rejected the request — retry the range" />
          ) : alertRows.length === 0 ? (
            <EmptyState title="no alerts in range" />
          ) : (
            <DataTable columns={ALERT_COLS} rows={alertRows} />
          )}
        </div>
      </div>
    </>
  );
}

function SviDetailInner({ product }: { product: ProductId }) {
  const [ctx, setCtx] = useState<TimeContext>({ mode: 'LIVE' });
  const live = useFlowLive(product, ctx.mode === 'LIVE');
  const sviRange = useRangeHistory(product, 'svi', ctx);
  const alertRange = useRangeHistory(product, 'svi_alerts', ctx);

  return (
    <section className="page">
      <div className="dash">
        <div className="strip">
          <span className="title">FLOW · SVI</span>
          <Link className="chip" to={`/${product}/flow`}>
            ← FLOW
          </Link>
          <span style={{ flex: 1 }} />
          <RangePicker value={ctx} onChange={setCtx} maxDays={30} />
        </div>
        <div className="detail-body">
          {ctx.mode === 'LIVE' ? (
            <div className="mod">
              <header>
                <span className="t">SVI · FLOW REGIME · LIVE</span>
                <SviBadge regime={live.svi?.regime ?? null} />
              </header>
              <div className="body">
                <SviBody svi={live.svi} />
              </div>
            </div>
          ) : (
            <SviRange sviRange={sviRange} alertRange={alertRange} />
          )}
        </div>
      </div>
    </section>
  );
}

export function SviDetail() {
  const { product } = useParams();
  if (!isRoutableProduct(product)) return <Navigate to="/gc/chart" replace />;
  return <SviDetailInner key={product} product={product} />;
}
