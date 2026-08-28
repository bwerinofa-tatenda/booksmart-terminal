/**
 * Signal card parsing (§5 P9). One tolerant parser for BOTH the `get_signal`
 * reply and the live SIGNAL_CREATED frame — both carry the `normalize_signal_full`
 * shape (serializers.py:474-491). Absent/wrong-typed fields degrade to the "—"
 * null-state; a signal-card `timestamp` arrives as an ISO string over the real
 * `get_signal` reply (NOT a get_history domain → not auto-coerced) and numeric in
 * mock/live, so it is coerced here (directive (c)).
 */

import { finiteNumber, isArray, isObject, str } from '../../lib/guard';
import { isoToEpochSeconds } from '../../services/ws/protocol';
import type { SignalCard, SignalTarget } from '../../store/signals';

/**
 * Number, or ISO string → epoch SECONDS, or null. The `get_signal` reply's `timestamp`
 * is a tz-LESS ISO UTC string (the serializer strips `+00:00`) and, unlike a live frame,
 * is NOT run through `normalizeFrame` (it rides nested in the REPLY `data`), so the
 * UTC-assumption is applied HERE — shared with `normalizeEpoch` so both signal paths
 * (reply + live SIGNAL_CREATED) parse the tz-less UTC epoch identically.
 */
export function toEpoch(v: unknown): number | null {
  if (typeof v === 'number' && Number.isFinite(v)) return v;
  if (typeof v === 'string') return isoToEpochSeconds(v);
  return null;
}

/** confidence ("conviction") is a tier string ("HIGH") or a 0..1 number. */
function parseConfidence(v: unknown): string | number | null {
  if (typeof v === 'number' && Number.isFinite(v)) return v;
  if (typeof v === 'string') return v;
  return null;
}

function parseTargets(v: unknown): SignalTarget[] {
  if (!isArray(v)) return [];
  const out: SignalTarget[] = [];
  for (const raw of v) {
    if (!isObject(raw)) continue;
    out.push({ label: str(raw.label) ?? '', price: finiteNumber(raw.price), hit: raw.hit === true });
  }
  return out;
}

export function parseSignalCard(raw: unknown): SignalCard | null {
  if (!isObject(raw)) return null;
  const sid = raw.signal_id;
  if (sid === undefined || sid === null) return null;
  return {
    signalId: String(sid),
    instrument: str(raw.instrument) ?? '',
    signalType: str(raw.signal_type) ?? '',
    confidence: parseConfidence(raw.confidence),
    timestamp: toEpoch(raw.timestamp),
    entryPrice: finiteNumber(raw.entry_price),
    targets: parseTargets(raw.targets),
    stopLoss: finiteNumber(raw.stop_loss),
    status: str(raw.status) ?? 'ACTIVE',
    biasReasoning: str(raw.bias_reasoning) ?? '',
    aiProvider: str(raw.ai_provider) ?? '',
    aiModel: str(raw.ai_model) ?? '',
    // P13: the emission-decision passthrough keys ride the wire ONLY on Plan-1 signals
    // (`normalize_signal_full` omits absent keys). Keep the decision RAW (parsed at render);
    // `hasEmissionDecision` reflects the KEY's presence so a pre-Plan-1 signal renders no
    // Decision section (byte-identical vs the P9 fixtures).
    hasEmissionDecision: 'emission_decision' in raw,
    emissionDecision: raw.emission_decision,
    declaredConfidence: str(raw.declared_confidence),
    // P15: the Plan-4 placement telemetry passthrough (same `normalize_signal_full` rule —
    // omitted when absent). Kept RAW; parsed at render behind `parsePlacementPath` (absent →
    // no Placement section → byte-identical vs the P9 fixtures).
    placementPath: raw.placement_path,
    // P7: an emission. `=== true` rather than key presence, because this one routes a card
    // to a different surface and a falsy value must not do that.
    episodeEmission: raw.episode_emission === true,
    episodeType: str(raw.episode_type),
    confirmingAt: toEpoch(raw.confirming_at),
    levelPrice: finiteNumber(raw.level_price),
    conviction: finiteNumber(raw.conviction),
    convictionThreshold: finiteNumber(raw.conviction_threshold),
  };
}
