/**
 * Marker info card (MH2, D453) — the hover bubble for a canvas mark.
 *
 * Pure presentation. It reads no store and holds no React state: the component
 * renders an empty positioned host once, and `writeMarkerCard` fills it
 * imperatively, the same split as the OHLC readout's `setOhlcSink` (the perf
 * gate — zero React re-renders on the hot path). MH4 owns the sink that calls
 * the writer; MH6 owns where the card is put, so `pos` arrives already placed
 * and clamped.
 */

import type { RefObject } from 'react';
import './chart.css';

/** The card's semantic colour. `neutral` is the common case, not a fallback:
 *  96.1% of level reactions are `S5_WATCH`, which has no direction. */
export type CardTone = 'bull' | 'bear' | 'neutral' | 'warn';

/** A run of text in a detail row. A row mixes tones because the cluster card
 *  puts stack, pull and net on one line in three different colours. */
export interface CardSpan {
  text: string;
  tone?: CardTone;
}

export interface MarkerCardContent {
  accent: CardTone;
  label: string;
  rows: readonly (readonly CardSpan[])[];
  time: string;
  /** A fourth line under the time, in `--ink-low`. INVALIDATED (D75) is the
   *  only current user. */
  note?: string;
}

export interface MarkerCardPos {
  x: number;
  y: number;
}

export function MarkerInfoCard({ hostRef }: { hostRef: RefObject<HTMLDivElement | null> }) {
  return <div ref={hostRef} className="mkcard" hidden aria-hidden="true" />;
}

export function writeMarkerCard(
  _host: HTMLDivElement | null,
  _content: MarkerCardContent | null,
  _pos: MarkerCardPos | null,
): void {
  // MH2 stub: the red commit ships this so the tests below fail on BEHAVIOUR
  // rather than on a missing export.
}
