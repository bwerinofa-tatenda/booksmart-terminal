import { beforeEach, describe, expect, it, vi } from 'vitest';
import { restoredAsOf, useStalenessStore } from './staleness';

const FRI = 1_753_030_000; // epoch SECONDS — a Friday-close save
const SAT = 1_753_120_000;

function reset() {
  useStalenessStore.getState().reset();
}

describe('staleness store — marks restored types, clears them on live frames', () => {
  beforeEach(reset);

  it('records a restored type and reports it as the product as-of', () => {
    useStalenessStore.getState().observe('gc', 'DELTA', FRI);
    expect(restoredAsOf(useStalenessStore.getState().byProduct, 'gc')).toBe(FRI);
  });

  it('reports null while every observed type is live', () => {
    useStalenessStore.getState().observe('gc', 'TRADE', null);
    expect(restoredAsOf(useStalenessStore.getState().byProduct, 'gc')).toBeNull();
  });

  it('clears a type once a LIVE frame of it arrives', () => {
    const s = useStalenessStore.getState();
    s.observe('gc', 'DELTA', FRI);
    s.observe('gc', 'DELTA', null);
    expect(restoredAsOf(useStalenessStore.getState().byProduct, 'gc')).toBeNull();
  });

  it('stays stale while ANY type is still restored (piecemeal recovery)', () => {
    const s = useStalenessStore.getState();
    s.observe('gc', 'TRADE', FRI);
    s.observe('gc', 'DELTA', FRI);
    s.observe('gc', 'TRADE', null); // tape went live; DELTA has not
    expect(restoredAsOf(useStalenessStore.getState().byProduct, 'gc')).toBe(FRI);
  });

  it('reports the OLDEST restore, not the newest — the badge must not flatter the screen', () => {
    const s = useStalenessStore.getState();
    s.observe('gc', 'DELTA', FRI);
    s.observe('gc', 'SVI', SAT);
    expect(restoredAsOf(useStalenessStore.getState().byProduct, 'gc')).toBe(FRI);
  });

  it('keys staleness per product', () => {
    useStalenessStore.getState().observe('gc', 'DELTA', FRI);
    expect(restoredAsOf(useStalenessStore.getState().byProduct, 'es')).toBeNull();
  });

  it('reset() clears every product (logout / data-source teardown)', () => {
    useStalenessStore.getState().observe('gc', 'DELTA', FRI);
    useStalenessStore.getState().reset();
    expect(restoredAsOf(useStalenessStore.getState().byProduct, 'gc')).toBeNull();
  });
});

describe('staleness store — hot-path no-op guard', () => {
  beforeEach(reset);

  it('does NOT notify subscribers when a live frame changes nothing', () => {
    // observe() runs once per dispatched frame, i.e. at the TRADE/PRICE_TICK rate. A
    // steady live stream must not re-render the shell on every tick.
    const seen = vi.fn();
    const unsub = useStalenessStore.subscribe(seen);
    for (let i = 0; i < 50; i++) useStalenessStore.getState().observe('gc', 'TRADE', null);
    expect(seen).not.toHaveBeenCalled();
    unsub();
  });

  it('does NOT notify when the SAME restored frame is re-served', () => {
    useStalenessStore.getState().observe('gc', 'DELTA', FRI); // the one real transition
    const seen = vi.fn();
    const unsub = useStalenessStore.subscribe(seen);
    useStalenessStore.getState().observe('gc', 'DELTA', FRI);
    useStalenessStore.getState().observe('gc', 'DELTA', FRI);
    expect(seen).not.toHaveBeenCalled();
    unsub();
  });

  it('DOES notify on each genuine transition (marked, then cleared)', () => {
    const seen = vi.fn();
    const unsub = useStalenessStore.subscribe(seen);
    useStalenessStore.getState().observe('gc', 'DELTA', FRI); // live → restored
    useStalenessStore.getState().observe('gc', 'DELTA', null); // restored → live
    expect(seen).toHaveBeenCalledTimes(2);
    unsub();
  });
});
