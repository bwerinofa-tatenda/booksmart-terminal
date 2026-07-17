/**
 * PlacementSection (§5W2 P15) — the P9 signal card's "Placement" telemetry section,
 * rendered ONLY when the signal payload carries a `placement_path` (absent → this component
 * is never mounted → byte-identical vs the P9 fixtures). Purely presentational + defensive:
 * a partial path degrades per-field to "—", never a crash.
 *
 * Layout (plan line 642): a state badge (PENDING ENTRY / ACTIVE / TERMINAL: {reason}), the
 * activation price+time (or "entry never touched"), ONE horizontal excursion bar —
 * stop ◄——— entry ———► farthest target — with MFE (green) / MAE (red) ticks at their prices
 * and ✓ ticks for crossed targets, then the guarded numeric row (MFE pts / R · MAE pts · T1
 * capture %). The bar is pure CSS/inline-positioned spans (house idiom — no canvas).
 */

import { Badge } from '../../components/Badge';
import { fmtPrice, fmtTs } from '../../products/format';
import type { SignalTarget } from '../../store/signals';
import { toEpoch } from './signalCard';
import {
  buildExcursionBar,
  entryZoneMid,
  type ExcursionTick,
  farthestTargetPrice,
  type PlacementView,
  rMultiple,
  STATE_ACTIVE,
  STATE_PENDING,
  STATE_TERMINAL,
  t1Capture,
} from './placementPath';

type BadgeVariant = 'bull' | 'bear' | 'neut';

/** Terminal-reason → semantic color (path_metrics.py terminal vocabulary). */
function terminalVariant(reason: string | null): BadgeVariant {
  if (reason === 'TARGET_LADDER_COMPLETE') return 'bull';
  if (reason === 'STOP_HIT' || reason === 'INVALIDATION' || reason === 'REVERSED') return 'bear';
  return 'neut'; // HORIZON_60M, ENTRY_NOT_TOUCHED, unknown
}

function stateBadge(view: PlacementView): { text: string; variant: BadgeVariant; muted: boolean } {
  if (view.state === STATE_PENDING) return { text: 'PENDING ENTRY', variant: 'neut', muted: true };
  if (view.state === STATE_ACTIVE) return { text: 'ACTIVE', variant: 'neut', muted: false };
  if (view.state === STATE_TERMINAL) {
    return { text: `TERMINAL: ${view.terminalReason ?? '—'}`, variant: terminalVariant(view.terminalReason), muted: false };
  }
  return { text: view.state, variant: 'neut', muted: true }; // unknown state → neutral
}

function tickTitle(tick: ExcursionTick, decimals: number): string {
  const px = fmtPrice(tick.price, decimals);
  switch (tick.kind) {
    case 'stop':
      return `stop ${px}`;
    case 'entry':
      return `entry ${px}`;
    case 'mfe':
      return `MFE peak ${px}`;
    case 'mae':
      return `MAE trough ${px}`;
    case 'target':
      return `T${tick.targetIndex ?? ''} ${px}${tick.crossed ? ' ✓ crossed' : ''}`;
  }
}

function Tick({ tick, decimals }: { tick: ExcursionTick; decimals: number }) {
  const crossed = tick.kind === 'target' && tick.crossed;
  return (
    <span
      className={`pp-tick pp-${tick.kind}${crossed ? ' crossed' : ''}`}
      style={{ left: `${tick.pct}%` }}
      title={tickTitle(tick, decimals)}
    >
      {crossed ? '✓' : ''}
    </span>
  );
}

export function PlacementSection({
  view,
  side,
  stopLoss,
  entryPrice,
  targets,
  decimals,
}: {
  view: PlacementView;
  side: string; // signal_type: LONG / SHORT (raw)
  stopLoss: number | null;
  entryPrice: number | null;
  targets: readonly SignalTarget[];
  decimals: number;
}) {
  const sb = stateBadge(view);
  const activated = view.activationPrice !== null;
  const activationTs = toEpoch(view.activationAt);

  // Excursion-bar geometry: the card owns the stop price + target prices (placement_path
  // stores planned_risk/t1 as DISTANCES, not the stop level); prefer the placement targets,
  // fall back to the card's. Entry anchor = activation, else the zone mid, else the card entry.
  const isLong = side === 'LONG';
  const oriented = side === 'LONG' || side === 'SHORT';
  const target =
    farthestTargetPrice(view.targets, isLong) ??
    farthestTargetPrice(
      targets.map((t) => ({ plannedPrice: t.price })),
      isLong,
    );
  const entry = view.activationPrice ?? entryZoneMid(view) ?? entryPrice;
  const bar = oriented ? buildExcursionBar(view, { isLong, stop: stopLoss, entry, target }) : null;

  // Numeric row — guarded R-multiple / T1 capture mirror the frozen plan formulas.
  const rMult = rMultiple(view.mfePoints, view.plannedRiskPoints);
  const t1cap = t1Capture(view.t1RewardPoints, view.mfePoints);
  const nums = [
    `MFE ${fmtPrice(view.mfePoints, decimals)} pts${rMult !== null ? ` (${rMult.toFixed(1)}R)` : ''}`,
    `MAE ${fmtPrice(view.maePoints, decimals)} pts`,
  ];
  // T1 capture always renders, with an em-dash placeholder when undefined (mfe ≤ 0 / absent) so
  // it stays consistent with the MFE/MAE siblings (fmtPrice renders "—"). The R-term omission
  // above stays as-is — plan-blessed.
  nums.push(`T1 capture ${t1cap !== null ? `${Math.round(t1cap * 100)}%` : '—'}`);

  return (
    <div className="sig-place">
      <div className="pp-head">
        <span className="pp-title">PLACEMENT</span>
        <Badge variant={sb.variant} className={`num${sb.muted ? ' muted' : ''}`}>
          {sb.text}
        </Badge>
        <span className="sp" />
        {activated ? (
          <span className="pp-act num" title="entry-zone activation">
            entry {fmtPrice(view.activationPrice, decimals)}
            {activationTs !== null ? ` · ${fmtTs(activationTs)}` : ''}
          </span>
        ) : (
          <span className="pp-act pp-untouched">entry never touched</span>
        )}
      </div>

      {bar !== null && (
        <div className="pp-bar">
          <div className="pp-track">
            {bar.ticks.map((t, i) => (
              <Tick key={i} tick={t} decimals={decimals} />
            ))}
          </div>
          <div className="pp-lbls num">
            <span title="stop">◄ {fmtPrice(bar.stop, decimals)}</span>
            {bar.entry !== null && <span title="entry">{fmtPrice(bar.entry, decimals)}</span>}
            <span title="farthest target">{fmtPrice(bar.target, decimals)} ►</span>
          </div>
        </div>
      )}

      <div className="pp-nums num">{nums.join(' · ')}</div>
    </div>
  );
}
