/**
 * /structure/profile detail (§5 P7) — the volume-profile DAY BROWSER. Date-keyed
 * paging, limit 1 per step: the newest persisted snapshot loads first; ← OLDER pages
 * one day back (`before` = the shown day's coerced epoch, strict-before → the previous
 * day), NEWER → walks forward through the loaded days. An empty older page = start of
 * history. Bins from `price_buckets` (the persisted snapshot's only bin source, A4).
 */

import { useCallback, useEffect, useState } from 'react';
import { Link, Navigate, useParams } from 'react-router';
import { Chip } from '../../../components/Chip';
import { EmptyState } from '../../../components/EmptyState';
import { Histogram } from '../../../components/micro/Histogram';
import { finiteNumber, isArray, isObject } from '../../../lib/guard';
import { normalizeHistoryRows } from '../../../lib/historyRow';
import { fmtCompact, fmtPrice } from '../../../products/format';
import { useDataSource } from '../../../app/dataSourceContext';
import { useProductFacts } from '../../../products/productContext';
import { isRoutableProduct, type ProductId } from '../../../products/registry';
import type { DataSource } from '../../../services/datasource/DataSource';
import type { HistogramBin } from '../../../components/micro/Histogram';
import { parseBuckets } from '../useStructureHistory';
import '../structure.css';

interface DayView {
  ts: number | null;
  date: string;
  bins: HistogramBin[];
  poc: number | null;
  vah: number | null;
  val: number | null;
  sessionHigh: number | null;
  sessionLow: number | null;
  total: number | null;
}

function toDay(row: Record<string, unknown>): DayView {
  const ts = finiteNumber(row.ts);
  return {
    ts,
    date: ts === null ? '—' : new Date(ts * 1000).toISOString().slice(0, 10),
    bins: parseBuckets(row.price_buckets),
    poc: finiteNumber(row.poc),
    vah: finiteNumber(row.vah),
    val: finiteNumber(row.val),
    sessionHigh: finiteNumber(row.session_high),
    sessionLow: finiteNumber(row.session_low),
    total: finiteNumber(row.total_volume),
  };
}

/** Fetch the single newest volume-profile snapshot strictly before `before` (or now). */
async function fetchDay(ds: DataSource, product: ProductId, before?: number): Promise<DayView | null> {
  const params: Record<string, unknown> = { domain: 'volume_profile', limit: 1 };
  if (before !== undefined) params.before = before;
  const reply = await ds.request(product, 'get_history', params);
  const raw = isObject(reply) && isArray(reply.rows) ? (reply.rows as Record<string, unknown>[]) : [];
  const rows = normalizeHistoryRows(raw, 'ts');
  return rows.length > 0 ? toDay(rows[rows.length - 1]) : null;
}

function ProfileDetailInner({ product }: { product: ProductId }) {
  const ds = useDataSource();
  const facts = useProductFacts(product);
  const decimals = facts?.price_decimals ?? 2;

  const [days, setDays] = useState<DayView[]>([]);
  const [pos, setPos] = useState(0);
  const [atStart, setAtStart] = useState(false);
  const [status, setStatus] = useState<'loading' | 'done' | 'error'>('loading');
  const [busy, setBusy] = useState(false);

  // Keyed per product (remount), so the initial state already equals the reset — the
  // effect only fires the async fetch (setState inside the async runner, never
  // synchronously in the effect body).
  useEffect(() => {
    let aborted = false;
    (async () => {
      try {
        const day = await fetchDay(ds, product);
        if (aborted) return;
        if (day) setDays([day]);
        else setAtStart(true);
        setStatus('done');
      } catch {
        if (!aborted) setStatus('error');
      }
    })();
    return () => {
      aborted = true;
    };
  }, [ds, product]);

  const older = useCallback(async () => {
    if (busy) return;
    if (pos > 0) {
      setPos(pos - 1);
      return;
    }
    if (atStart || days.length === 0 || days[0].ts === null) return;
    setBusy(true);
    try {
      const day = await fetchDay(ds, product, days[0].ts);
      if (day) {
        setDays((prev) => [day, ...prev]);
        setPos(0);
      } else {
        setAtStart(true);
      }
    } catch {
      /* keep current day on a failed older-page */
    } finally {
      setBusy(false);
    }
  }, [busy, pos, atStart, days, ds, product]);

  const newer = useCallback(() => {
    setPos((p) => Math.min(p + 1, days.length - 1));
  }, [days.length]);

  const day = days[pos] ?? null;

  return (
    <section className="page">
      <div className="dash">
        <div className="strip">
          <span className="title">STRUCTURE · PROFILE</span>
          <Link className="chip" to={`/${product}/structure`}>
            ← STRUCTURE
          </Link>
          <span style={{ flex: 1 }} />
        </div>
        <div className="st-detail-body">
          <div className="st-daybrowse">
            <Chip onClick={() => void older()} title="Older day">
              ← OLDER
            </Chip>
            <span className="num">{day?.date ?? '—'}</span>
            <Chip onClick={newer} title="Newer day">
              NEWER →
            </Chip>
            <span className="sp" />
            {atStart && pos === 0 && <span className="low">start of history</span>}
          </div>

          {status === 'error' ? (
            <EmptyState title="profile history unavailable" description="the server dropped or rejected the request" />
          ) : day === null ? (
            <EmptyState
              title="no persisted profile"
              description={status === 'loading' ? 'loading…' : 'no volume-profile snapshots stored yet'}
            />
          ) : (
            <div className="mod">
              <header>
                <span className="t">VOLUME PROFILE · {day.date}</span>
              </header>
              <div className="body">
                {day.bins.length > 0 ? (
                  <Histogram bins={day.bins} poc={day.poc ?? undefined} vah={day.vah ?? undefined} val={day.val ?? undefined} height={240} decimals={decimals} />
                ) : (
                  <EmptyState title="no bins for this day" />
                )}
                <div className="st-kv" style={{ marginTop: 8 }}>
                  <div><span>POC</span><b className="num">{fmtPrice(day.poc, decimals)}</b></div>
                  <div><span>TOTAL VOL</span><b className="num">{fmtCompact(day.total)}</b></div>
                  <div><span>VAH</span><b className="num">{fmtPrice(day.vah, decimals)}</b></div>
                  <div><span>SESSION HI</span><b className="num">{fmtPrice(day.sessionHigh, decimals)}</b></div>
                  <div><span>VAL</span><b className="num">{fmtPrice(day.val, decimals)}</b></div>
                  <div><span>SESSION LO</span><b className="num">{fmtPrice(day.sessionLow, decimals)}</b></div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </section>
  );
}

export function ProfileDetail() {
  const { product } = useParams();
  if (!isRoutableProduct(product)) return <Navigate to="/gc/chart" replace />;
  return <ProfileDetailInner key={product} product={product} />;
}
