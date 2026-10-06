/**
 * Specialist-cycle domain model + pure helpers (§5W2 P12).
 *
 * The three P12-0 `get_history` domains (`specialist_findings` / `fusion_panels` /
 * `staging_market_briefs`) are hydrated as RAW rows, coerced ISO→epoch via
 * `lib/historyRow` (the `generated_at` cursor), then folded into per-cycle objects
 * here. Everything in this module is PURE + defensive: every field goes through the
 * `lib/guard` seam (absent/wrong-type → null, never a throw), the `flow_vote` JSON is
 * parsed behind a try/catch (malformed → null), and the directive bias is a
 * best-effort extraction (unparseable → null = an "unknown" DIRECTIVE cell).
 *
 * Grouping: by `cycle_id`, falling back to `panel_id` when `cycle_id` is null (the
 * columns are nullable — plan §5W2 P12). The three domains share a cycle's key, so
 * one cycle carries its findings + fusion panel + brief.
 */

import { bool, finiteNumber, isArray, isObject, str } from '../../../lib/guard';
import { AXIS_R_VERDICTS, type AxisRVerdict } from '../../../types/events';

export type Bias = 'LONG' | 'SHORT' | 'NEUTRAL';

/** The collinear FLOW fold (two readings → one fused vote). */
const FLOW_LEG_KEYS = ['svi', 'cumulative_delta'] as const;

/**
 * The four non-flow specialist cards (specialist key → display label). Three of
 * them are votable dimensions; `volume_profile` is not one since A4 (it is not in
 * `fusion._DIM_OF_KEY`), but it still produces a finding and still gets a card,
 * because the map it draws is what the votable rows are read against.
 */
export const DIMENSION_CARDS = [
  { key: 'liquidity', label: 'BOOK-LIQUIDITY' },
  { key: 'volume_profile', label: 'VOLUME-PROFILE' },
  { key: 'large_trades', label: 'LARGE-PRINTS' },
  { key: 'options', label: 'OPTIONS/GAMMA' },
] as const;

/** Timeline rows: the five fused specialist reads, then FUSION + DIRECTIVE. */
export const TIMELINE_DIMENSION_ROWS = [
  { label: 'FLOW', kind: 'flow' as const },
  { label: 'LIQ', kind: 'finding' as const, key: 'liquidity' },
  { label: 'VP', kind: 'finding' as const, key: 'volume_profile' },
  { label: 'PRINTS', kind: 'finding' as const, key: 'large_trades' },
  { label: 'OPTIONS', kind: 'finding' as const, key: 'options' },
];

// A DEFER meaning "no rule is written" rather than "the input failed", so it takes
// neither the alarm badge nor the hatch. F8b implements the rule and stops the
// classifier emitting this, which retires the state with no edit here.
const NOT_BUILT_CLASS = 'developing_va_unimplemented';

export function isNotBuilt(finding: SpecialistFinding | undefined): boolean {
  return finding?.failureClass === NOT_BUILT_CLASS;
}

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
}

export interface FlowVote {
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

export interface CycleBrief {
  key: string;
  cycleId: string | null;
  panelId: string | null;
  generatedAt: number | null;
  session: string | null;
  dimensionsAligned: number | null;
  codeDimensionsAligned: number | null;
  directiveOk: boolean | null;
  directiveRepaired: boolean | null;
  /** Parsed from the brief's `<brief_directive>` bias line; null when unparseable. */
  directiveBias: Bias | null;
}

/**
 * Plan-3 mech-directive diff for a cycle (P12-1). The mechanical synthesizer's
 * `bias`, the brain-diff `brainBias` it was diffed against, and the `matchBias`
 * flag (null when there was no brain reference — mech mode / a mech_shadow
 * reference miss). `briefMode` disambiguates which mode the row was written under.
 */
export interface CycleMech {
  key: string;
  cycleId: string | null;
  panelId: string | null;
  generatedAt: number | null;
  briefMode: string | null;
  bias: string | null;
  brainBias: string | null;
  matchBias: boolean | null;
}

export interface SpecialistCycle {
  key: string;
  cycleId: string | null;
  panelId: string | null;
  generatedAt: number | null;
  findings: Map<string, SpecialistFinding>;
  fusion: FusionPanel | null;
  brief: CycleBrief | null;
  /** The mech directive for this cycle, or null (llm-mode cycles have no mech row). */
  mech: CycleMech | null;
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

const DIRECTIVE_BLOCK_RE = /<brief_directive>([\s\S]*?)<\/brief_directive>/i;
const BIAS_LINE_RE = /^\s*bias\s*:\s*(LONG|SHORT|NEUTRAL)\s*$/im;

/**
 * Best-effort directive bias from a canonical brief's `<brief_directive>` block —
 * mirrors `signals/bias_tracker.parse_brief_directive` (the code-owned producer):
 * a `bias: LONG|SHORT|NEUTRAL` scalar inside the block. Tolerant of case /
 * whitespace; no block, no bias line, or anything odd → null (unknown cell). Never
 * throws.
 */
export function parseDirectiveBias(content: unknown): Bias | null {
  if (typeof content !== 'string' || content === '') return null;
  try {
    const block = DIRECTIVE_BLOCK_RE.exec(content);
    if (block === null) return null;
    const m = BIAS_LINE_RE.exec(block[1]);
    if (m === null) return null;
    const b = m[1].toUpperCase();
    return b === 'LONG' || b === 'SHORT' || b === 'NEUTRAL' ? b : null;
  } catch {
    return null;
  }
}

export function normalizeMech(row: Record<string, unknown>): CycleMech {
  const cycleId = str(row.cycle_id);
  const panelId = str(row.panel_id);
  return {
    key: groupKey(cycleId, panelId),
    cycleId,
    panelId,
    generatedAt: finiteNumber(row.generated_at),
    briefMode: str(row.brief_mode),
    bias: str(row.bias),
    brainBias: str(row.brain_bias),
    matchBias: bool(row.match_bias),
  };
}

export function normalizeBrief(row: Record<string, unknown>): CycleBrief {
  const cycleId = str(row.cycle_id);
  const panelId = str(row.panel_id);
  return {
    key: groupKey(cycleId, panelId),
    cycleId,
    panelId,
    generatedAt: finiteNumber(row.generated_at),
    session: str(row.session),
    dimensionsAligned: finiteNumber(row.dimensions_aligned),
    codeDimensionsAligned: finiteNumber(row.code_dimensions_aligned),
    directiveOk: bool(row.directive_ok),
    directiveRepaired: bool(row.directive_repaired),
    directiveBias: parseDirectiveBias(row.content),
  };
}

/**
 * Fold findings + fusion panels + briefs into per-cycle objects, keyed by
 * `cycle_id` (fallback `panel_id`). Returns cycles ASCENDING by `generatedAt`
 * (newest last — the timeline draws newest-right, Panel Now defaults to the last).
 * Rows with no usable key (both cycle_id and panel_id null) are dropped.
 */
export function buildCycles(
  findings: readonly SpecialistFinding[],
  fusions: readonly FusionPanel[],
  briefs: readonly CycleBrief[],
  mechs: readonly CycleMech[] = [],
): SpecialistCycle[] {
  const byKey = new Map<string, SpecialistCycle>();

  const ensure = (key: string, cycleId: string | null, panelId: string | null): SpecialistCycle | null => {
    if (key === '') return null;
    let cyc = byKey.get(key);
    if (cyc === undefined) {
      cyc = { key, cycleId, panelId, generatedAt: null, findings: new Map(), fusion: null, brief: null, mech: null };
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
  for (const brief of briefs) {
    const cyc = ensure(brief.key, brief.cycleId, brief.panelId);
    if (cyc === null) continue;
    cyc.brief = brief;
  }
  for (const mech of mechs) {
    const cyc = ensure(mech.key, mech.cycleId, mech.panelId);
    if (cyc === null) continue;
    cyc.mech = mech;
  }

  const cycles = [...byKey.values()];
  for (const cyc of cycles) {
    // Prefer the fusion/brief cycle timestamp; else the newest finding's.
    const candidates = [
      cyc.fusion?.generatedAt ?? null,
      cyc.brief?.generatedAt ?? null,
      cyc.mech?.generatedAt ?? null,
      ...[...cyc.findings.values()].map((f) => f.generatedAt),
    ].filter((v): v is number => v !== null);
    cyc.generatedAt = candidates.length > 0 ? Math.max(...candidates) : null;
  }
  cycles.sort((a, b) => (a.generatedAt ?? 0) - (b.generatedAt ?? 0));
  return cycles;
}

export interface HealthRow {
  specialistKey: string;
  total: number;
  degradedCount: number;
  degradePct: number | null; // 0..100, null when total 0
  avgLatencyMs: number | null;
  maxRetryCount: number | null;
  provider: string | null;
  model: string | null;
}

/**
 * Per-specialist aggregates over the fetched findings (CLIENT-side; the caller windows
 * to the last 24 CYCLES — NOT a 24h span): degrade %,
 * average latency, max retry, and the latest provider/model tag. Rows come back in
 * the canonical FLOW-then-dimension key order.
 */
export function aggregateHealth(findings: readonly SpecialistFinding[]): HealthRow[] {
  const order: string[] = [...FLOW_LEG_KEYS, ...DIMENSION_CARDS.map((d) => d.key)];
  const byKey = new Map<string, SpecialistFinding[]>();
  for (const f of findings) {
    if (f.specialistKey === '') continue;
    const list = byKey.get(f.specialistKey) ?? [];
    list.push(f);
    byKey.set(f.specialistKey, list);
  }
  const keys = [...order.filter((k) => byKey.has(k)), ...[...byKey.keys()].filter((k) => !order.includes(k))];
  return keys.map((specialistKey) => {
    const list = byKey.get(specialistKey) ?? [];
    const total = list.length;
    const degradedCount = list.filter((f) => f.degraded).length;
    const latencies = list.map((f) => f.latencyMs).filter((v): v is number => v !== null);
    const retries = list.map((f) => f.retryCount).filter((v): v is number => v !== null);
    // Latest (highest generatedAt) row's provider/model tag.
    const latest = [...list].sort((a, b) => (b.generatedAt ?? 0) - (a.generatedAt ?? 0))[0];
    return {
      specialistKey,
      total,
      degradedCount,
      degradePct: total > 0 ? (degradedCount / total) * 100 : null,
      avgLatencyMs: latencies.length > 0 ? latencies.reduce((s, v) => s + v, 0) / latencies.length : null,
      maxRetryCount: retries.length > 0 ? Math.max(...retries) : null,
      provider: latest?.provider ?? null,
      model: latest?.model ?? null,
    };
  });
}

// ── display helpers (bias glyph + semantic variant) ──────────────────────────

export type BiasVariant = 'bull' | 'bear' | 'neut';

/** ▲ long / ▼ short / ● neutral-or-unknown. */
export function biasGlyph(bias: string | null | undefined): string {
  if (bias === 'LONG') return '▲';
  if (bias === 'SHORT') return '▼';
  return '●';
}

export function biasVariant(bias: string | null | undefined): BiasVariant {
  if (bias === 'LONG') return 'bull';
  if (bias === 'SHORT') return 'bear';
  return 'neut';
}
