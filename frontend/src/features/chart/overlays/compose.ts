/**
 * LevelsData composition orchestrator (§5 P4b). Assembles the pre-price overlay
 * slice the engine renders in its single pass (key levels, COB blocks, GEX walls +
 * zero-γ, stack/pull markers) from the live overlay data + the per-product gears.
 * `lts` is left empty — large trades draw via the registered D10 overlay
 * (`largeTrades.ts`), not the static path. Master toggles gate rendering via the
 * engine's `OverlayFlags`, so the full set is always composed here.
 */

import type { LevelsData } from '../engine/types';
import type { ProductOverlaySettings } from '../../../store/overlaySettings';
import { tradingDayStartEpoch } from '../../../products/tradingDay';
import { composeCob } from './cob';
import { composeGex } from './gex';
import { composeKeyLevels } from './keyLevels';
import { composeStackPull } from './stackPull';
import type { OverlayLiveData } from './data';

export interface ComposeInput {
  data: OverlayLiveData;
  settings: ProductOverlaySettings;
  tickSize: number;
  lastPrice: number | null;
  nowSec: number;
}

export function composeLevels(input: ComposeInput): LevelsData {
  const { data, settings, tickSize, lastPrice, nowSec } = input;

  const kl = composeKeyLevels({
    vp: data.vp,
    keyLevels: [...data.keyLevels.values()],
    dailyRows: data.dailyRows,
    naked: data.naked,
    cobBlocks: data.cobBlocks,
    anchorPrice: lastPrice,
    tickSize,
    epsilonTicks: settings.cobGear.dedupEpsilonTicks,
    dayBoundary: tradingDayStartEpoch(nowSec * 1000),
    gear: settings.keyLevelsGear,
  });

  const cob = composeCob({
    cobBlocks: data.cobBlocks,
    mergedCobPrices: kl.mergedCobPrices,
    tickSize,
    gear: settings.cobGear,
  });

  const bucketKey = settings.gexGear.dte === 'follow' ? 'all' : settings.gexGear.dte;
  const bucket = data.buckets?.[bucketKey] ?? null;
  const { gex, zg } = composeGex(bucket, settings.gexGear);

  const lqm = composeStackPull({
    markers: data.markers,
    gear: settings.stackPullGear,
    tickSize,
    nowSec,
  });

  return { kl: kl.lines, gex, zg, cob, lqm, lts: [] };
}
