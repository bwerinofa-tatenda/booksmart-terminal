/**
 * Hedging component gauges (§5 P8) — shared by HedgingDetailModule + ZeroDteModule.
 *
 * Rendered DYNAMICALLY from `bucket.hedging.components` (§4.3 opaque pass-through):
 * each NUMERIC key → a unipolar Gauge fed the pinned `(1+v)/2` adapter (components are
 * SIGNED [−1,1]), color by sign, label prettified from the key, valueLabel signed 2dp;
 * each NON-numeric value → a kv text row (never crashes the numeric gauge). Iterates
 * payload key order. NEVER hardcodes a component list — the engine's mix includes the
 * revived `oi_shift_score` and future dealer-flow fields arrive without a code change.
 * The header carries `regime` + `regime_intensity` (Γ).
 */

import { Badge } from '../../components/Badge';
import { Gauge } from '../../components/micro/Gauge';
import type { LadderHedging } from '../../types/events';
import { dirVariant, splitComponents } from './optionsLogic';

const EMDASH = '—';

export function ComponentGauges({ hedging }: { hedging: LadderHedging | null | undefined }) {
  if (!hedging) {
    return <div className="op-nodata num">{EMDASH}</div>;
  }
  const { gauges, rows } = splitComponents(hedging.components);
  return (
    <>
      <div className="op-hedge-head">
        <Badge variant={dirVariant(hedging.direction)}>{hedging.direction}</Badge>
        <span className="op-regime num">
          {hedging.regime}
          <i className="op-gamma">Γ {hedging.regime_intensity.toFixed(2)}</i>
        </span>
      </div>
      {gauges.length === 0 && rows.length === 0 && <div className="op-nodata num">{EMDASH}</div>}
      {gauges.map((g) => (
        <Gauge key={g.key} label={g.label} value={g.value} color={g.color} valueLabel={g.valueLabel} />
      ))}
      {rows.length > 0 && (
        <div className="op-kv" style={{ marginTop: 8 }}>
          {rows.map((r) => (
            <div key={r.key}>
              <span>{r.label}</span>
              <b className="num">{r.text}</b>
            </div>
          ))}
        </div>
      )}
    </>
  );
}
