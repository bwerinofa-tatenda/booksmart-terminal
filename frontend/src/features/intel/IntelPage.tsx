/**
 * IntelPage (§5 P9) — the Intel dashboard: a sticky SummaryStrip (INTEL; LATEST
 * BRIEF / ACTIVE / LAST OUTCOME chips + killzone) over BriefsReader (#m-briefs
 * span7) and SignalBoard (#m-signals span5). No detail routes — the section IS the
 * detail. Remounted per product via `key`.
 *
 * The shared signal store is populated by `useSignalFeed` mounted ONCE at the
 * persistent shell level (`app/App.tsx`) so the chart's P4b pins stay live off-Intel;
 * this page only READS that store. `useBriefs` + `useSignalEvents` feed the two
 * modules; a 1s clock advances the brief-age labels.
 */

import { useEffect, useMemo, useState } from 'react';
import { Chip } from '../../components/Chip';
import { type TimeContext } from '../../components/RangePicker';
import { SummaryStrip } from '../../components/SummaryStrip';
import { marketStripProps, useMarketState } from '../../shell/useMarketState';
import { KillzoneChip } from '../../shell/KillzoneChip';
import { useProduct, useProductFacts } from '../../products/productContext';
import type { ProductId } from '../../products/registry';
import { derivedStatus, type SignalCard, useSignalStore } from '../../store/signals';
import { BriefsReader } from './BriefsReader';
import { GatedAttempts } from './GatedAttempts';
import { SignalBoard } from './SignalBoard';
import { IntelTabs } from './specialists/IntelTabs';
import { ageLabel } from './format';
import { useBriefs } from './useBriefs';
import { useSignalEvents } from './useSignalEvents';
import { useSignalRange } from './useSignalRange';
import './intel.css';
import './specialists/specialists.css';

const EMPTY: readonly SignalCard[] = [];

function IntelDashboard({ product }: { product: ProductId }) {
  const facts = useProductFacts(product);
  const decimals = facts?.price_decimals ?? 2;

  // The signal store is populated by useSignalFeed at the shell level (App.tsx) — this
  // page only reads it (no mount here, to avoid a double-subscribe/double-load).
  // The SIGNALS range. It is deliberately NOT persisted (resets to LIVE on mount, as TapePage
  // does) and never writes the shared store, which also feeds the chart's P4b pins.
  const [ctx, setCtx] = useState<TimeContext>({ mode: 'LIVE' });
  const range = useSignalRange(product, facts?.root_symbol ?? null, ctx);

  const briefs = useBriefs(product);
  // The timeline follows the range, or a historical card renders empty and reads as
  // "nothing happened to this signal" rather than "not loaded".
  const events = useSignalEvents(product, ctx);
  const signals = useSignalStore((s) => s.byProduct[product] ?? EMPTY);

  const [nowMs, setNowMs] = useState(() => Date.now());
  useEffect(() => {
    const id = setInterval(() => setNowMs(Date.now()), 1000);
    return () => clearInterval(id);
  }, []);

  const latestBrief = briefs.list[0] ?? null;
  const latestBriefChip = latestBrief
    ? `${ageLabel(latestBrief.createdAt, nowMs)} · ${latestBrief.briefType}`
    : '—';

  // Count/outcome off the DERIVED status (all-targets-hit → HIT), matching the SignalBoard
  // buckets exactly — otherwise a stale-ACTIVE-but-all-TPs-hit signal shows HIT on the board
  // while the strip counts it ACTIVE and omits it from LAST OUTCOME.
  const activeCount = signals.filter((s) => {
    // An emission has no lifecycle to be terminal, so the filter below would count every
    // bias mark as a live trade (F14). Routed on the key, never on the status.
    if (s.episodeEmission) return false;
    const st = derivedStatus(s);
    return st !== 'HIT' && st !== 'INVALIDATED';
  }).length;

  const lastOutcome = useMemo(() => {
    const terminal = signals
      .filter((s) => {
        const st = derivedStatus(s);
        return st === 'HIT' || st === 'INVALIDATED';
      })
      .sort((a, b) => (b.timestamp ?? 0) - (a.timestamp ?? 0));
    return terminal.length > 0 ? derivedStatus(terminal[0]) : '—';
  }, [signals]);

  const market = useMarketState();

  return (
    <section className="page">
      <div className="dash">
        <SummaryStrip title="INTEL" {...marketStripProps(market)}>
          <IntelTabs product={product} active="intel" />
          <Chip k="LATEST BRIEF" goto="m-briefs">
            {latestBriefChip}
          </Chip>
          <Chip k="ACTIVE" goto="m-signals">
            {activeCount}
          </Chip>
          <Chip k="LAST OUTCOME" goto="m-signals">
            {lastOutcome}
          </Chip>
          <KillzoneChip key={product} />
        </SummaryStrip>
        <div className="grid">
          <BriefsReader briefs={briefs} nowMs={nowMs} />
          <SignalBoard
            product={product}
            events={events}
            decimals={decimals}
            ctx={ctx}
            onCtxChange={setCtx}
            range={range}
          />
          {/* P13: blocked attempts (#m-gated, span12) under the SignalBoard. */}
          <GatedAttempts product={product} ctx={ctx} />
        </div>
      </div>
    </section>
  );
}

export function IntelPage() {
  const { active } = useProduct();
  return <IntelDashboard key={active} product={active} />;
}
