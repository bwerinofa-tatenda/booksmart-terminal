/**
 * Signal card parsing (§5 P9). One tolerant parser for BOTH the `get_signal`
 * reply and the live SIGNAL_CREATED frame — both carry the `normalize_signal_full`
 * shape (serializers.py:474-491). Absent/wrong-typed fields degrade to the "—"
 * null-state; a signal-card `timestamp` arrives as an ISO string over the real
 * `get_signal` reply (NOT a get_history domain → not auto-coerced) and numeric in
 * mock/live, so it is coerced here (directive (c)).
 */

import { finiteNumber, isArray, isObject, str } from '../../lib/guard';
import type { SignalCard, SignalTarget } from '../../store/signals';

/** Number, or ISO string → epoch SECONDS, or null. */
export function toEpoch(v: unknown): number | null {
  if (typeof v === 'number' && Number.isFinite(v)) return v;
  if (typeof v === 'string') {
    const ms = Date.parse(v);
    if (!Number.isNaN(ms)) return Math.round(ms / 1000);
  }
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
  };
}
