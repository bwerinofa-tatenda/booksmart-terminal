/**
 * SVI · FLOW REGIME body (§5 P5) — shared by SviModule (dashboard) and /flow/svi
 * LIVE. Three pressure gauges (unipolar Gauge fed the pinned `(1+p)/2` adapter,
 * color by sign, valueLabel signed 2dp), a kv block, and a BUCKET VOL gauge whose
 * valueLabel is `{bucket_volume} · {fill}%` — there is NO 500-target on the wire.
 */

import { Badge } from '../../components/Badge';
import { Gauge } from '../../components/micro/Gauge';
import { fmtSigned } from '../../products/format';
import { sviRegimeRender } from './sviRegime';
import type { SviView } from './useFlowLive';

/** SVI regime badge (LOCKED render map): word+arrow, bull/bear or warn/muted phase
 *  class on a neut Badge. Shared by the module header + the /flow/svi detail. */
export function SviBadge({ regime }: { regime: string | null }) {
  const r = sviRegimeRender(regime);
  const variant = r.variant === 'bull' || r.variant === 'bear' ? r.variant : 'neut';
  const className = r.variant === 'warn' || r.variant === 'muted' ? r.variant : undefined;
  return (
    <Badge variant={variant} className={className}>
      {r.word}
      {r.arrow}
    </Badge>
  );
}

function pressureGauge(label: string, p: number | null) {
  const value = p === null ? 0 : (1 + p) / 2;
  const color = (p ?? 0) >= 0 ? 'bull' : 'bear';
  return <Gauge label={label} value={value} color={color} valueLabel={fmtSigned(p, 2)} />;
}

function fmt2(v: number | null | undefined): string {
  return v == null ? '—' : v.toFixed(2);
}

export function SviBody({ svi }: { svi: SviView | null }) {
  const fill = svi?.windowFillPct ?? 0;
  const bucketLabel =
    svi == null || svi.bucketVolume === null
      ? '—'
      : `${svi.bucketVolume} · ${Math.round(fill * 100)}%`;

  return (
    <>
      {/* FAST / SLOW, not SHORT / LONG: these are the 10-bucket and 50-bucket
          lookbacks on the same statistic, and the panel shows flow_regime
          values like DRIFT_LONG beside them, so the old labels read as sides. */}
      {pressureGauge('PRESSURE · FAST', svi?.pressShort ?? null)}
      {pressureGauge('PRESSURE · SLOW', svi?.pressLong ?? null)}
      {pressureGauge('PRESSURE · EMA', svi?.pressEma ?? null)}
      <div className="kv" style={{ marginTop: 10 }}>
        <div>
          <span>RUN LENGTH</span>
          <b className="num">{svi?.runLength ?? '—'}</b>
        </div>
        <div>
          <span>FLIP RATE</span>
          <b className="num">{fmt2(svi?.flipRate)}</b>
        </div>
        <div>
          <span>PERSIST LAG-1</span>
          <b className="num">{fmt2(svi?.persistLag1)}</b>
        </div>
        <div>
          <span>DIVERGENCE</span>
          <b className={`num ${svi?.divergence ? 'warn' : 'muted'}`}>
            {svi?.divergence ? 'DIVERGING' : 'NONE'}
          </b>
        </div>
      </div>
      <div style={{ marginTop: 10 }}>
        <Gauge label="BUCKET VOL" value={fill} color="accent" valueLabel={bucketLabel} />
      </div>
    </>
  );
}
