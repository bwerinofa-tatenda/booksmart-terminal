import { describe, expect, it, vi } from 'vitest';
import { RafScheduler, type RafLike } from './scheduler';

/** Manual rAF: queued callbacks fire only on `flush()`. */
function manualRaf(): RafLike & { flush: () => void; queued: number } {
  const cbs = new Map<number, FrameRequestCallback>();
  let id = 0;
  return {
    request(cb) {
      const h = ++id;
      cbs.set(h, cb);
      return h;
    },
    cancel(h) {
      cbs.delete(h);
    },
    flush() {
      const pending = [...cbs.values()];
      cbs.clear();
      for (const cb of pending) cb(0);
    },
    get queued() {
      return cbs.size;
    },
  };
}

describe('RafScheduler (rAF-coalesced dirty flag)', () => {
  it('coalesces many invalidate() calls into ONE draw per frame', () => {
    const raf = manualRaf();
    const draw = vi.fn();
    const s = new RafScheduler(draw, raf);
    for (let i = 0; i < 500; i++) s.invalidate();
    expect(raf.queued).toBe(1); // exactly one frame scheduled
    expect(draw).not.toHaveBeenCalled();
    raf.flush();
    expect(draw).toHaveBeenCalledTimes(1); // ≤1 draw per rAF frame
  });

  it('flush() draws synchronously and cancels the pending frame', () => {
    const raf = manualRaf();
    const draw = vi.fn();
    const s = new RafScheduler(draw, raf);
    s.invalidate();
    s.flush();
    expect(draw).toHaveBeenCalledTimes(1);
    raf.flush(); // nothing left queued
    expect(draw).toHaveBeenCalledTimes(1);
  });

  it('dispose() cancels the pending frame — no draw after teardown', () => {
    const raf = manualRaf();
    const draw = vi.fn();
    const s = new RafScheduler(draw, raf);
    s.invalidate();
    s.dispose();
    raf.flush();
    expect(draw).not.toHaveBeenCalled();
  });
});
