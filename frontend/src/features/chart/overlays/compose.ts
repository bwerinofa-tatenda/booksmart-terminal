/**
 * LevelsData composition orchestrator (§5 P4b). Assembles the pre-price overlay
 * slice the engine renders in its single pass (key levels, COB blocks, GEX walls +
 * zero-γ, stack/pull markers) from the live overlay data + the per-product gears.
 * `lts` is left empty — large trades draw via the registered D10 overlay
 * (`largeTrades.ts`), not the static path. Master toggles gate rendering via the
 * engine's `OverlayFlags`, so the full set is always composed here.
 */

import type { LevelLine, LevelsData, VpBandSpec } from '../engine/types';
import type { ProductOverlaySettings } from '../../../store/overlaySettings';
import { currentSessionAnchor, tradingDayStartEpoch } from '../../../products/tradingDay';
import { composeCob } from './cob';
import { composeGex } from './gex';
import { composeKeyLevels } from './keyLevels';
import { composeStackPull } from './stackPull';
import type { OverlayLiveData, VpLive } from './data';

export interface ComposeInput {
  data: OverlayLiveData;
  settings: ProductOverlaySettings;
  tickSize: number;
  lastPrice: number | null;
  nowSec: number;
  /** Resolved volume profile (round-3 FIX 4): the SESSION `data.vp` OR the client-side
   *  lookback profile. Omit → SESSION (`data.vp`), byte-identical to today. */
  vp?: VpLive | null;
  /** APPROX/PARTIAL marker appended to the VP labels when the profile is client-computed. */
  vpMarker?: string | null;
  /** Measured-window start (epoch s) of a client-computed `vp` — the POC/VAH/VAL/
   *  extremes line anchor. Absent/null (SESSION profile) → the 18:00 ET session open. */
  vpWindowStart?: number | null;
  /** Pre-built per-session HISTORY segments (event-driven + memoized by the caller
   *  in useOverlayData; empty/absent when the gear is OFF). */
  historyLines?: readonly LevelLine[] | null;
}

export function composeLevels(input: ComposeInput): LevelsData {
  const { data, settings, tickSize, lastPrice, nowSec } = input;
  const vp = input.vp !== undefined ? input.vp : data.vp;
  // Line-extent anchors (operator 2026-07-19): the house 18:00 ET session open for
  // session-scoped lines + the GEX walls/zero-γ; `dayBoundary` (21:00 UTC) stays the
  // PDH/PDL developing-row FILTER exactly as before.
  const sessionOpenEpoch = currentSessionAnchor(nowSec * 1000).openEpoch;

  const kl = composeKeyLevels({
    vp,
    vpMarker: input.vpMarker ?? null,
    vpWindowStart: input.vpWindowStart ?? null,
    keyLevels: [...data.keyLevels.values()],
    firstSeen: data.keyLevelsFirstSeen,
    samples: data.keyLevelsSamples,
    dailyRows: data.dailyRows,
    naked: data.naked,
    cobBlocks: data.cobBlocks,
    anchorPrice: lastPrice,
    tickSize,
    epsilonTicks: settings.cobGear.dedupEpsilonTicks,
    dayBoundary: tradingDayStartEpoch(nowSec * 1000),
    sessionOpenEpoch,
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
  const { gex, zg } = composeGex(bucket, settings.gexGear, sessionOpenEpoch);

  const lqm = composeStackPull({
    markers: data.markers,
    gear: settings.stackPullGear,
    nowSec,
  });

  const hist = input.historyLines && input.historyLines.length > 0 ? [...input.historyLines] : undefined;
  return {
    kl: kl.lines,
    ...(hist ? { hist } : {}),
    gex,
    zg,
    cob,
    lqm,
    lqmMinSize: settings.stackPullGear.minSize ?? 0,
    lqmMaxMarks: settings.stackPullGear.maxMarks,
    lts: [],
    vpBand: composeVpBand(vp, data.vpBinWidth, settings.keyLevelsGear, input.vpMarker ?? null),
  };
}

/**
 * The VP/DP band spec, or null when the band must not be drawn (V6).
 *
 * **Null, never an empty spec.** The gutter redesign's GD2 reads `vpBand !== null` to
 * decide its 379 px layout, so an empty-but-present spec would hand it a wide gutter
 * with nothing drawn inside it.
 *
 * It follows the RESOLVED `vp` rather than `data.vp`, so a non-SESSION lookback draws
 * the bars for the same window its POC/VAH/VAL lines describe.
 */
function composeVpBand(
  vp: VpLive | null,
  binSize: number | null,
  gear: ProductOverlaySettings['keyLevelsGear'],
  mark: string | null,
): VpBandSpec | null {
  if (!(gear.vpProfileBand ?? true)) return null;
  if (vp === null || vp.bins.length === 0) return null;
  // Without a bin width a row has no price extent, so there is no height to draw.
  if (binSize === null || !(binSize > 0)) return null;
  return {
    bins: vp.bins,
    binSize,
    poc: vp.poc,
    vah: vp.vah,
    val: vp.val,
    grey: gear.vpGrey ?? false,
    deltaGrey: gear.vpDeltaGrey ?? false,
    mark,
  };
}
