/**
 * Marker info card (MH2, D453) — the hover bubble for a canvas mark.
 *
 * Pure presentation. It reads no store and holds no React state: the component
 * renders an empty positioned host once, and `writeMarkerCard` fills it
 * imperatively, the same split as the OHLC readout's `setOhlcSink` (the perf
 * gate — zero React re-renders on the hot path). MH6b owns the sink that calls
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
  /** Absent on the price-anchored bands (MH7): a level is a price that persists rather
   *  than a thing that happened, so it has no moment to print. */
  time?: string;
}

export interface MarkerCardPos {
  x: number;
  y: number;
}

export function MarkerInfoCard({ hostRef }: { hostRef: RefObject<HTMLDivElement | null> }) {
  return <div ref={hostRef} className="mkcard" hidden aria-hidden="true" />;
}
