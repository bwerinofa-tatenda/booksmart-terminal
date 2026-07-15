/**
 * Session-shading gear adapter (§5 P4b "Sessions {per-session checkboxes}"). The
 * per-session gear (keyed by the HELLO session names) maps 1:1 to the engine's
 * `setSessionEnabled` gate, which the P4a session-shading pass consults — a
 * disabled session shades/labels nothing. No separate canvas: the engine draws
 * the bands in its single pre-price pass.
 */

import type { SessionsGear } from '../../../store/overlaySettings';

/** HELLO session name → popover label (NEW_YORK renders as "NY", per the pin). */
export const SESSION_LABELS: Record<keyof SessionsGear, string> = {
  SYDNEY: 'SYDNEY',
  ASIA: 'ASIA',
  LONDON: 'LONDON',
  NEW_YORK: 'NY',
};

export const SESSION_ORDER: readonly (keyof SessionsGear)[] = ['SYDNEY', 'ASIA', 'LONDON', 'NEW_YORK'];

/** Per-session enable map for `ChartController.setSessionEnabled` (HELLO names). */
export function toSessionEnabledMap(gear: SessionsGear): Record<string, boolean> {
  return {
    SYDNEY: gear.SYDNEY,
    ASIA: gear.ASIA,
    LONDON: gear.LONDON,
    NEW_YORK: gear.NEW_YORK,
  };
}
