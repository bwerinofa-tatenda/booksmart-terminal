/**
 * DecisionPanel (§5W2 P13) — the shared "why emitted / why blocked" render for a parsed
 * `EmissionDecisionView`. Used by BOTH the P9 card's "▸ Decision" section and each
 * expanded #m-gated blocked-attempt row. Purely presentational + defensive: a null view
 * (absent/malformed decision) → a "decision unavailable" degraded row, never a crash;
 * unknown gate/component ids render generically.
 *
 * Layout (plan 627.1): gates as PASS/FAIL/SKIP chips (FAIL red) · score components as
 * small SIGNED horizontal bars with value labels · a net-vs-floor scale with the LOW /
 * MEDIUM / HIGH tier bands + a marker at `net` · the final tier badge, plus `declared
 * {declaredConfidence}` beside the tier whenever it differs from the code-owned final tier.
 */

import { Badge } from '../../components/Badge';
import {
  CORE_COMPONENTS,
  EMISSION_FLOOR,
  EMISSION_TIER_HIGH,
  EMISSION_TIER_MEDIUM,
  type ComponentBar,
  type EmissionDecisionView,
  type GateStatus,
  tierVariant,
} from './decision';

// Fixed net scale domain (points): below floor is the score-blocked zone; the LOW/MEDIUM/
// HIGH bands are anchored at the sheet-locked thresholds (see decision.ts). The marker is
// clamped into [SCALE_MIN, SCALE_MAX].
const SCALE_MIN = -2;
const SCALE_MAX = 8;
const SCALE_SPAN = SCALE_MAX - SCALE_MIN;
const pctOf = (v: number): number => ((Math.max(SCALE_MIN, Math.min(SCALE_MAX, v)) - SCALE_MIN) / SCALE_SPAN) * 100;

function fmtSigned(v: number): string {
  return `${v >= 0 ? '+' : ''}${v.toFixed(1)}`;
}

const GATE_CLASS: Record<GateStatus, string> = {
  PASS: 'dec-gate-pass',
  FAIL: 'dec-gate-fail',
  SKIP: 'dec-gate-skip',
  UNKNOWN: 'dec-gate-unknown',
};
const GATE_LABEL: Record<GateStatus, string> = { PASS: 'PASS', FAIL: 'FAIL', SKIP: 'SKIP', UNKNOWN: '?' };

function ComponentRow({ bar, mag }: { bar: ComponentBar; mag: number }) {
  const pos = bar.value >= 0;
  const width = mag > 0 ? (Math.abs(bar.value) / mag) * 50 : 0;
  return (
    <div className="dec-comp" title={`${bar.id} ${fmtSigned(bar.value)}`}>
      <span className="dec-comp-id num">{bar.id}</span>
      <div className="dec-comp-track">
        <span className="dec-comp-axis" />
        <span
          className={`dec-comp-fill ${pos ? 'pos' : 'neg'}`}
          style={pos ? { left: '50%', width: `${width}%` } : { right: '50%', width: `${width}%` }}
        />
      </div>
      <span className={`dec-comp-val num ${pos ? 'pos' : 'neg'}`}>{fmtSigned(bar.value)}</span>
    </div>
  );
}

export function DecisionPanel({
  view,
  declaredConfidence,
}: {
  view: EmissionDecisionView | null;
  declaredConfidence?: string | null;
}) {
  if (view === null) {
    return <div className="dec-unavailable low num">decision unavailable</div>;
  }

  // Core components always; reserved / unknown rows only when populated (nonzero).
  const bars = view.components.filter((c) => CORE_COMPONENTS.has(c.id) || c.value !== 0);
  const mag = Math.max(6, ...bars.map((c) => Math.abs(c.value)));
  const declaredDiffers =
    declaredConfidence != null && view.finalTier != null && declaredConfidence !== view.finalTier;

  return (
    <div className="dec-panel">
      <div className="dec-head">
        {/* Only a definite emit flag makes a confident verdict: true → EMIT, false →
            BLOCKED. A null/absent emit (corrupted decision_json only — unreachable from the
            real producer) degrades to a neutral "—" badge, never a false confident EMIT. */}
        <Badge
          variant={view.emit === true ? 'bull' : view.emit === false ? 'bear' : 'neut'}
          className="num dec-verdict"
        >
          {view.emit === true ? 'EMIT' : view.emit === false ? 'BLOCKED' : '—'}
        </Badge>
        {view.finalTier !== null && (
          <Badge variant={tierVariant(view.emit, view.finalTier)} className="num dec-tier">
            {view.finalTier}
          </Badge>
        )}
        {declaredDiffers && (
          <span className="dec-declared num" title="pre-veto declared confidence">
            declared {declaredConfidence}
          </span>
        )}
        <span className="sp" style={{ flex: 1 }} />
        {view.net !== null && <span className="dec-net num">net {view.net.toFixed(1)}</span>}
        {view.emit === false && view.primaryReason !== null && (
          <span className="dec-reason num" title="primary blocked reason">
            {view.primaryReason}
          </span>
        )}
      </div>

      {view.gates.length > 0 && (
        <div className="dec-gates">
          {view.gates.map((g) => (
            <span key={g.id} className={`dec-gate num ${GATE_CLASS[g.status]}`} title={`${g.id}: ${g.raw}`}>
              <b>{g.id}</b>
              {GATE_LABEL[g.status]}
            </span>
          ))}
        </div>
      )}

      {bars.length > 0 && (
        <div className="dec-comps">
          {bars.map((b) => (
            <ComponentRow key={b.id} bar={b} mag={mag} />
          ))}
        </div>
      )}

      {view.net !== null && (
        <div className="dec-scale" title={`net ${view.net.toFixed(1)} · floor ${EMISSION_FLOOR}`}>
          <div className="dec-scale-track">
            <span className="dec-band below" style={{ left: 0, width: `${pctOf(EMISSION_FLOOR)}%` }} />
            <span
              className="dec-band low"
              style={{ left: `${pctOf(EMISSION_FLOOR)}%`, width: `${pctOf(EMISSION_TIER_MEDIUM) - pctOf(EMISSION_FLOOR)}%` }}
            />
            <span
              className="dec-band medium"
              style={{ left: `${pctOf(EMISSION_TIER_MEDIUM)}%`, width: `${pctOf(EMISSION_TIER_HIGH) - pctOf(EMISSION_TIER_MEDIUM)}%` }}
            />
            <span className="dec-band high" style={{ left: `${pctOf(EMISSION_TIER_HIGH)}%`, right: 0 }} />
            <span className="dec-floor" style={{ left: `${pctOf(EMISSION_FLOOR)}%` }} title={`floor ${EMISSION_FLOOR}`} />
            <span className={`dec-marker ${view.emit === false ? 'blocked' : 'emit'}`} style={{ left: `${pctOf(view.net)}%` }} />
          </div>
          <div className="dec-scale-lbls num">
            <span>floor {EMISSION_FLOOR.toFixed(0)}</span>
            <span>med {EMISSION_TIER_MEDIUM.toFixed(0)}</span>
            <span>high {EMISSION_TIER_HIGH.toFixed(1)}</span>
          </div>
        </div>
      )}
    </div>
  );
}
