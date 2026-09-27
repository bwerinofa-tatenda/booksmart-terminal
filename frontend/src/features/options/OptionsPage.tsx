/**
 * OptionsPage (§5 P8) — the Options dashboard: sticky SummaryStrip (NET GEX / ZERO-Γ /
 * P/C / UOA·8H / SNAP AGE + the killzone chip) over the 12-col grid (GexLadder 7 ·
 * Hedging 5 · Uoa 7 · ZeroDte 5 · Health 12, DOM order as listed).
 *
 * `useOptionsLive` feeds the live surfaces + strip (OPTIONS_LADDER/OPTIONS_STATUS/UOA/
 * UOA_STATUS); `useOptionsSource` hydrates Health's SOURCE/PROVIDER (§4.9). The GEX
 * ladder is LIVE-only (§4.9 exclusion). Remounted per product via `key`.
 *
 * Strip NET GEX/ZERO-Γ/P/C read the ALL bucket (the "header-DTE" default — the topbar
 * hedging-strip owns per-DTE selection; FLAGGED in the run report).
 */

import { Chip } from '../../components/Chip';
import { SummaryStrip } from '../../components/SummaryStrip';
import { marketStripProps, useMarketState } from '../../shell/useMarketState';
import { KillzoneChip } from '../../shell/KillzoneChip';
import { fmtDeltaCompact, fmtPrice, fmtTs } from '../../products/format';
import { useProduct, useProductFacts } from '../../products/productContext';
import type { ProductId } from '../../products/registry';
import { GexLadderModule } from './modules/GexLadderModule';
import { HealthModule } from './modules/HealthModule';
import { HedgingDetailModule } from './modules/HedgingDetailModule';
import { UoaFeedModule } from './modules/UoaFeedModule';
import { ZeroDteModule } from './modules/ZeroDteModule';
import { useOptionsLive } from './useOptionsLive';
import { useOptionsSource, useUoaSeed } from './useOptionsHistory';
import { mergeUoaRows } from './optionsLogic';
import './options.css';

const EMDASH = '—';
const EIGHT_HOURS_S = 8 * 3600;

function OptionsDashboard({ product }: { product: ProductId }) {
  const facts = useProductFacts(product);
  const decimals = facts?.price_decimals ?? 2;

  const live = useOptionsLive(product);
  const source = useOptionsSource(product);
  // B15b: the UOA feed was live-only, so it was empty on every cold load and the
  // 8H chip could only ever count prints that arrived since mount.
  const uoaSeed = useUoaSeed(product);
  const uoaRows = mergeUoaRows(live.uoa, uoaSeed.rows);

  // Live ALL bucket wins; a closed-market cold start (no live ladder) falls back
  // per-cell to the persisted options_snapshots seed (net GEX = total_gex_weighted).
  const headerBucket = live.ladder.buckets?.all;
  const netGexValue = headerBucket ? headerBucket.net_gex : source.netGex;
  const netGex = fmtDeltaCompact(netGexValue);
  // D-B6b: the delta is what is PRINTED minus the second-newest persisted snapshot, so the
  // two numbers in the chip always belong to each other.
  const netGexDelta =
    netGexValue !== null && source.netGexPrev !== null ? netGexValue - source.netGexPrev : null;
  // A one-sided book measured no flip, which is not the same unknown as the seed
  // path having nothing to show. See HedgingStrip for why the width is omitted.
  const zeroGamma =
    headerBucket?.zero_gamma == null && headerBucket?.zero_gamma_status === 'one_sided'
      ? 'NO FLIP'
      : headerBucket
        ? fmtPrice(headerBucket.zero_gamma, decimals)
        : fmtPrice(source.zeroGamma, decimals);
  const pcRatio = headerBucket
    ? (headerBucket.pc_ratio?.toFixed(2) ?? EMDASH)
    : source.pcRatio !== null
      ? source.pcRatio.toFixed(2)
      : EMDASH;

  const nowS = Math.floor(live.nowMs / 1000);
  const uoa8h = uoaRows.filter((r) => r.ts !== null && r.ts >= nowS - EIGHT_HOURS_S).length;

  // SNAP AGE falls back to the seed row's ts (large stale values are honest).
  const snapTs = live.ladder.ts !== null ? live.ladder.ts : source.ts;
  const snapAge =
    snapTs === null ? EMDASH : (() => {
      const s = Math.max(0, nowS - snapTs);
      return s < 60 ? `${s}s` : `${Math.floor(s / 60)}m`;
    })();

  const market = useMarketState();

  return (
    <section className="page">
      <div className="dash">
        <SummaryStrip title="OPTIONS" {...marketStripProps(market)}>
          <Chip k="NET GEX" goto="m-gex">
            {netGex}
            {netGexDelta === null ? null : (
              <span className="muted" title={`since ${fmtTs(source.prevTs)}`}>
                {` Δ ${fmtDeltaCompact(netGexDelta)}`}
              </span>
            )}
          </Chip>
          <Chip k="ZERO-Γ" goto="m-gex">
            {zeroGamma}
          </Chip>
          <Chip k="P/C" goto="m-gex">
            {pcRatio}
          </Chip>
          <Chip k="UOA·8H" goto="m-uoa">
            {uoa8h}
          </Chip>
          <Chip k="SNAP AGE" goto="m-health">
            {snapAge}
          </Chip>
          <KillzoneChip key={product} />
        </SummaryStrip>
        <div className="grid">
          <GexLadderModule ladder={live.ladder} decimals={decimals} />
          <HedgingDetailModule product={product} allHedging={headerBucket?.hedging ?? null} ladderTs={live.ladder.ts} />
          <UoaFeedModule product={product} rows={uoaRows} status={live.uoaStatus} />
          <ZeroDteModule ladder={live.ladder} decimals={decimals} />
          <HealthModule
            ladder={live.ladder}
            optionsStatus={live.optionsStatus}
            source={source}
            nowMs={live.nowMs}
            decimals={decimals}
          />
        </div>
      </div>
    </section>
  );
}

export function OptionsPage() {
  const { active } = useProduct();
  return <OptionsDashboard key={active} product={active} />;
}
