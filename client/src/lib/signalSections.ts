// buildSignalSections — derive the telegram-style ordered sections for a
// signal from the canonical SignalModel.
//
// The tests assert section PRESENCE / ORDER / CONTENT, NOT byte-parity with the
// backend telegram formatter, so this stays intentionally simple and stable.
//
// Order:
//   1. header   — "SIGNAL {id} - {type} {instrument}" (or "LOW SIGNAL …" when
//                 confidence is LOW)
//   2. confidence (only when present)
//   3. killzone (only when present) — NO n-of-total (the live event has no total)
//   4. time
//   5. lowWarning — exploratory caveat, ONLY when confidence is LOW
//   6. prices   — Entry / Stop / T1..Tn table with hit flags
//   7. reasoning (bias_reasoning; only when present)
//   8. status   — ONLY when status !== "ACTIVE"

import type { SignalModel } from '@/types/events';

export type SignalSectionKind =
  | 'header'
  | 'confidence'
  | 'killzone'
  | 'time'
  | 'lowWarning'
  | 'prices'
  | 'reasoning'
  | 'status';

export interface SignalPriceRow {
  label: string;
  price: number | null;
  /** A target is `hit`; entry/stop rows leave this undefined. */
  hit?: boolean;
}

export interface SignalSection {
  kind: SignalSectionKind;
  /** Short heading for the block ("Confidence", "Time", …). */
  title: string;
  /** Plain-text body for non-table sections. */
  text?: string;
  /** Price rows for the `prices` section only. */
  rows?: SignalPriceRow[];
}

function isLow(confidence: string | null | undefined): boolean {
  return typeof confidence === 'string' && confidence.trim().toUpperCase() === 'LOW';
}

export function formatPrice(price: number | null | undefined): string {
  if (price == null || !Number.isFinite(price)) return '—';
  return price.toLocaleString(undefined, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

export function buildSignalSections(signal: SignalModel): SignalSection[] {
  const sections: SignalSection[] = [];
  const low = isLow(signal.confidence);

  // 1. Header
  const headerPrefix = low ? 'LOW SIGNAL' : 'SIGNAL';
  sections.push({
    kind: 'header',
    title: 'Header',
    text: `${headerPrefix} ${signal.signal_id} - ${signal.signal_type} ${signal.instrument}`,
  });

  // 2. Confidence
  if (signal.confidence && signal.confidence.trim() !== '') {
    sections.push({
      kind: 'confidence',
      title: 'Confidence',
      text: signal.confidence.trim().toUpperCase(),
    });
  }

  // 3. Killzone (no n-of-total in v1)
  if (signal.killzone && signal.killzone.trim() !== '') {
    sections.push({
      kind: 'killzone',
      title: 'Killzone',
      text: signal.killzone,
    });
  }

  // 4. Time
  sections.push({
    kind: 'time',
    title: 'Time',
    text: signal.timestamp,
  });

  // 5. LOW exploratory warning
  if (low) {
    sections.push({
      kind: 'lowWarning',
      title: 'Note',
      text: 'Exploratory LOW-tier signal — single-dimension trigger, reduced conviction.',
    });
  }

  // 6. Prices (Entry / Stop / targets)
  const rows: SignalPriceRow[] = [
    { label: 'Entry', price: signal.entry_price },
    { label: 'Stop', price: signal.stop_loss },
    ...signal.targets.map((t) => ({ label: t.label, price: t.price, hit: t.hit })),
  ];
  sections.push({ kind: 'prices', title: 'Levels', rows });

  // 7. Reasoning
  if (signal.bias_reasoning && signal.bias_reasoning.trim() !== '') {
    sections.push({
      kind: 'reasoning',
      title: 'Reasoning',
      text: signal.bias_reasoning,
    });
  }

  // 8. Status (only when not ACTIVE)
  if (signal.status !== 'ACTIVE') {
    sections.push({
      kind: 'status',
      title: 'Status',
      text: signal.status,
    });
  }

  return sections;
}
