import { beforeEach, describe, expect, it } from 'vitest';
import { useVpFallbackStore } from './vpFallback';

beforeEach(() => {
  useVpFallbackStore.getState().reset();
});

describe('vpFallback.observe (D265)', () => {
  it('records the fallback per product, with no leakage between products', () => {
    const { observe } = useVpFallbackStore.getState();
    observe('es', true);
    observe('gc', false);
    expect(useVpFallbackStore.getState().byProduct.es).toBe(true);
    expect(useVpFallbackStore.getState().byProduct.gc).toBe(false);
    expect(useVpFallbackStore.getState().byProduct.nq).toBeUndefined();
  });

  it('clears when the window fills, so the notice does not outlive the fact', () => {
    // The whole point of not persisting this: a lookback that was empty at 03:00 has bars
    // by 09:30, and a notice still on screen then is worse than no notice at all.
    const { observe } = useVpFallbackStore.getState();
    observe('es', true);
    observe('es', false);
    expect(useVpFallbackStore.getState().byProduct.es).toBe(false);
  });

  it('re-observing the SAME state leaves the state object identical (no re-render)', () => {
    // `resolveVp` runs on every composition, which is every frame that moves the pane, so
    // this call is on the same hot path `overlayFloors.observe` is and takes the same rule:
    // never allocate except on a genuine change. zustand compares with `Object.is` before
    // merging, so an identical object fires no listener.
    const { observe } = useVpFallbackStore.getState();
    observe('es', true);
    const before = useVpFallbackStore.getState();
    observe('es', true);
    expect(useVpFallbackStore.getState()).toBe(before);
  });
});
