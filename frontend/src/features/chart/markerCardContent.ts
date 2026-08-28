/**
 * MH3, D453 - one drawn mark to the card that describes it.
 *
 * Pure: a `MarkHit` and the product's `decimals` in, a `MarkerCardContent` out. It runs
 * ONCE per hover rather than per drawn mark per frame, which is why `MarkHit` carries the
 * wire row by reference instead of resolved text (`engine/types.ts:238-241`).
 */

import type { MarkHit } from './engine/types';
import type { MarkerCardContent } from './MarkerInfoCard';

export function markerCardContent(hit: MarkHit, decimals: number): MarkerCardContent {
  // MH3 stub: deliberately wrong for every arm, so the red commit fails on BEHAVIOUR.
  void hit;
  void decimals;
  return { accent: 'neutral', label: '', rows: [], time: '' };
}
