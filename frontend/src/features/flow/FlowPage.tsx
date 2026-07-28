/**
 * FlowPage (§5 P5) — the Flow dashboard: sticky SummaryStrip of headline chips
 * (Δ / SVI / REGIME / BOOK + the D14 killzone chip) over a 24-col module grid
 * (Delta 14 · SVI 10 / Regime 9 · COB 15 / Transitions 11 · SessionCVD 13). One
 * `useFlowLive` subscription feeds the strip + every module. Remounted per product via `key`.
 *
 * The 24-col template is FLOW-only (`.flow-grid`, see flow.css): the three rows take three
 * different splits — 58/42, ≈38/62 and ≈46/54 — and none of the lower two is expressible on
 * the shared 12-col grid. Row 0 is unchanged, just doubled.
 */

import type { ReactNode } from 'react';
import { Chip } from '../../components/Chip';
import { SummaryStrip } from '../../components/SummaryStrip';
import { KillzoneChip } from '../../shell/KillzoneChip';
import { marketStripProps, useMarketState } from '../../shell/useMarketState';
import { fmtClockUtc } from '../../lib/clock';
import { fmtDeltaCompact, fmtSigned } from '../../products/format';
import { useProduct, useProductFacts } from '../../products/productContext';
import type { ProductId } from '../../products/registry';
import type { SessionSpec } from '../../types/hello';
import { axisRShort, axisRVerdict } from './axisR';
import { priceRegimeSign, shortestNonNullRung } from './regimeCells';
import { sviRegimeRender } from './sviRegime';
import { DeltaModule } from './modules/DeltaModule';
import { SviModule } from './modules/SviModule';
import { RegimeModule } from './modules/RegimeModule';
import { CobModule } from './modules/CobModule';
import { SessionCvdModule } from './modules/SessionCvdModule';
import { RegimeTransitionsRibbon } from './RegimeTransitionsRibbon';
import { useSessionCvdHistory } from './sessionCvdHistory';
import { useFlowLive } from './useFlowLive';
import './flow.css';

/** Stable empty ref for the pre-HELLO render, so the sessions dep does not churn. */
const NO_SESSIONS: readonly SessionSpec[] = [];

function DeltaChip({ live }: { live: ReturnType<typeof useFlowLive> }) {
  const row = live.delta?.['30m'];
  const v = row ? axisRShort(axisRVerdict('30m', row)) : { text: '—', cls: '' };
  return (
    <Chip k="Δ" goto="m-delta">
      {fmtDeltaCompact(row?.delta ?? null)}{' '}
      <b className={v.cls ? `${v.cls} vd` : 'vd'}>{v.text}</b>
    </Chip>
  );
}

function SviChip({ live }: { live: ReturnType<typeof useFlowLive> }) {
  const r = sviRegimeRender(live.svi?.regime ?? null);
  return (
    <Chip k="SVI" goto="m-svi">
      {r.word}
      {r.arrow && <span className={r.arrowClass}>{r.arrow}</span>} {fmtSigned(live.svi?.pressShort ?? null, 2)}
    </Chip>
  );
}

function RegimeChip({ live }: { live: ReturnType<typeof useFlowLive> }) {
  const rung = shortestNonNullRung(live.regime);
  let body: ReactNode = '—';
  if (rung) {
    body = (
      <>
        {rung.tf} · <span className={priceRegimeSign(rung.price)}>{rung.price}</span> ·{' '}
        {rung.vol ?? '·'}
      </>
    );
  }
  return (
    <Chip k="REGIME" goto="m-regime">
      {body}
    </Chip>
  );
}

function BookChip({ live }: { live: ReturnType<typeof useFlowLive> }) {
  const bp = live.cob?.balance?.bid_pct ?? null;
  const state = live.cob?.regime?.state ?? null;
  let text = '—';
  if (bp !== null) {
    const bidPct = Math.round(bp * 100);
    text = `${bidPct}/${100 - bidPct}${state ? ` ${state}` : ''}`;
  }
  return (
    <Chip k="BOOK" goto="m-cob">
      {text}
    </Chip>
  );
}

function FlowDashboard({ product }: { product: ProductId }) {
  const facts = useProductFacts(product);
  const decimals = facts?.price_decimals ?? 2;
  const sessions = facts?.sessions ?? NO_SESSIONS;
  const live = useFlowLive(product, true);
  // The session specs give the SESSION CVD list its window arithmetic — which boundary each
  // session closed at, and where the same session sat on the trading days before this one.
  const cvdHistory = useSessionCvdHistory(product, true, sessions, live.killzone);
  const market = useMarketState();
  const asOf = live.asOf !== null ? `AS OF ${fmtClockUtc(live.asOf)}` : undefined;

  return (
    <section className="page">
      <div className="dash">
        <SummaryStrip title="FLOW" note="range picker on expand" asOf={asOf} {...marketStripProps(market)}>
          <DeltaChip live={live} />
          <SviChip live={live} />
          <RegimeChip live={live} />
          <BookChip live={live} />
          <KillzoneChip key={product} />
        </SummaryStrip>
        <div className="grid flow-grid">
          <DeltaModule product={product} delta={live.delta} />
          <SviModule product={product} svi={live.svi} />
          <RegimeModule regime={live.regime} liveAnchors={live.regimeAnchors} />
          <CobModule cob={live.cob} markers={live.markers} decimals={decimals} />
          {/* Row 2 — the regime signature table beside SESSION CVD (11 + 13 of 24). Both were
              full-width rows before; pairing them is what the restructure asked for, and the
              table is the wider of the two because its rows carry five columns. */}
          <RegimeTransitionsRibbon
            product={product}
            regime={live.regime}
            liveAnchors={live.regimeAnchors}
          />
          <SessionCvdModule
            fullCvd={live.fullCvd}
            killzoneCvd={live.killzoneCvd}
            killzone={live.killzone}
            cvdSeries={live.cvdSeries}
            history={cvdHistory}
          />
        </div>
      </div>
    </section>
  );
}

export function FlowPage() {
  const { active } = useProduct();
  return <FlowDashboard key={active} product={active} />;
}
