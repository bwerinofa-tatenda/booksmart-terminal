/**
 * VolumeProfileModule (#m-profile, span 5) — histogram bins from the PERSISTED
 * snapshot (`get_history volume_profile` `price_buckets`; the LIVE 30s VOLUME_PROFILE
 * event has NO bins), POC/VAH/VAL markers + session hi/lo + `value_area_pct` +
 * `prior_day` + `hvns` kv from the LIVE event. Header badge "VA {pct}%". No snapshot →
 * EmptyState in the histogram area while the live kv still renders. Detail = day browser.
 *
 * SESSION RANGES sits in this card's lower region (operator spec 2026-07-24) rather
 * than holding a STRUCT grid slot of its own — the two describe the same day's tape,
 * and this card had the dead space.
 */

import { Badge } from '../../../components/Badge';
import { EmptyState } from '../../../components/EmptyState';
import { ModuleCard } from '../../../components/ModuleCard';
import { Histogram } from '../../../components/micro/Histogram';
import { fmtCompact, fmtDeltaFull, fmtPrice } from '../../../products/format';
import type { ProductId } from '../../../products/registry';
import type { SessionRangeRow } from '../sessionRanges';
import type { VpView } from '../useStructureLive';
import type { VolumeProfileSnapshot } from '../useStructureHistory';
import { SessionRangesTable } from './SessionRangesTable';

/** A profile with fewer than this many positive-volume bins is not a meaningful
 *  distribution — it renders as a couple of stray blocks (the "buggy VP" the
 *  operator saw when the GC writer emitted a degenerate snapshot). Show an honest
 *  empty state instead (operator 2026-07-21). */
const MIN_PROFILE_BINS = 5;

/** value_area_pct is a 0–1 fraction on the wire (mock 0.7 → "70%"); FLAGGED. */
function vaBadge(pct: number | null): string {
  return pct === null ? 'VA —' : `VA ${Math.round(pct * 100)}%`;
}

function snapshotDate(date: number | null): string | null {
  if (date === null) return null;
  return new Date(date * 1000).toISOString().slice(0, 10);
}

export function VolumeProfileModule({
  product,
  vp,
  snapshot,
  decimals,
  sessions,
  sessionsFallbackDate,
}: {
  product: ProductId;
  vp: VpView | null;
  snapshot: VolumeProfileSnapshot;
  decimals: number;
  sessions: readonly SessionRangeRow[];
  sessionsFallbackDate: string | null;
}) {
  const dateLabel = snapshotDate(snapshot.date);
  const usableBins = snapshot.bins.filter((b) => Number.isFinite(b.volume) && b.volume > 0);
  const hasProfile = usableBins.length >= MIN_PROFILE_BINS;
  return (
    <ModuleCard
      title="VOLUME PROFILE"
      moduleId="profile"
      span={5}
      detailTo={`/${product}/structure/profile`}
      badge={<Badge variant="neut" className="num">{vaBadge(vp?.valueAreaPct ?? null)}</Badge>}
    >
      {hasProfile ? (
        <>
          {/* only the positive-volume bins — zero/degenerate buckets would crush the
              real bars into slivers among ghost rows (the "buggy VP" render). */}
          <Histogram
            bins={usableBins}
            poc={vp?.poc ?? snapshot.poc ?? undefined}
            vah={vp?.vah ?? snapshot.vah ?? undefined}
            val={vp?.val ?? snapshot.val ?? undefined}
            height={180}
            decimals={decimals}
          />
          {/* the snapshot is an END-OF-SESSION artifact by design (the writer persists
              at session close), so a prior-day date is NORMAL during live hours — the
              date is shown as-is, no "stale" flag (writer-down is a backend health signal). */}
          {dateLabel && <div className="vp-asof">SNAPSHOT · {dateLabel}</div>}
        </>
      ) : snapshot.bins.length > 0 ? (
        // bins arrived but degenerate (too few usable buckets — a broken/degenerate
        // writer snapshot) — do NOT draw a misleading 2-bar histogram; say so honestly
        // (the live kv still renders below).
        <EmptyState
          title="profile unavailable"
          description={`snapshot malformed${dateLabel ? ` · ${dateLabel}` : ''} — live value area still renders below`}
        />
      ) : (
        <EmptyState
          title="no persisted profile yet"
          description={snapshot.status === 'loading' ? 'loading snapshot…' : 'live value area still renders below'}
        />
      )}

      <div className="st-kv" style={{ marginTop: 8 }}>
        <div><span>POC</span><b className="num">{fmtPrice(vp?.poc ?? snapshot.poc, decimals)}</b></div>
        <div><span>SESSION HI</span><b className="num">{fmtPrice(vp?.sessionHigh ?? snapshot.sessionHigh, decimals)}</b></div>
        <div><span>VAH</span><b className="num">{fmtPrice(vp?.vah ?? snapshot.vah, decimals)}</b></div>
        <div><span>SESSION LO</span><b className="num">{fmtPrice(vp?.sessionLow ?? snapshot.sessionLow, decimals)}</b></div>
        <div><span>VAL</span><b className="num">{fmtPrice(vp?.val ?? snapshot.val, decimals)}</b></div>
        <div><span>PD POC</span><b className="num">{fmtPrice(vp?.priorDay?.poc ?? null, decimals)}</b></div>
        <div><span>PD VAH</span><b className="num">{fmtPrice(vp?.priorDay?.vah ?? null, decimals)}</b></div>
        <div><span>PD VAL</span><b className="num">{fmtPrice(vp?.priorDay?.val ?? null, decimals)}</b></div>
      </div>

      {vp && vp.hvns.length > 0 && (
        <div className="vp-hvns">
          <div className="vp-asof">HVNs</div>
          {vp.hvns.map((h, i) => (
            <div className="hvn num" key={`${h.price}-${i}`}>
              <span>{fmtPrice(h.price, decimals)}</span>
              <span>{fmtCompact(h.volume)}</span>
              <span>{fmtDeltaFull(h.delta)}</span>
            </div>
          ))}
        </div>
      )}

      <SessionRangesTable sessions={sessions} fallbackDate={sessionsFallbackDate} decimals={decimals} />
    </ModuleCard>
  );
}
