/**
 * SVI · FLOW REGIME body (§5 P5) — shared by SviModule (dashboard) and /flow/svi
 * LIVE. Three gauges, then a kv block, then a BUCKET VOL gauge whose valueLabel
 * is `{bucket_volume} · {fill}%` — there is NO 500-target on the wire.
 *
 * The three top gauges read shortest window first: COMPOSITION over 3 buckets,
 * then PRESSURE · FAST over 10, then PRESSURE · EMA. COMPOSITION arrives on the
 * wire already scaled 0..1, so it feeds the Gauge directly while the pressure
 * pair goes through the `(1+p)/2` adapter; only the pressure pair carries a
 * signed valueLabel. The three are the SAME underlying statistic on different
 * windows, so read them as a term structure, not as three opinions.
 *
 * COMPOSITION replaced the 50-bucket PRESSURE · SLOW gauge. Over fifty buckets
 * the mean sits near zero nearly always, so that gauge rarely moved and said
 * little about who is in the tape now. The statistic itself was NOT retired: it
 * still ships on the wire, still gates ABSORBING in the classifier, and still
 * feeds the signal trigger, the prompts and Telegram.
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

/** Buy share of the last 3 closed buckets. Already 0..1, so it feeds the Gauge
 *  directly rather than through the `(1+p)/2` pressure adapter; the bull/bear
 *  split is at 0.5 because that is the balanced reading, not at 0. `null` renders
 *  an empty gauge with a `—` label: 0 is a real all-sell reading, so it must not
 *  double as "no data".
 *
 *  The sell half is derived from the ROUNDED buy half, never rounded on its own.
 *  Rounding the two independently is what broke: `Math.round` takes a .5 upward,
 *  so a share landing exactly on a half-percent rounds BOTH halves up and prints
 *  101. That is reachable in steady state on ES, where three 4000-lot buckets
 *  give a 12000 denominator. Measured over every reachable reading: 78 of ES's
 *  12001 printed 101, the worst being 60/12000 as `B 1% · S 100%`. GC and NQ
 *  never hit it, because 1500 and 4500 admit no half-percent at all, so this
 *  would have been invisible on the product most people watch. Deriving makes
 *  the two sum to 100 by construction on every product and every denominator. */
function compositionGauge(buyPct: number | null) {
  const buy = buyPct === null ? null : Math.round(buyPct * 100);
  const label = buy === null ? '—' : `B ${buy}% · S ${100 - buy}%`;
  return (
    <Gauge
      label="COMPOSITION · 3 BKT"
      value={buyPct ?? 0}
      color={buyPct !== null && buyPct >= 0.5 ? 'bull' : 'bear'}
      valueLabel={label}
    />
  );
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
      {compositionGauge(svi?.compositionBuyPct ?? null)}
      {/* FAST, not SHORT: this is the 10-bucket lookback, and the panel shows
          flow_regime values like DRIFT_LONG beside it, so the old label read as
          a side. SLOW (the 50-bucket lookback) is gone from the panel; the
          statistic behind it still ships on the wire and still feeds the
          classifier, the signal trigger, the prompts and Telegram. */}
      {pressureGauge('PRESSURE · FAST', svi?.pressShort ?? null)}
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
