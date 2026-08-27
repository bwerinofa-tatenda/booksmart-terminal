/** Step 3.3b stub. Deliberately wrong: the red state belongs in git history. */

import type { RingSlot } from './ring';

export type Treatment = 'normal' | 'unconfirmed' | 'scar' | 'empty';

export interface ColumnGl {
  readonly TEXTURE_2D: number;
  readonly RG_INTEGER: number;
  readonly UNSIGNED_SHORT: number;
  texSubImage2D(
    target: number,
    level: number,
    xoffset: number,
    yoffset: number,
    width: number,
    height: number,
    format: number,
    type: number,
    pixels: ArrayBufferView | null,
  ): void;
}

export function writeColumn(
  gl: ColumnGl,
  slotIndex: number,
  slot: RingSlot | null,
  scratch: Uint16Array,
): Treatment {
  void gl;
  void slotIndex;
  void slot;
  void scratch;
  return 'normal';
}
