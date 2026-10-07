/**
 * Specialist-cycle domain model + pure helpers (§5W2 P12).
 *
 * The two `get_history` domains (`specialist_findings` / `fusion_panels`) are
 * hydrated as RAW rows, coerced ISO→epoch via `lib/historyRow` (the
 * `generated_at` cursor), then folded into per-cycle objects here. Everything in
 * this module is PURE + defensive: every field goes through the `lib/guard` seam
 * (absent/wrong-type → null, never a throw), and the `flow_vote` JSON is parsed
 * behind a try/catch (malformed → null).
 *
 * Grouping: by `cycle_id`, falling back to `panel_id` when `cycle_id` is null (the
 * columns are nullable — plan §5W2 P12). The two domains share a cycle's key, so
 * one cycle carries its findings + fusion row.
 */

import { bool, finiteNumber, isArray, isObject, str } from '../../../lib/guard';
import { AXIS_R_VERDICTS, type AxisRVerdict } from '../../../types/events';

/** One timeframe's delta cell, as stored with the run that produced it. */
export interface DeltaCell {
  tf: string;
  delta: number | null;
  points: number | null;
  verdict: AxisRVerdict | null;
  belowFloor: boolean;
}

/** The `cumulative_delta` row's `cells`: its timeframes and the session totals. */
export interface DeltaCells {
  timeframes: DeltaCell[];
  sessionDelta: number | null;
  sessionPoints: number | null;
}

/** One timeframe's candle cell, as stored with the run that produced it. */
export interface CandleCell {
  tf: string;
  state: string | null;
  flow: 'FLOW_WITH' | 'FLOW_AGAINST' | 'FLOW_FLAT' | null;
  lean: 'UP' | 'DOWN' | 'NONE' | null;
}

/** The `candles` row's `cells`. */
export interface CandleCells {
  timeframes: CandleCell[];
}

/** One window of the large-print study, as stored with the run that produced it. */
export interface PrintWindow {
  name: string;
  buyCount: number | null;
  sellCount: number | null;
  buyVolume: number | null;
  sellVolume: number | null;
  netVolume: number | null;
  buyAvgPrice: number | null;
  sellAvgPrice: number | null;
  largest: { side: 'BUY' | 'SELL'; volume: number | null; price: number | null } | null;
}

/** The `large_trades` row's `cells`: its windows and the name of the one that decided. */
export interface PrintCells {
  windows: PrintWindow[];
  deciding: string | null;
}

export interface SpecialistFinding {
  key: string; // group key (cycle_id ?? panel_id ?? '')
  cycleId: string | null;
  panelId: string | null;
  generatedAt: number | null; // epoch seconds
  specialistKey: string;
  bias: string | null;
  state: string | null;
  trajectory: string | null;
  confidence: number | null;
  oneLine: string | null;
  primaryLevel: number | null;
  primaryLevelRole: string | null;
  degraded: boolean;
  failureClass: string | null;
  retryCount: number | null;
  latencyMs: number | null;
  provider: string | null;
  model: string | null;
  /** On a `cumulative_delta` row only; null everywhere else. */
  deltaCells: DeltaCells | null;
  /** On a `candles` row only; null everywhere else. */
  candleCells: CandleCells | null;
  /** On a `large_trades` row only; null everywhere else. */
  printCells: PrintCells | null;
}

interface FlowVote {
  direction: string | null;
  vote: number | null;
  agreement: string | null;
  quality: string | null;
}

export interface FusionPanel {
  key: string;
  cycleId: string | null;
  panelId: string | null;
  generatedAt: number | null;
  alignmentScore: number | null;
  dimensionsAligned: number | null;
  longAlignmentScore: number | null;
  shortAlignmentScore: number | null;
  dominantSide: string | null;
  sharedLevelWeight: number | null;
  flowVote: FlowVote | null;
  cycleMode: string | null;
  cycleComplete: boolean | null;
}

export interface SpecialistCycle {
  key: string;
  cycleId: string | null;
  panelId: string | null;
  generatedAt: number | null;
  findings: Map<string, SpecialistFinding>;
  fusion: FusionPanel | null;
}

/** Group key: cycle_id when present, else panel_id, else '' (skipped upstream). */
function groupKey(cycleId: string | null, panelId: string | null): string {
  return cycleId ?? panelId ?? '';
}

const AXIS_R_SET: ReadonlySet<string> = new Set(AXIS_R_VERDICTS);

function axisRVerdict(v: unknown): AxisRVerdict | null {
  const word = str(v);
  if (word === null || !AXIS_R_SET.has(word)) return null;
  return AXIS_R_VERDICTS.find((w) => w === word) ?? null;
}

function flowWord(v: unknown): CandleCell['flow'] {
  const word = str(v);
  return word === 'FLOW_WITH' || word === 'FLOW_AGAINST' || word === 'FLOW_FLAT' ? word : null;
}

function leanWord(v: unknown): CandleCell['lean'] {
  const word = str(v);
  return word === 'UP' || word === 'DOWN' || word === 'NONE' ? word : null;
}

/** A stored `timeframes` entry: an object with a text `tf`, or dropped. */
function isTimeframeEntry(v: unknown): v is Record<string, unknown> {
  return isObject(v) && str(v.tf) !== null;
}

/** The stored `cells` of a row that carries timeframes, with the malformed entries dropped. */
function cellsPayload(raw: unknown): { timeframes: Record<string, unknown>[]; sessionDelta: number | null; sessionPoints: number | null } | null {
  if (!isObject(raw) || !isArray(raw.timeframes)) return null;
  return {
    timeframes: raw.timeframes.filter(isTimeframeEntry),
    sessionDelta: finiteNumber(raw.session_delta),
    sessionPoints: finiteNumber(raw.session_points),
  };
}

function deltaCellOf(entry: Record<string, unknown>): DeltaCell {
  return {
    tf: str(entry.tf) ?? '',
    delta: finiteNumber(entry.delta),
    points: finiteNumber(entry.points),
    verdict: axisRVerdict(entry.verdict),
    belowFloor: bool(entry.below_floor) ?? false,
  };
}

function candleCellOf(entry: Record<string, unknown>): CandleCell {
  return {
    tf: str(entry.tf) ?? '',
    state: str(entry.state),
    flow: flowWord(entry.flow),
    lean: leanWord(entry.lean),
  };
}

function largestOf(raw: unknown): PrintWindow['largest'] {
  if (!isObject(raw)) return null;
  const side = str(raw.side);
  if (side !== 'BUY' && side !== 'SELL') return null;
  return { side, volume: finiteNumber(raw.volume), price: finiteNumber(raw.price) };
}

/** The stored `cells` of a `large_trades` row, with the windows that carry no name dropped. */
function printCellsOf(raw: unknown): PrintCells | null {
  if (!isObject(raw) || !isArray(raw.windows)) return null;
  const windows: PrintWindow[] = [];
  for (const entry of raw.windows) {
    const name = isObject(entry) ? str(entry.name) : null;
    if (!isObject(entry) || name === null) continue;
    windows.push({
      name,
      buyCount: finiteNumber(entry.buy_count),
      sellCount: finiteNumber(entry.sell_count),
      buyVolume: finiteNumber(entry.buy_volume),
      sellVolume: finiteNumber(entry.sell_volume),
      netVolume: finiteNumber(entry.net_volume),
      buyAvgPrice: finiteNumber(entry.buy_avg_price),
      sellAvgPrice: finiteNumber(entry.sell_avg_price),
      largest: largestOf(entry.largest),
    });
  }
  return { windows, deciding: str(raw.deciding) };
}

export function normalizeFinding(row: Record<string, unknown>): SpecialistFinding {
  const cycleId = str(row.cycle_id);
  const panelId = str(row.panel_id);
  const specialistKey = str(row.specialist_key) ?? '';
  const cells = cellsPayload(row.cells);
  return {
    key: groupKey(cycleId, panelId),
    cycleId,
    panelId,
    generatedAt: finiteNumber(row.generated_at),
    specialistKey,
    bias: str(row.bias),
    state: str(row.state),
    trajectory: str(row.trajectory),
    confidence: finiteNumber(row.confidence),
    oneLine: str(row.one_line),
    primaryLevel: finiteNumber(row.primary_level),
    primaryLevelRole: str(row.primary_level_role),
    degraded: bool(row.degraded) ?? false,
    failureClass: str(row.failure_class),
    retryCount: finiteNumber(row.retry_count),
    latencyMs: finiteNumber(row.latency_ms),
    provider: str(row.provider),
    model: str(row.model),
    deltaCells:
      cells !== null && specialistKey === 'cumulative_delta'
        ? {
            timeframes: cells.timeframes.map(deltaCellOf),
            sessionDelta: cells.sessionDelta,
            sessionPoints: cells.sessionPoints,
          }
        : null,
    candleCells:
      cells !== null && specialistKey === 'candles'
        ? { timeframes: cells.timeframes.map(candleCellOf) }
        : null,
    printCells: specialistKey === 'large_trades' ? printCellsOf(row.cells) : null,
  };
}

/**
 * Parse the `flow_vote` payload behind runtime guards (§4.8). Accepts the wire
 * JSON STRING (the real serializer passes the Text column through verbatim) OR an
 * already-parsed object; malformed JSON / wrong-type → null (the super-card renders
 * neutral/degraded, never throws).
 */
export function parseFlowVote(raw: unknown): FlowVote | null {
  if (raw === null || raw === undefined) return null;
  let obj: unknown = raw;
  if (typeof raw === 'string') {
    try {
      obj = JSON.parse(raw);
    } catch {
      return null;
    }
  }
  if (!isObject(obj)) return null;
  return {
    direction: str(obj.direction),
    vote: finiteNumber(obj.vote),
    agreement: str(obj.agreement),
    quality: str(obj.quality),
  };
}

export function normalizeFusion(row: Record<string, unknown>): FusionPanel {
  const cycleId = str(row.cycle_id);
  const panelId = str(row.panel_id);
  return {
    key: groupKey(cycleId, panelId),
    cycleId,
    panelId,
    generatedAt: finiteNumber(row.generated_at),
    alignmentScore: finiteNumber(row.alignment_score),
    dimensionsAligned: finiteNumber(row.dimensions_aligned),
    longAlignmentScore: finiteNumber(row.long_alignment_score),
    shortAlignmentScore: finiteNumber(row.short_alignment_score),
    dominantSide: str(row.dominant_side),
    sharedLevelWeight: finiteNumber(row.shared_level_weight),
    flowVote: parseFlowVote(row.flow_vote),
    cycleMode: str(row.cycle_mode),
    cycleComplete: bool(row.cycle_complete),
  };
}

/**
 * Fold findings + fusion panels into per-cycle objects, keyed by
 * `cycle_id` (fallback `panel_id`). Returns cycles ASCENDING by `generatedAt`
 * (newest last). Rows with no usable key (both cycle_id and panel_id null) are
 * dropped.
 */
export function buildCycles(
  findings: readonly SpecialistFinding[],
  fusions: readonly FusionPanel[],
): SpecialistCycle[] {
  const byKey = new Map<string, SpecialistCycle>();

  const ensure = (key: string, cycleId: string | null, panelId: string | null): SpecialistCycle | null => {
    if (key === '') return null;
    let cyc = byKey.get(key);
    if (cyc === undefined) {
      cyc = { key, cycleId, panelId, generatedAt: null, findings: new Map(), fusion: null };
      byKey.set(key, cyc);
    }
    return cyc;
  };

  for (const f of findings) {
    const cyc = ensure(f.key, f.cycleId, f.panelId);
    if (cyc === null) continue;
    cyc.findings.set(f.specialistKey, f);
  }
  for (const fusion of fusions) {
    const cyc = ensure(fusion.key, fusion.cycleId, fusion.panelId);
    if (cyc === null) continue;
    cyc.fusion = fusion;
  }

  const cycles = [...byKey.values()];
  for (const cyc of cycles) {
    // Prefer the fusion cycle timestamp; else the newest finding's.
    const candidates = [
      cyc.fusion?.generatedAt ?? null,
      ...[...cyc.findings.values()].map((f) => f.generatedAt),
    ].filter((v): v is number => v !== null);
    cyc.generatedAt = candidates.length > 0 ? Math.max(...candidates) : null;
  }
  cycles.sort((a, b) => (a.generatedAt ?? 0) - (b.generatedAt ?? 0));
  return cycles;
}
