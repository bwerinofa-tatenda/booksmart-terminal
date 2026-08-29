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
  /** A fourth line under the time, in `--ink-low`. INVALIDATED (D75) is the
   *  only current user. */
  note?: string;
  /** A drawn bar with a gate tick, which `rows` cannot carry because it is text.
   *  Bias marks only: the gate is what separates a 0.71 that fired from one that
   *  did not. `value` and `gate` are both 0..1. */
  meter?: { value: number; gate: number; tone: CardTone };
}

export interface MarkerCardPos {
  x: number;
  y: number;
}

export function MarkerInfoCard({ hostRef }: { hostRef: RefObject<HTMLDivElement | null> }) {
  return <div ref={hostRef} className="mkcard" hidden aria-hidden="true" />;
}

/**
 * Fill the card, or clear it. Called on hover, not per frame, so it rebuilds the
 * body rather than diffing it: `replaceChildren` is what makes a second hover
 * REPLACE the first instead of growing the card a row at a time.
 */
export function writeMarkerCard(
  host: HTMLDivElement | null,
  content: MarkerCardContent | null,
  pos: MarkerCardPos | null,
): void {
  if (host === null) return;
  if (content === null || pos === null) {
    host.hidden = true;
    host.replaceChildren();
    return;
  }
  const doc = host.ownerDocument;
  const el = <K extends keyof HTMLElementTagNameMap>(tag: K, cls: string, text?: string) => {
    const node = doc.createElement(tag);
    node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  };

  const body = el('div', 'body');
  body.append(el('div', 'lbl', content.label));
  for (const row of content.rows) {
    const line = el('div', 'row');
    for (const span of row) {
      const s = doc.createElement('span');
      s.textContent = span.text;
      if (span.tone !== undefined) s.dataset.tone = span.tone;
      line.append(s);
    }
    body.append(line);
  }
  if (content.time !== undefined) body.append(el('div', 't', content.time));
  if (content.note !== undefined) body.append(el('div', 'note', content.note));

  host.dataset.tone = content.accent;
  host.style.left = `${pos.x}px`;
  host.style.top = `${pos.y}px`;
  host.replaceChildren(el('i', 'bar'), body);
  host.hidden = false;
}
