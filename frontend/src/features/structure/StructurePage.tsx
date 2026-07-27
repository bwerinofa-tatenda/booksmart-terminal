/**
 * StructurePage (§5 P7) — the Structure dashboard: sticky SummaryStrip (POC / VA /
 * NEAREST LVL / RANGE + the killzone chip) over the 12-col grid. TWO modules:
 * KeyLevels 7 down the left, VolumeProfile 5 on the right with SESSION RANGES in its
 * lower region (the operator dropped the LevelReactions list 2026-07-26 —
 * LEVEL_REACTION frames are still consumed, as the KeyLevels NAKED cross-reference —
 * and folded Session Ranges into the profile card rather than leave it a slot).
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

  // Market state gates the session-range STATUS column (a wall-clock-only rule called
  // NEW_YORK live all Sunday afternoon), so it is read BEFORE the live hub.
  const market = useMarketState();
  const live = useStructureLive(product, sessions, market.open);
  const keyHistory = useKeyLevelHistory(product);
  const snapshot = useVolumeProfileSnapshot(product);

  const keyLevels = useMemo(
    () =>
      buildKeyLevels(
        keyHistory.rows,
        live.cobBlocks.map((b) => ({ price: b.price })),
        live.reactions.map((r) => ({ price: r.levelPrice, naked: r.naked })),
        tick,
        live.lastPrice,
      ),
    [keyHistory.rows, live.cobBlocks, live.reactions, tick, live.lastPrice],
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
  // The strip's RANGE chip follows the LIVE session; with the market shut there is
  // none, so it falls back to the newest CLOSED row — the range that last happened.
  const chipSession =
    live.sessions.find((s) => s.status === 'LIVE') ??
    [...live.sessions].reverse().find((s) => s.status === 'CLOSED' && s.range !== null) ??
    null;
  const rangeChip = chipSession?.range == null ? '—' : chipSession.range.toFixed(decimals);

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
          {/* SESSION RANGES moved INTO the profile card (2026-07-24 spec), so the
              chip's scroll target moved with it — `m-ranges` no longer exists. */}
          <Chip k="RANGE" goto="m-profile">
            {rangeChip}
          </Chip>
          <KillzoneChip key={product} />
        </SummaryStrip>
        <div className="grid">
          <KeyLevelsModule rows={keyLevels} status={keyHistory.status} nowMs={live.nowMs} decimals={decimals} />
          <VolumeProfileModule
            product={product}
            vp={vp}
            snapshot={snapshot}
            decimals={decimals}
            sessions={live.sessions}
            sessionsFallbackDate={live.sessionsFallbackDate}
          />
        </div>
      </div>
    </section>
  );
}

export function StructurePage() {
  const { active } = useProduct();
  return <StructureDashboard key={active} product={active} />;
}
