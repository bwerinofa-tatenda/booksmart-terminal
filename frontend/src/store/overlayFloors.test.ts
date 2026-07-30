import { beforeEach, describe, expect, it } from 'vitest';
import { isInertFloor, useOverlayFloorsStore } from './overlayFloors';

beforeEach(() => {
  useOverlayFloorsStore.getState().reset();
});

describe('overlayFloors.observe', () => {
  it('records a floor per product, with no leakage between products', () => {
    const { observe } = useOverlayFloorsStore.getState();
    observe('es', 'largeTrades', 100);
    observe('gc', 'largeTrades', 20);
    expect(useOverlayFloorsStore.getState().byProduct.es?.largeTrades).toBe(100);
    expect(useOverlayFloorsStore.getState().byProduct.gc?.largeTrades).toBe(20);
    expect(useOverlayFloorsStore.getState().byProduct.nq).toBeUndefined();
  });

  it('keys the two filters separately on one product', () => {
    const { observe } = useOverlayFloorsStore.getState();
    observe('es', 'largeTrades', 100);
    observe('es', 'cobBlock', 2000);
    expect(useOverlayFloorsStore.getState().byProduct.es).toEqual({ largeTrades: 100, cobBlock: 2000 });
  });

  it('claims no floor from a non-finite value (a mark that carried no threshold)', () => {
    const { observe } = useOverlayFloorsStore.getState();
    observe('es', 'largeTrades', Infinity); // what `finiteNumber(ev.threshold) ?? Infinity` yields
    observe('gc', 'largeTrades', NaN);
    expect(useOverlayFloorsStore.getState().byProduct.es).toBeUndefined();
    expect(useOverlayFloorsStore.getState().byProduct.gc).toBeUndefined();
  });

  it('claims no floor from zero or a negative (nothing to warn about below 0)', () => {
    const { observe } = useOverlayFloorsStore.getState();
    observe('es', 'largeTrades', 0);
    observe('gc', 'largeTrades', -5);
    expect(useOverlayFloorsStore.getState().byProduct.es).toBeUndefined();
    expect(useOverlayFloorsStore.getState().byProduct.gc).toBeUndefined();
  });

  it('re-observing the SAME floor leaves the state object identical (no listener, no re-render)', () => {
    // This is why the call is safe on the overlay parse path — one per large-trade frame.
    const { observe } = useOverlayFloorsStore.getState();
    observe('es', 'largeTrades', 100);
    const before = useOverlayFloorsStore.getState();
    observe('es', 'largeTrades', 100);
    observe('es', 'largeTrades', 100);
    expect(useOverlayFloorsStore.getState()).toBe(before);
    expect(useOverlayFloorsStore.getState().byProduct).toBe(before.byProduct);
  });

  it('a rejected observation also leaves the state object identical', () => {
    const { observe } = useOverlayFloorsStore.getState();
    const before = useOverlayFloorsStore.getState();
    observe('es', 'largeTrades', Infinity);
    expect(useOverlayFloorsStore.getState()).toBe(before);
  });

  it('a genuine change replaces the floor (a retune deploys under a live tab)', () => {
    const { observe } = useOverlayFloorsStore.getState();
    observe('es', 'largeTrades', 100);
    const before = useOverlayFloorsStore.getState().byProduct;
    observe('es', 'largeTrades', 25);
    expect(useOverlayFloorsStore.getState().byProduct.es?.largeTrades).toBe(25);
    expect(useOverlayFloorsStore.getState().byProduct).not.toBe(before);
  });
});

describe('isInertFloor', () => {
  it('is true only strictly between 0 and the floor', () => {
    expect(isInertFloor(50, 100)).toBe(true);
    expect(isInertFloor(1, 100)).toBe(true);
    expect(isInertFloor(99, 100)).toBe(true);
  });

  it('is false at 0 — 0 is the OFF sentinel, not a dead filter', () => {
    expect(isInertFloor(0, 100)).toBe(false);
  });

  it('is false AT the floor — >= the floor is the backend’s own boundary', () => {
    expect(isInertFloor(100, 100)).toBe(false);
  });

  it('is false above the floor', () => {
    expect(isInertFloor(150, 100)).toBe(false);
  });

  it('is false when no floor has been observed', () => {
    expect(isInertFloor(50, undefined)).toBe(false);
  });
});
