/**
 * StructurePage (§5 P7) — the Structure dashboard: sticky SummaryStrip (POC / VA /
 * NEAREST LVL / RANGE + the killzone chip) over the 12-col grid (KeyLevels 7 ·
 * VolumeProfile 5 · LevelReactions 7 · SessionRanges 5, DOM order as listed).
 *
 * `useStructureLive` feeds the live surfaces + strip; `useKeyLevelHistory` /
 * `useVolumeProfileSnapshot` hydrate the two persisted surfaces (§4.9). Key levels
 * are BUILT once at the page level so the strip's NEAREST chip + the module share the
 * cross-referenced set. Remounted per product via `key`.
 */

import { useMemo } from 'react';
import { Chip } from '../../components/Chip';
import { SummaryStrip } from '../../components/SummaryStrip';
import { useMarketState } from '../../shell/useMarketState';
import { KillzoneChip } from '../../shell/KillzoneChip';
import { fmtPrice } from '../../products/format';
import { useProduct, useProductFacts } from '../../products/productContext';
import type { ProductId } from '../../products/registry';
import type { SessionSpec } from '../../types/hello';
import { buildKeyLevels, nearestLevel } from './keyLevels';
import { KeyLevelsModule } from './modules/KeyLevelsModule';
import { LevelReactionsModule } from './modules/LevelReactionsModule';
import { SessionRangesModule } from './modules/SessionRangesModule';
import { VolumeProfileModule } from './modules/VolumeProfileModule';
import { useKeyLevelHistory, useVolumeProfileSnapshot } from './useStructureHistory';
import { useStructureLive } from './useStructureLive';
import './structure.css';

const NO_SESSIONS: readonly SessionSpec[] = [];

function StructureDashboard({ product }: { product: ProductId }) {
  const facts = useProductFacts(product);
  const decimals = facts?.price_decimals ?? 2;
  const tick = facts?.tick_size ?? 0.01;
  const sessions = facts?.sessions ?? NO_SESSIONS;

  const live = useStructureLive(product, sessions);
  const keyHistory = useKeyLevelHistory(product);
  const snapshot = useVolumeProfileSnapshot(product);

  const keyLevels = useMemo(
    () =>
      buildKeyLevels(
        keyHistory.rows,
        live.cobBlocks.map((b) => ({ price: b.price })),
        live.reactions.map((r) => ({ price: r.levelPrice, naked: r.naked })),
        tick,
      ),
    [keyHistory.rows, live.cobBlocks, live.reactions, tick],
  );
  const nearest = useMemo(() => nearestLevel(keyLevels), [keyLevels]);

  const vp = live.vp;
  // POC / VA fall back to the persisted snapshot when no live VOLUME_PROFILE frame.
  const pocChip = fmtPrice(vp?.poc ?? snapshot.poc, decimals);
  const vaVal = vp?.val ?? snapshot.val;
  const vaVah = vp?.vah ?? snapshot.vah;
  const vaChip =
    vaVal != null && vaVah != null
      ? `${fmtPrice(vaVal, decimals)}–${fmtPrice(vaVah, decimals)}`
      : '—';
  const nearestChip =
    nearest && nearest.distTicks !== null
      ? `${fmtPrice(nearest.price, decimals)} · ${nearest.distTicks}t`
      : '—';
  const liveSession = live.sessions.find((s) => s.status === 'LIVE') ?? null;
  const rangeChip = liveSession?.range == null ? '—' : liveSession.range.toFixed(decimals);
  const market = useMarketState();

  return (
    <section className="page">
      <div className="dash">
        <SummaryStrip title="STRUCTURE" marketOpen={market.open}>
          <Chip k="POC" goto="m-profile">
            {pocChip}
          </Chip>
          <Chip k="VA" goto="m-profile">
            {vaChip}
          </Chip>
          <Chip k="NEAREST LVL" goto="m-levels">
            {nearestChip}
          </Chip>
          <Chip k="RANGE" goto="m-ranges">
            {rangeChip}
          </Chip>
          <KillzoneChip key={product} />
        </SummaryStrip>
        <div className="grid">
          <KeyLevelsModule rows={keyLevels} status={keyHistory.status} nowMs={live.nowMs} decimals={decimals} />
          <VolumeProfileModule product={product} vp={vp} snapshot={snapshot} decimals={decimals} />
          <LevelReactionsModule product={product} reactions={live.reactions} decimals={decimals} />
          <SessionRangesModule sessions={live.sessions} decimals={decimals} />
        </div>
      </div>
    </section>
  );
}

export function StructurePage() {
  const { active } = useProduct();
  return <StructureDashboard key={active} product={active} />;
}
