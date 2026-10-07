/**
 * The intel page (K36): the strip's cadence switch, stepper and run in force over a
 * split of the BIAS card and the specialists' cards with the cycles grid. Remounted
 * per product via `key`; a 1 s clock rebuilds every time-dependent text.
 */

import { useEffect, useMemo, useState } from 'react';
import { Chip } from '../../components/Chip';
import { EmptyState } from '../../components/EmptyState';
import { SummaryStrip } from '../../components/SummaryStrip';
import { marketStripProps, useMarketState } from '../../shell/useMarketState';
import { KillzoneChip } from '../../shell/KillzoneChip';
import { useProduct } from '../../products/productContext';
import type { ProductId } from '../../products/registry';
import type { MarketCalendar } from '../../types/hello';
import {
  FAMILY,
  biasView,
  cycleInForce,
  engineName,
  gridModel,
  resolveSelection,
  stripModel,
} from './intelView';
import { gridColumns } from './intelTime';
import type { Grain } from './intelTime';
import type { BiasFrame } from './wording';
import {
  LOADING_CYCLES,
  LOADING_CYCLES_NOTE,
  NO_CYCLES_YET,
  SPECIALIST_QUERY_FAILED,
} from './wording';
import { CadenceSeg } from './specialists/CadenceSeg';
import { CandlesCard } from './specialists/CandlesCard';
import { CycleGrid } from './specialists/CycleGrid';
import { DeltaCard } from './specialists/DeltaCard';
import { FusionLine } from './specialists/FusionLine';
import { SpecialistCard } from './specialists/SpecialistCard';
import type { SpecialistFinding } from './specialists/specialistCycle';
import { useCycleWindow } from './specialists/useCycleWindow';
import { BiasCard } from './outlook/BiasCard';
import { useOutlook, useOutlookRun } from './outlook/useOutlook';
import './intel.css';

/** The four top-row cards, in the mockup's order (`:374-376`). */
const SPECIALIST_TOP = ['svi', 'liquidity', 'large_trades', 'options'] as const;

function IntelDashboard({ product }: { product: ProductId }) {
  const [grain, setGrain] = useState<Grain>('1h');
  const [selectedCloseS, setSelectedCloseS] = useState<number | null>(null);
  const [frame, setFrame] = useState<BiasFrame>('30m');
  const [family, setFamily] = useState<string | null>(null);

  const [nowMs, setNowMs] = useState(() => Date.now());
  useEffect(() => {
    const id = setInterval(() => setNowMs(Date.now()), 1000);
    return () => clearInterval(id);
  }, []);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setSelectedCloseS(null);
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, []);

  const facts = useProduct().facts[product];
  const market = useMarketState();

  const tz = facts?.market_hours?.tz ?? null;
  const openHm = facts?.market_hours?.open ?? null;
  const closeHm = facts?.market_hours?.close ?? null;
  const holidays = facts?.market_hours?.holidays.join(' ') ?? '';
  const cal = useMemo<MarketCalendar | null>(() => {
    if (tz === null || openHm === null || closeHm === null) return null;
    return {
      tz,
      open: openHm,
      close: closeHm,
      holidays: holidays === '' ? [] : holidays.split(' '),
    };
  }, [tz, openHm, closeHm, holidays]);

  const nowS = Math.floor(nowMs / 1000);
  const win = useCycleWindow(product, cal);
  const outlook = useOutlook(product, cal);
  const closes = cal === null ? [] : gridColumns(cal, nowS, grain);
  const sel = resolveSelection(closes, selectedCloseS);
  const bias =
    cal === null
      ? null
      : biasView({
          cal,
          nowS,
          frame,
          runs: outlook.runs,
          selectedCloseS: sel,
          generating: outlook.generating,
          generatingSinceMs: outlook.generatingSinceMs,
          busyFrame: outlook.busyFrame,
          requestFailed: outlook.requestFailed,
          phase: market.phase,
        });
  const run = useOutlookRun(product, bias === null ? null : (bias.shown?.id ?? null));

  if (cal === null || bias === null) {
    return (
      <section className="page">
        <div className="dash">
          <SummaryStrip title="INTEL" {...marketStripProps(market)}>
            <CadenceSeg product={product} />
            <span className="itl-grow" />
            <KillzoneChip key={product} />
          </SummaryStrip>
          <EmptyState title={LOADING_CYCLES} description={LOADING_CYCLES_NOTE} />
        </div>
      </section>
    );
  }

  const shownIndex = sel === null ? closes.length - 1 : closes.indexOf(sel);
  const stepLater = () => {
    const next = shownIndex + 1;
    setSelectedCloseS(next === closes.length - 1 ? null : closes[next]);
  };
  const column =
    sel === null ? { closeS: closes[closes.length - 1], isNow: true } : { closeS: sel, isNow: false };
  const cycle = cycleInForce(win.cycles, column, nowS);
  const strip = stripModel({ cycle, closeS: column.closeS, live: sel === null });
  const grid = gridModel({
    cal,
    nowS,
    grain,
    cycles: win.cycles,
    runs: outlook.runs,
    truncated: win.truncated || outlook.truncated,
  });
  const decimals = facts?.price_decimals ?? 2;
  const symbol = facts?.root_symbol ?? '';
  const contract = facts?.contract ?? '';
  const hl = (key: string): boolean => family !== null && FAMILY[key] === family;
  const findingFor = (key: string): SpecialistFinding | null => cycle?.findings.get(key) ?? null;

  return (
    <section className="page">
      <div className="dash">
        <SummaryStrip title="INTEL" {...marketStripProps(market)} live={sel === null}>
          <CadenceSeg product={product} />
          <span className="itl-grow" />
          {strip.viewing !== null && <Chip className="itl-warnline">{strip.viewing}</Chip>}
          <div className="itl-step">
            <button
              type="button"
              className="itl-sbtn"
              aria-label="Earlier close"
              disabled={shownIndex <= 0}
              onClick={() => setSelectedCloseS(closes[shownIndex - 1])}
            >
              ‹
            </button>
            <span className="itl-cyc">{strip.cycT}</span>
            <button
              type="button"
              className="itl-sbtn"
              aria-label="Later close"
              disabled={shownIndex === -1 || shownIndex >= closes.length - 1}
              onClick={stepLater}
            >
              ›
            </button>
          </div>
          <span className="itl-muted itl-cycs">{strip.cycS}</span>
          {sel !== null && (
            <button type="button" className="itl-live" onClick={() => setSelectedCloseS(null)}>
              RETURN TO LIVE
            </button>
          )}
          <KillzoneChip key={product} />
        </SummaryStrip>
        <div className="itl-split">
          <BiasCard
            frame={frame}
            view={bias}
            run={run.run}
            runStatus={run.status}
            listStatus={outlook.status}
            symbol={symbol}
            contract={contract}
            onFrame={setFrame}
            onGenerate={() => outlook.generate(frame)}
            onFamily={setFamily}
          />
          <div className="itl-main">
            {win.status === 'error' ? (
              <EmptyState title={SPECIALIST_QUERY_FAILED} />
            ) : win.status === 'done' && win.cycles.length === 0 ? (
              <EmptyState title={NO_CYCLES_YET} />
            ) : win.status === 'done' ? (
              <>
                <div className="itl-specs">
                  {SPECIALIST_TOP.map((key) => (
                    <SpecialistCard
                      key={key}
                      specialistKey={key}
                      finding={findingFor(key)}
                      decimals={decimals}
                      hl={hl(key)}
                    />
                  ))}
                </div>
                <DeltaCard finding={findingFor('cumulative_delta')} hl={hl('cumulative_delta')} />
                <CandlesCard finding={findingFor('candles')} hl={hl('candles')} />
                <FusionLine fusion={cycle?.fusion ?? null} model={engineName(cycle)} />
                <CycleGrid
                  model={grid}
                  grain={grain}
                  onGrain={setGrain}
                  selectedCloseS={sel}
                  onSelect={setSelectedCloseS}
                />
              </>
            ) : (
              <EmptyState title={LOADING_CYCLES} description={LOADING_CYCLES_NOTE} />
            )}
          </div>
        </div>
      </div>
    </section>
  );
}

export function IntelPage() {
  const { active } = useProduct();
  return <IntelDashboard key={active} product={active} />;
}
