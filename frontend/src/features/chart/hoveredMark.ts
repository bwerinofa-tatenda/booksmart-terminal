/**
 * The bias mark the pointer is over, by its group lead's `code`, or null.
 *
 * A plain module ref rather than a store or a second hover subscriber. The draw pass reads
 * it inside a frame and the hover writer sets it outside one, so a subscription would only
 * add a render to a value the next frame re-reads anyway, and the engine's hover sink holds
 * exactly one subscriber which is already taken.
 */
let hovered: string | null = null;

export const getHoveredMark = (): string | null => hovered;

/**
 * Set it, and report whether it actually moved.
 *
 * The boolean is the guard, and it lives here rather than at the call site because since
 * `c309b621` a draw re-resolves a shown card at its end. Hover to here to `redraw()` to
 * draw to `resolveMarkerHover` to `show` arrives back here on the second pass, and the
 * only thing that stops it is this comparison returning false.
 */
export function setHoveredMark(code: string | null): boolean {
  if (code === hovered) return false;
  hovered = code;
  return true;
}
